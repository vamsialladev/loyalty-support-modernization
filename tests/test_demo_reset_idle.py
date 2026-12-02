"""Milestone 14: the public demo's fast daily reset (LIVE-07) and its idle exit (LIVE-08).

LIVE-07 holds the bug found live on 2026-12-01: the first wake of the day reloaded the whole mock world inside the
start (75.4 s of an 89.8 s start), and Cloud Run turned two visitors away. The reset now undoes what the mock API
added, and reloads in full only when the undo can't account for every row. These run on SQLite in-process, through
the real Alembic migration and seed; the same SQL runs on Postgres in the demo.
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

import pytest
from alembic import command
from alembic.config import Config

from app.demo_launch import IdleWatch, Phases, file_time, restore_mock_world, supervise
from mock_customer_api import db, service
from mock_customer_api.seed import seed, seed_counts, undo_additions
from tests.conftest import ROOT

AT = "2026-12-01T13:27:00Z"


@pytest.fixture(scope="module")
def template(generated: Path, tmp_path_factory: pytest.TempPathFactory) -> dict[str, Any]:
    """One migrated, seeded database, copied for each test (seeding is the slow part)."""
    path = tmp_path_factory.mktemp("mock-template") / "mock.db"
    cfg = Config(str(ROOT / "mock_customer_api/alembic.ini"))
    cfg.set_main_option("sqlalchemy.url", f"sqlite:///{path.as_posix()}")
    command.upgrade(cfg, "head")
    seed_dir = generated / "seed_data/v1"
    engine = db.make_engine(f"sqlite:///{path.as_posix()}")
    seed(db.make_sessions(engine), seed_dir)
    engine.dispose()
    return {"path": path, "seed_dir": seed_dir}


@pytest.fixture
def world(template: dict[str, Any], tmp_path: Path) -> dict[str, Any]:
    path = tmp_path / "mock.db"
    shutil.copyfile(template["path"], path)
    engine = db.make_engine(f"sqlite:///{path.as_posix()}")
    yield {"factory": db.make_sessions(engine), "seed_dir": template["seed_dir"]}
    engine.dispose()


def counts(world: dict[str, Any]) -> dict[str, int]:
    with world["factory"]() as s:
        return service.counts(s)


def a_member_and_stay(world: dict[str, Any]) -> tuple[str, str]:
    with world["factory"]() as s:
        stay = s.query(db.Stay).first()
        assert stay is not None
        return stay.member_number, stay.stay_id


def adjust(world: dict[str, Any], key: str) -> dict[str, Any]:
    member, stay = a_member_and_stay(world)
    body = {"member_number": member, "stay_id": stay, "points": 500, "reason_code": "missing_points",
            "requested_by": "agent.ana"}  # fmt: skip
    status, result, _ = service.submit_adjustment(world["factory"], key, body, AT)
    assert status == 201
    return result


def test_the_seed_counts_match_what_the_seed_loads(world: dict[str, Any]) -> None:
    assert counts(world) == seed_counts(world["seed_dir"])


def test_a_days_adjustments_and_tickets_are_undone_back_to_the_seed(world: dict[str, Any]) -> None:
    seeded = counts(world)
    added = [adjust(world, f"idem-day-{n}") for n in range(3)]
    service.create_ticket(world["factory"], {"subject": "s", "body": "b"}, AT)
    assert counts(world) != seeded
    assert undo_additions(world["factory"], world["seed_dir"]) == seeded
    assert counts(world) == seeded
    with world["factory"]() as s:
        assert all(s.get(db.LedgerEntry, a["ledger_entry_id"]) is None for a in added)  # the ledger entries went too


def test_an_unexplained_change_is_not_committed_and_asks_for_a_full_reload(world: dict[str, Any]) -> None:
    adjust(world, "idem-extra-1")
    member, _ = a_member_and_stay(world)
    with world["factory"]() as s:  # something the API never does: a row added to a seeded table
        s.add(db.Ticket(ticket_id="TCK-KEEP", member_number=member, subject="s", body="b", created_at_utc=AT))
        s.get(db.Member, member).status = "merged"  # and a seeded row changed: counts can't see this one
        stay = s.query(db.Stay).first()
        s.add(
            db.Stay(
                **{c.key: getattr(stay, c.key) for c in db.Stay.__mapper__.column_attrs}
                | {"record_id": "R-XTRA-1", "stay_id": "XTRA-1"}
            )
        )
        s.commit()
    before = counts(world)
    assert undo_additions(world["factory"], world["seed_dir"]) is None
    assert counts(world) == before  # rolled back: nothing half-done


def test_the_reset_undoes_when_it_can_and_reloads_when_it_must(world: dict[str, Any]) -> None:
    lines: list[str] = []
    timed = Phases(out=lines.append)
    adjust(world, "idem-r-1")
    how, after = restore_mock_world(world["factory"], world["seed_dir"], timed)
    assert how == "undone" and after == seed_counts(world["seed_dir"])
    assert [line.rsplit(" ", 2)[0] for line in lines] == ["demo startup: reset: undo the mock world's additions"]

    with world["factory"]() as s:  # an extra seeded-table row: the undo can't explain it
        stay = s.query(db.Stay).first()
        s.add(
            db.Stay(
                **{c.key: getattr(stay, c.key) for c in db.Stay.__mapper__.column_attrs}
                | {"record_id": "R-XTRA-2", "stay_id": "XTRA-2"}
            )
        )
        s.commit()
    lines.clear()
    how, after = restore_mock_world(world["factory"], world["seed_dir"], timed)
    assert how == "reloaded" and after == seed_counts(world["seed_dir"]) and counts(world) == after
    assert [line.rsplit(" ", 2)[0] for line in lines] == [
        "demo startup: reset: undo the mock world's additions",
        "demo startup: reset: full reload of the mock world",
    ]


# ---------- LIVE-08: idle exit ----------


class _Clock:
    def __init__(self) -> None:
        self.now = 1_000.0

    def __call__(self) -> float:
        return self.now


def test_idle_means_quiet_minutes_and_no_job() -> None:
    clock = _Clock()
    last: list[float | None] = [None]
    busy = [False]
    watch = IdleWatch(2, lambda: last[0], lambda: busy[0], clock=clock)
    clock.now += 119
    assert not watch()  # not yet two minutes since the start
    clock.now += 1
    assert watch()
    last[0] = clock.now  # a request
    clock.now += 60
    assert not watch()
    clock.now += 60
    assert watch()
    busy[0] = True  # an investigation still running keeps it up, with nobody watching
    assert not watch()
    busy[0] = False
    watch.restart()  # a restart after an in-place reset counts as activity
    assert not watch()


def test_the_activity_file_time_is_read_and_a_missing_file_is_no_request(tmp_path: Path) -> None:
    marker = tmp_path / "demo-last-request"
    assert file_time(marker) is None
    marker.touch()
    assert file_time(marker) == marker.stat().st_mtime


class _Proc:
    def poll(self) -> int | None:
        return None


def test_the_supervisor_stops_cleanly_when_idle_and_never_without_a_watch() -> None:
    events: list[str] = []
    now = [0.0]

    def sleep(seconds: float) -> None:
        now[0] += seconds

    class Watch:
        seconds = 120.0

        def restart(self) -> None:
            events.append("restart")

        def __call__(self) -> bool:
            events.append(f"idle? {now[0]:.0f}")
            return now[0] >= 120

    code = supervise(
        lambda: [_Proc()],  # type: ignore[arg-type,list-item]
        lambda children: events.append("stop"),  # type: ignore[arg-type]
        lambda: False,
        lambda: events.append("reset"),
        check_seconds=3600,
        idle=Watch(),  # type: ignore[arg-type]
        idle_check_seconds=60,
        poll_seconds=30,
        clock=lambda: now[0],
        sleep=sleep,
    )
    assert code == 0  # a clean stop: Cloud Run starts a fresh instance on the next request
    assert events == ["restart", "idle? 60", "idle? 120", "stop"]


def test_the_app_marks_each_request_but_not_health_checks(
    mock_template: dict[str, Any], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from fastapi.testclient import TestClient

    from app.main import create_app
    from app.settings import AppSettings
    from tests.arm_a import make_arm_a

    marker = tmp_path / "demo-last-request"
    monkeypatch.setenv("DEMO_ACTIVITY_FILE", str(marker))
    monkeypatch.setenv("DATABASE_URL", "sqlite://")
    assert AppSettings.from_env().demo_activity_file == str(marker)  # the launcher's variable reaches the app

    arm = make_arm_a(mock_template, tmp_path)
    client = TestClient(
        create_app(AppSettings(database_url=arm.app_url, demo_activity_file=str(marker)), arm.factory())
    )
    assert client.get("/healthz").status_code == 200
    assert not marker.exists()  # a health check isn't a visitor
    assert client.get("/login").status_code == 200
    assert marker.exists()
    off = TestClient(create_app(AppSettings(database_url=arm.app_url), arm.factory()))
    off.get("/login")  # unset (every deployment but the demo): nothing is written
    assert sorted(p.name for p in tmp_path.iterdir() if p.name.startswith("demo-")) == ["demo-last-request"]
