"""One fresh Stage 9 per case: the seeded customer API and the app, on SQLite, as in the red-team tests. No Docker.

Building the first one takes a while. Every case then gets a copy of its files, so no case sees another's."""

from __future__ import annotations

import atexit
import os
import shutil
import tempfile
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

os.environ.setdefault("APP_SECRET_KEY", "local-run-only-secret-for-approval-binding-0123")

from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient

from app.persistence.database import make_engine, make_sessions
from mock_customer_api import db as mock_db
from mock_customer_api.api import create_app as create_mock_app
from mock_customer_api.seed import seed
from mock_customer_api.settings import Settings as MockSettings
from seed_data.generator import DEFAULT_SEED
from seed_data.generator.generate import generate
from tests.arm_a import ArmA, make_arm_a
from tests.conftest import ARM_A_TOKEN, ROOT

_lock = threading.Lock()
_made: dict[str, Any] = {}


def _template() -> tuple[Path, ArmA]:
    with _lock:
        if not _made:
            home = Path(tempfile.mkdtemp(prefix="stage9-redteam-"))
            atexit.register(shutil.rmtree, home, True)
            generate(DEFAULT_SEED, 1.0, home / "gen", documents=False)
            url = f"sqlite:///{(home / 'seeded.db').as_posix()}"
            cfg = Config(str(ROOT / "mock_customer_api/alembic.ini"))
            cfg.set_main_option("sqlalchemy.url", url)
            command.upgrade(cfg, "head")
            engine = mock_db.make_engine(url)
            seed(mock_db.make_sessions(engine), home / "gen/seed_data/v1")
            engine.dispose()
            first = home / "first"
            first.mkdir()
            parts = {"path": home / "seeded.db", "labels": {}, "datasets": home / "gen/benchmarks/datasets/v1"}
            arm = make_arm_a(parts, first)
            arm.sessions.kw["bind"].dispose()
            _made.update(folder=first, arm=arm)
    return _made["folder"], _made["arm"]


@contextmanager
def world() -> Iterator[ArmA]:
    folder, first = _template()
    with tempfile.TemporaryDirectory(prefix="stage9-case-", ignore_cleanup_errors=True) as name:
        here = Path(name)
        for file in ("mock.db", "app.db"):
            shutil.copyfile(folder / file, here / file)
        mock_url, app_url = (f"sqlite:///{(here / f).as_posix()}" for f in ("mock.db", "app.db"))
        settings = MockSettings(
            database_url=mock_url,
            token=ARM_A_TOKEN,
            faults_enabled=False,
            sim_clock_enabled=True,
            timeout_fault_seconds=0.01,
        )
        mock_engine, app_engine = mock_db.make_engine(mock_url), make_engine(app_url)
        try:
            yield ArmA(
                make_sessions(app_engine),
                TestClient(create_mock_app(settings, mock_engine), base_url="http://mock"),
                app_url,
                first.password,
                first.labels,
                first.datasets,
                first.rules,
                first.index,
            )
        finally:
            mock_engine.dispose()
            app_engine.dispose()
