"""The CI load test's gate (OPS-07, Milestone 16): `python scripts/load_gate.py <samples.csv> [--summary out.md]`.

Reads the raw samples `scripts/load_test.py` writes and fails (exit 1) unless the thresholds fixed before the first
run hold (docs/m14-m17-plan.md, 2026-12-01):

- **0% errors:** no API request failed (status 0, or 400 and above);
- **p95 under 1,000 ms** for each read page (`GET` endpoints).

Investigation time (start to the worker's result) is reported, not gated: it is mostly the worker's queue, and the
plan gates only the pages a person waits on. A GitHub runner, mock customer API, mock AI, synthetic data: not
production capacity.
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

MAX_ERRORS = 0
MAX_P95_MS = 1000.0


def p95(values: list[float]) -> float:
    ordered = sorted(values)
    return ordered[max(0, -(-95 * len(ordered) // 100) - 1)]  # nearest rank


def check(rows: list[dict[str, str]]) -> tuple[bool, list[str]]:
    api = [r for r in rows if r["kind"] == "api"]
    if not api:
        return False, ["FAIL: no API samples at all: the load test didn't run"]
    errors = [r for r in api if int(r["status"]) == 0 or int(r["status"]) >= 400]
    lines = [f"API requests: {len(api)}; errors: {len(errors)} (allowed {MAX_ERRORS})"]
    ok = len(errors) <= MAX_ERRORS
    by_page: dict[str, list[float]] = defaultdict(list)
    for r in api:
        if r["name"].startswith("GET "):
            by_page[r["name"]].append(float(r["ms"]))
    if not by_page:
        return False, [*lines, "FAIL: no read pages were sampled"]
    for name, values in sorted(by_page.items()):
        value = p95(values)
        passed = value < MAX_P95_MS
        ok = ok and passed
        lines.append(f"{'pass' if passed else 'FAIL'}: {name} p95 {value:.0f} ms over {len(values)} requests "
                     f"(limit {MAX_P95_MS:.0f} ms)")  # fmt: skip
    investigations = [float(r["ms"]) for r in rows if r["kind"] == "investigation"]
    if investigations:
        lines.append(f"reported, not gated: investigation p95 {p95(investigations) / 1000:.1f} s "
                     f"over {len(investigations)}")  # fmt: skip
    return ok, lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python scripts/load_gate.py")
    parser.add_argument("samples", type=Path)
    parser.add_argument("--summary", type=Path)
    args = parser.parse_args(argv)
    with args.samples.open(encoding="utf-8", newline="") as f:
        ok, lines = check(list(csv.DictReader(f)))
    text = "\n".join(["## Load test gate (OPS-07)", "", *[f"- {line}" for line in lines],
                      "", f"**{'PASS' if ok else 'FAIL'}**"])  # fmt: skip
    print(text)
    if args.summary:
        args.summary.write_text(text + "\n", encoding="utf-8")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
