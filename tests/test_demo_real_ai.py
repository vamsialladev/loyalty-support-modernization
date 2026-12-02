"""Real AI in the public demo, behind a flag that stays off (AI-18, Milestone 17). No test calls a model: the "live"
runtime here is a fake marked not-mock, and the key is never set except as a dummy in one test of the switch.

Pre-registered (docs/m14-m17-plan.md): flag off, no button and the route 404s; showcase cases only; a $0.50 daily cap
shared by all visitors, checked before queueing and again when the job starts; at the cap, the mock, said on screen;
3 runs an hour and 10 a day per visitor, each visitor separately; today's spend and the cap on the case page.
"""

from __future__ import annotations

import html
import re
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.adapters.local_demo_identity import ensure_demo_users
from app.ai.harness import AiRuntime, add_spend
from app.main import create_app
from app.persistence.models import Case, CaseEvent, Job
from app.services import assisted, demo_real_ai, demo_samples
from app.services import cases as svc
from app.settings import AppSettings
from tests.arm_a import ArmA, make_arm_a

ON = {"public_demo_mode": True, "demo_real_ai": True, "ai_provider": "anthropic", "anthropic_model": "claude-haiku-5-5"}


@pytest.fixture
def arm(mock_template: dict[str, Any], tmp_path: Path) -> ArmA:
    built = make_arm_a(mock_template, tmp_path)
    with built.sessions() as s:
        ensure_demo_users(s, built.password, public_demo=True)
        demo_samples.seed_samples(s)
    return built


def settings_for(arm: ArmA, **overrides: Any) -> AppSettings:
    return AppSettings(database_url=arm.app_url, sim_clock=True, **{**ON, **overrides})


class Visitor:
    """One browser: signs in with the demo's agent button, so it gets its own session."""

    def __init__(self, arm: ArmA, settings: AppSettings) -> None:
        self.client = TestClient(create_app(settings, arm.factory()), base_url="https://testserver")
        page = self.client.get("/login")
        token = re.search(r'name="login_csrf" value="([^"]+)"', page.text)
        assert token is not None
        self.client.post("/demo/sign-in", data={"role": "agent", "login_csrf": token.group(1)})
        self.csrf = ""

    def get(self, url: str) -> str:
        text = self.client.get(url).text
        found = re.search(r'name="csrf" value="([^"]+)"', text)
        self.csrf = found.group(1) if found else self.csrf
        return text

    def press(self, case_id: int) -> Any:
        self.get(f"/cases/{case_id}")
        return self.client.post(f"/cases/{case_id}/real-ai", data={"csrf": self.csrf}, follow_redirects=False)


def ai_sample(arm: ArmA) -> Case:
    with arm.sessions() as s:
        case = s.scalars(select(Case).where(Case.source_ref == f"demo-sample:{demo_samples.AI_SAMPLE}")).one()
        s.expunge(case)
        return case


def jobs_of(arm: ArmA, case_id: int) -> list[dict[str, Any]]:
    with arm.sessions() as s:
        return [dict(j.payload) for j in s.scalars(select(Job).where(Job.case_id == case_id).order_by(Job.id))]


def test_off_by_default_no_button_and_no_route(arm: ArmA) -> None:
    assert AppSettings(database_url="sqlite://").demo_real_ai is False
    visitor = Visitor(arm, settings_for(arm, demo_real_ai=False))
    case = ai_sample(arm)
    page = visitor.get(f"/cases/{case.id}")
    assert "Try with real AI" not in page and 'data-testid="real-ai-cap"' not in page
    assert visitor.press(case.id).status_code == 404
    assert jobs_of(arm, case.id) == []
    assert not demo_real_ai.enabled(settings_for(arm, demo_real_ai=False))
    assert not demo_real_ai.enabled(settings_for(arm, public_demo_mode=False))  # the demo only
    assert not demo_real_ai.enabled(settings_for(arm, ai_provider="mock"))


def test_on_a_showcase_case_the_button_and_the_cap_are_on_screen(arm: ArmA) -> None:
    case = ai_sample(arm)
    visitor = Visitor(arm, settings_for(arm))
    page = visitor.get(f"/cases/{case.id}")
    assert "Try with real AI" in page
    assert "Real AI today: $0.00 of $0.50 used." in page
    with arm.sessions() as s:
        add_spend(s, 120_000)  # $0.12 recorded by earlier runs
    assert "Real AI today: $0.12 of $0.50 used." in visitor.get(f"/cases/{case.id}")
    response = visitor.press(case.id)
    assert response.status_code == 303 and response.headers["location"].endswith("done=real_ai_started")
    assert jobs_of(arm, case.id)[-1]["real_ai"] is True


def test_only_showcase_cases_get_real_ai(arm: ArmA) -> None:
    with arm.sessions() as s:
        request = svc.IntakeRequest(received_at_utc="2026-08-20T12:00:00Z", contact_channel="email", text="Points.")
        mine = svc.create_case(s, arm.who("agent.ana"), request, arm="C")  # a visitor's own case
        mine_id = mine.id
    visitor = Visitor(arm, settings_for(arm))
    assert "Try with real AI" not in visitor.get(f"/cases/{mine_id}")
    assert visitor.press(mine_id).headers["location"].endswith("done=real_ai_not_showcase")
    assert all("real_ai" not in job for job in jobs_of(arm, mine_id))


