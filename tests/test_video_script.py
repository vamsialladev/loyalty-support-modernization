"""`docs/VIDEO_SCRIPT.md` (LIVE-14, Milestone 15) checked against the app: buttons, cases, timings and numbers."""

from __future__ import annotations

import itertools
import re
from pathlib import Path

from app.services import demo_samples

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = (ROOT / "docs" / "VIDEO_SCRIPT.md").read_text(encoding="utf-8")
TEMPLATES = " ".join(p.read_text(encoding="utf-8") for p in (ROOT / "app" / "web" / "templates").glob("*.html"))
SHOTS = SCRIPT.split("## Shot list", 1)[1].split("## Exact inputs", 1)[0]


def test_every_button_named_exists_in_the_console() -> None:
    buttons = set(
        re.findall(r"\*\*([A-Z][A-Za-z ]+)\*\*", SCRIPT.split("## Exact inputs", 1)[1].split("Checked by")[0])
    )
    assert {"Investigate", "Request adjustment", "Approve", "Execute adjustment", "Sign out"} <= buttons
    for label in buttons:  # a button's text starts with it ("Request adjustment of 14840 points"), or a template string
        assert re.search(r"""[>"]\s*""" + re.escape(label) + r"""\b""", TEMPLATES), label


def test_every_case_named_is_a_demo_sample() -> None:
    names = set(re.findall(r"([A-Z][a-z]+ [A-Z][a-z]+)'s (?:case|request)", SCRIPT))
    texts = " ".join(s.request.text for s in demo_samples.SAMPLES)
    assert names == {"Clara Kowalski", "Thomas Costa", "Michael Ortega"}
    for name in names:
        assert name in texts, name


def test_the_shots_run_from_0_to_between_2_and_3_minutes_without_a_gap() -> None:
    spans = [(int(a), int(b)) for a, b in re.findall(r"^\| (\d+)-(\d+) s \|", SHOTS, re.M)]
    assert spans[0][0] == 0
    for (_, end), (start, _) in itertools.pairwise(spans):
        assert start == end
    assert 120 <= spans[-1][1] <= 180


def test_every_number_quoted_has_a_source() -> None:
    results = (ROOT / "docs" / "m13-results.md").read_text(encoding="utf-8")
    samples = (ROOT / "tests" / "test_demo_samples.py").read_text(encoding="utf-8")
    assert "26.0%" in results and "78 of 80" in results and "0 false approvals" in results
    assert "14840" in samples  # the posting sample's amount, checked on the live clock
    spoken = " ".join(re.findall(r"^\| \d+-\d+ s \|[^|]+\|([^|]+)\|", SHOTS, re.M))
    assert "26 percent" in spoken and "78 of 80" in spoken and "14,840" in spoken
