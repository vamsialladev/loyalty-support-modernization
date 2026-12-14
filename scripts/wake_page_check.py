"""Open vamsialla.com/loyalty-demo.html in headless Chromium and record what the visitor's tab shows (LIVE-06).

Run by `.github/workflows/wake-page-cold-start.yml` after a wait with nothing sent to the demo, so Cloud Run has
scaled it to zero. It loads the public wake page, as a visitor would; the page then wakes the demo and opens its
sign-in page. Afterwards it reads the demo's stylesheet and sign-in page once each with a plain client, to see
whether the demo was up, still starting or paused. Nothing is signed in and nothing is changed.

Writes one JSON record:
- seconds until the demo's `/login` opened;
- every page the tab showed, with its status;
- every probe of the demo's stylesheet, with its status (a 503 there is Google's "not available yet" page);
- whether any page shown was an error.

Exit 1 if the tab ever showed an error, or never reached the demo.

    uv run python scripts/wake_page_check.py --out wake-check.json
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

WAKE = "https://vamsialla.com/loyalty-demo.html"
ERROR_TEXT = ("not available yet", "Server Error", "Service Unavailable")
TIMEOUT_MS = 300_000  # the page itself gives up after 5 minutes


def utc() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def is_error(shown: list[dict[str, Any]], texts: list[str]) -> bool:
    """An error was shown if any page in the visitor's tab had a 5xx status or Google's error text."""
    return any(int(s["status"]) >= 500 for s in shown) or any(e in t for t in texts for e in ERROR_TEXT)


def check(wake: str = WAKE) -> dict[str, Any]:
    from playwright.sync_api import sync_playwright

    started, began = time.monotonic(), utc()
    shown: list[dict[str, Any]] = []
    probes: list[dict[str, Any]] = []
    texts: list[str] = []
    record: dict[str, Any] = {"started_utc": began, "wake_page": wake}
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_context().new_page()

        def on_response(response: Any) -> None:
            t = round(time.monotonic() - started, 2)
            if response.request.is_navigation_request() and response.frame == page.main_frame:
                shown.append({"t": t, "status": response.status, "url": response.url.split("?")[0]})
            elif "/static/console.css" in response.url:
                probes.append({"t": t, "status": response.status})

        def on_failed(request: Any) -> None:
            if "/static/console.css" in request.url:  # blocked, refused or timed out: no response to record
                t = round(time.monotonic() - started, 2)
                probes.append({"t": t, "status": None, "failed": request.failure})

        def on_load(loaded: Any) -> None:
            if not loaded.url.startswith(wake):  # the wake page names Google's error in its own text: skip it
                texts.append(loaded.inner_text("body")[:4000])

        page.on("response", on_response)
        page.on("requestfailed", on_failed)
        page.on("load", on_load)
        page.goto(f"{wake}?check={int(time.time())}", wait_until="domcontentloaded")
        record["first_status_line"] = page.inner_text("#wake-status")
        try:
            page.wait_for_url("**run.app/login**", timeout=TIMEOUT_MS)
            page.wait_for_load_state("load")
            record["opened_login_after_s"] = round(time.monotonic() - started, 2)
            record["final_title"] = page.title()
            texts.append(page.inner_text("body")[:4000])
        except Exception as error:  # the page never opened the demo: record it as a failure, with what it showed
            record["opened_login_after_s"] = None
            record["failure"] = f"{type(error).__name__}"
            record["still_showing"] = page.inner_text("#wake-status") if page.url.startswith(wake) else page.url
        browser.close()
    record |= {"pages_shown": shown, "probes": probes, "error_page_shown": is_error(shown, texts)}
    record["probes_answered_503"] = sum(1 for probe in probes if probe["status"] == 503)
    record["demo_afterwards"] = read_directly(record)
    return record


def read_directly(record: dict[str, Any]) -> dict[str, Any]:
    """What the demo answers to a plain request once the browser is done: up, still starting, or paused. The wake
    page can't see this (the browser hides a cross-site reply); a plain client can."""
    import httpx

    demo = "https://loyalty-demo-1023835827965.us-east5.run.app"
    seen: dict[str, Any] = {}
    for path in ("/static/console.css", "/login"):
        try:
            reply = httpx.get(demo + path, timeout=90, follow_redirects=False)
            seen[path] = {
                "status": reply.status_code,
                "content_type": reply.headers.get("content-type", ""),
                "starts": " ".join(reply.text[:160].split()),
            }
        except httpx.HTTPError as error:
            seen[path] = {"error": type(error).__name__}
    return seen


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python scripts/wake_page_check.py")
    parser.add_argument("--out", type=Path, default=Path("wake-check.json"))
    args = parser.parse_args(argv)
    record = check()
    args.out.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(record, indent=2))
    reached = record["opened_login_after_s"] is not None
    return 0 if reached and not record["error_page_shown"] else 1


if __name__ == "__main__":
    sys.exit(main())