def test_at_the_cap_it_falls_back_to_the_mock_and_says_so(arm: ArmA) -> None:
    case = ai_sample(arm)
    with arm.sessions() as s:
        add_spend(s, 500_000)  # exactly $0.50: the cap is reached, not passed
    visitor = Visitor(arm, settings_for(arm))
    assert "Real AI today: $0.50 of $0.50 used." in visitor.get(f"/cases/{case.id}")
    response = visitor.press(case.id)
    assert response.headers["location"].endswith("done=real_ai_cap")
    assert "real_ai" not in jobs_of(arm, case.id)[-1]  # queued on the mock
    page = html.unescape(visitor.get(response.headers["location"]))
    assert "Today's real-AI budget is used up, so this one runs on the mock." in page


def test_three_an_hour_per_visitor_and_each_visitor_separately(arm: ArmA) -> None:
    case = ai_sample(arm)
    first, second = Visitor(arm, settings_for(arm)), Visitor(arm, settings_for(arm))
    for _ in range(demo_real_ai.PER_VISITOR_PER_HOUR):
        assert first.press(case.id).headers["location"].endswith("done=real_ai_started")
    assert first.press(case.id).headers["location"].endswith("done=real_ai_limited")
    assert second.press(case.id).headers["location"].endswith("done=real_ai_started")  # not limited by the first


def test_the_daily_cap_can_be_lowered_never_raised() -> None:
    assert demo_real_ai.HARD_DAILY_CAP_USD == 0.50
    for value, cap in ((5.0, 0.50), (0.50, 0.50), (0.20, 0.20), (0.0, 0.0), (-1.0, 0.0)):
        assert demo_real_ai.daily_cap_usd(AppSettings(database_url="sqlite://", demo_real_ai_daily_usd=value)) == cap
    assert demo_real_ai.PER_VISITOR_PER_HOUR == 3 and demo_real_ai.PER_VISITOR_PER_DAY == 10


class NotMock:
    is_mock = False
    model_id = "claude-haiku-5-5"


def test_the_worker_checks_again_when_the_job_starts(arm: ArmA) -> None:
    live = AiRuntime(NotMock())  # type: ignore[arg-type]
    mock = assisted.mock_runtime()
    real = demo_real_ai.RealAi(live, mock, settings_for(arm))
    case = ai_sample(arm)
    with arm.sessions() as s:
        showcase = s.get(Case, case.id)
        assert real.runtime_for(s, showcase) is live
        add_spend(s, 500_000)  # the cap is reached while the job waited in the queue
        assert real.runtime_for(s, showcase) is mock
        request = svc.IntakeRequest(received_at_utc="2026-08-20T12:00:00Z", contact_channel="email", text="Points.")
        other = svc.create_case(s, arm.who("agent.ana"), request, arm="C")
        assert real.runtime_for(s, other) is mock
        actions = [e.action for e in s.scalars(select(CaseEvent).where(CaseEvent.case_id == case.id))]
        assert "real_ai_run" in actions and "real_ai_fallback" in actions  # the timeline says which, and why


def test_the_worker_builds_no_live_runtime_without_the_flag_and_the_key(
    arm: ArmA, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    assert demo_real_ai.worker_real_ai(settings_for(arm)) is None  # no key
    monkeypatch.setenv("ANTHROPIC_API_KEY", "not-a-real-key")  # a dummy: nothing is called
    assert demo_real_ai.worker_real_ai(settings_for(arm, demo_real_ai=False)) is None  # the flag is off
    built = demo_real_ai.worker_real_ai(settings_for(arm))
    assert built is not None and not built.live.provider.is_mock  # type: ignore[union-attr]
    assert built.live.caps.daily_usd == 0.50 and built.live.caps.per_run_usd == 0.10
    assert assisted.runtime_from_settings(settings_for(arm)).provider.is_mock  # type: ignore[union-attr]  # SEC-18


def test_the_launcher_gives_the_model_key_to_the_worker_only_and_only_when_it_is_on() -> None:
    from app.demo_launch import child_environment, demo_ai_provider, worker_key

    off = {"AI_PROVIDER": "anthropic", "ANTHROPIC_API_KEY": "dummy", "ANTHROPIC_MODEL": "claude-haiku-5-5"}
    on = {**off, "DEMO_REAL_AI": "true"}
    assert demo_ai_provider(off) == "mock" and worker_key(off) == {}  # the default: mock, and no key anywhere
    assert demo_ai_provider({"DEMO_REAL_AI": "true", "AI_PROVIDER": "openai"}) == "mock"
    assert demo_ai_provider(on) == "anthropic" and worker_key(on) == {"ANTHROPIC_API_KEY": "dummy"}
    for environ in (off, on):
        assert "ANTHROPIC_API_KEY" not in child_environment(environ)  # never the web app or the mock API
        assert child_environment(environ)["ANTHROPIC_MODEL"] == "claude-haiku-5-5"
