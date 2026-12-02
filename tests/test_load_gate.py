"""OPS-07's gate (`scripts/load_gate.py`): fixed thresholds, and results over them fail (Milestone 16)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import load_gate  # noqa: E402


def rows(ms: float = 120.0, status: int = 200, n: int = 40) -> list[dict[str, str]]:
    out = []
    for i in range(n):
        out.append({"kind": "api", "name": "GET /queue", "status": str(status if i == 0 else 200), "ms": str(ms)})
        out.append({"kind": "api", "name": "POST /api/v1/cases", "status": "201", "ms": "300"})
    out.append({"kind": "investigation", "name": "investigation", "status": "200", "ms": "4200"})
    return out


def test_the_thresholds_are_the_pre_registered_ones() -> None:
    assert load_gate.MAX_ERRORS == 0 and load_gate.MAX_P95_MS == 1000.0


def test_a_healthy_run_passes_and_reports_investigations_without_gating_them() -> None:
    ok, lines = load_gate.check(rows())
    assert ok
    assert any("reported, not gated: investigation" in line for line in lines)


def test_one_error_fails_the_run() -> None:
    ok, lines = load_gate.check(rows(status=500))
    assert not ok and "errors: 1" in lines[0]


def test_a_slow_read_page_fails_and_a_slow_write_does_not_count() -> None:
    ok, _ = load_gate.check(rows(ms=1000.0))
    assert not ok  # p95 must be under 1,000 ms, not at it
    slow_write = [*rows(), *[{"kind": "api", "name": "POST /api/v1/cases", "status": "201", "ms": "9000"}] * 50]
    assert load_gate.check(slow_write)[0]


def test_no_samples_is_a_failure_not_a_pass(tmp_path: Path) -> None:
    assert not load_gate.check([])[0]
    csv_file = tmp_path / "samples.csv"
    csv_file.write_text("stage,kind,name,status,ms,unix_time\n", encoding="utf-8")
    assert load_gate.main([str(csv_file)]) == 1


def test_p95_is_the_nearest_rank() -> None:
    assert load_gate.p95([float(v) for v in range(1, 101)]) == 95.0
    assert load_gate.p95([5.0]) == 5.0
