"""Real AI in the public demo, behind a flag that stays off (AI-18, Milestone 17; owner's brief, 2026-12-01).

The public demo runs mock AI (SEC-18), and `runtime_from_settings` keeps it that way. This adds one narrow door:

- **Off by default.** It needs `DEMO_REAL_AI=true`, `AI_PROVIDER=anthropic`, `ANTHROPIC_MODEL` and, in the worker
  only, `ANTHROPIC_API_KEY`, all set by the owner. Off, the button isn't shown and the route answers 404.
- **Showcase cases only:** the demo's own arm C sample cases (`app/services/demo_samples.py`), never a visitor's case.
- **A hard daily cap of $0.50**, shared by every visitor. `DEMO_REAL_AI_DAILY_USD` can lower it, never raise it. The
  harness reserves each call's worst-case cost against what's left before it calls (`app/ai/loop.Budget`), so a
  call can't pass the cap.
- **Per-visitor limits:** 3 runs an hour and 10 a day per demo session. Visitors share the demo accounts, so the
  session is the visitor; signing in again starts a new session, which is why the daily cap is the real bound
  (`docs/known-limitations.md`).
- **Automatic fallback to mock:** at the cap the run goes to the mock, and the page says so. The worker checks again
  when the job starts, so a run queued just before the cap still falls back.
- **The cap is on screen:** today's spend and the cap, on the case page.
"""

from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.ai.config import MICRO
from app.ai.harness import AiRuntime, SpendCaps, periods, spent_microusd
from app.persistence.models import Case
from app.services import rate_limit
from app.services.demo_samples import SOURCE_PREFIX
from app.settings import AppSettings

HARD_DAILY_CAP_USD = 0.50
PER_VISITOR_PER_HOUR = 3
PER_VISITOR_PER_DAY = 10
PER_RUN_USD = 0.10  # one arm C run measured about $0.0017 (docs/m13-results.md); this only bounds a runaway
REAL_AI_ARM = "C"


@dataclass(frozen=True)
class Status:
    spent_usd: float
    cap_usd: float

    @property
    def reached(self) -> bool:
        return self.spent_usd >= self.cap_usd

    @property
    def line(self) -> str:
        return f"Real AI today: ${self.spent_usd:.2f} of ${self.cap_usd:.2f} used. At the cap the demo uses the mock."


class VisitorLimited(Exception):
    """This visitor has had their real-AI runs for the hour or the day."""


def enabled(settings: AppSettings) -> bool:
    """The web process's view: the flag and a named model. The key lives in the worker only."""
    return bool(
        settings.public_demo_mode
        and settings.demo_real_ai
        and settings.ai_provider == "anthropic"
        and settings.anthropic_model
    )


def is_showcase(case: Case) -> bool:
    return (case.source_ref or "").startswith(SOURCE_PREFIX) and case.arm == REAL_AI_ARM


def daily_cap_usd(settings: AppSettings) -> float:
    """At most $0.50, whatever the setting says; a negative or missing value means $0 (nothing live runs)."""
    return max(0.0, min(settings.demo_real_ai_daily_usd, HARD_DAILY_CAP_USD))


def status(s: Session, settings: AppSettings) -> Status:
    day, _ = periods()
    return Status(spent_microusd(s, day) / MICRO, daily_cap_usd(settings))


def visitor_key(session_token: str) -> str:
    """A hash of the session, so the limit's key holds nothing a person could reuse."""
    return hashlib.sha256(session_token.encode("utf-8")).hexdigest()[:32]


def count_visitor_run(s: Session, visitor: str) -> None:
    """Count one real-AI run for this visitor; raises VisitorLimited past 3 an hour or 10 a day."""
    try:
        rate_limit.hit(s, f"demo-real-ai-hour:{visitor}", PER_VISITOR_PER_HOUR, 3600)
        rate_limit.hit(s, f"demo-real-ai-day:{visitor}", PER_VISITOR_PER_DAY, 86400)
    except rate_limit.RateLimited as exc:
        raise VisitorLimited(str(exc)) from exc


@dataclass(frozen=True)
class RealAi:
    """The worker's side. A job queued with `real_ai` gets the live runtime only if the case is a showcase case and
    today's cap isn't reached when the job starts; otherwise the mock, and the case's timeline says why."""

    live: AiRuntime
    mock: AiRuntime
    settings: AppSettings

    def runtime_for(self, s: Session, case: Case) -> AiRuntime:
        from app.services import jobs
        from app.services.instrumentation import record

        if not is_showcase(case):
            reason = "not a showcase case"
        elif status(s, self.settings).reached:
            reason = "today's real-AI cap is reached"
        else:
            record(s, case, jobs.SYSTEM, "real_ai_run", cap_usd=daily_cap_usd(self.settings))
            s.commit()
            return self.live
        record(s, case, jobs.SYSTEM, "real_ai_fallback", reason=reason)
        s.commit()
        return self.mock


def worker_real_ai(settings: AppSettings) -> RealAi | None:
    """None unless the flag, the provider, the model and the worker's key are all set (the owner's step)."""
    if not enabled(settings) or not os.environ.get("ANTHROPIC_API_KEY"):
        return None
    from app.adapters.anthropic_model import AnthropicModel
    from app.adapters.circuit import GuardedModel, breaker_for
    from app.services.assisted import mock_runtime

    cap = daily_cap_usd(settings)
    caps = SpendCaps(per_run_usd=min(PER_RUN_USD, cap), daily_usd=cap, monthly_usd=cap * 31)
    model = GuardedModel(AnthropicModel(settings.anthropic_model), breaker_for("model:anthropic"))
    live = AiRuntime(model, caps, prompt_cache=settings.feature_prompt_cache)
    return RealAi(live, mock_runtime(), settings)


def use_real_ai(s: Session, settings: AppSettings, case: Case, visitor: str) -> bool:
    """Decide for one "Try with real AI" press. True: queue it for the live model. False: the cap is reached, so it
    runs on the mock. Raises VisitorLimited (nothing queued) when this visitor is over their limit."""
    if status(s, settings).reached:
        return False  # the fallback doesn't count against the visitor
    count_visitor_run(s, visitor)
    return True
