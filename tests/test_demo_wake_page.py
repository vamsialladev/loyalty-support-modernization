"""The wake page for vamsialla.com (LIVE-06): `site/loyalty-demo.html` and `site/assets/demo-wake.js`.

Static checks hold the page to the portfolio site's rules (CSP without 'unsafe-inline', every inline script hashed,
the demo's origin in style-src only, external links with rel="noopener noreferrer") and to the demo's facts (probe
the demo's own stylesheet, never /healthz; the labels; the honest notes).

Browser tests serve both files from a fake vamsialla.com and fake a waking demo. The bug they hold (found live,
2026-11-29): while Cloud Run started the instance, Google's front end answered with its own 503 page ("The service you
requested is not available yet"), and the old script, which couldn't read the reply, took that for "awake" and sent
the visitor to it. Now only the demo's real stylesheet counts.
"""

from __future__ import annotations

import base64
import hashlib
import re
from pathlib import Path
from typing import Any

import pytest

from tests.browser.test_legacy_e2e import chromium, playwright_api  # noqa: F401  (pytest fixtures)

ROOT = Path(__file__).resolve().parent.parent
PAGE = (ROOT / "site" / "loyalty-demo.html").read_text(encoding="utf-8")
SCRIPT = (ROOT / "site" / "assets" / "demo-wake.js").read_text(encoding="utf-8")
DEMO = "https://loyalty-demo-1023835827965.us-east5.run.app"
PROBE = f"{DEMO}/static/console.css"
SITE = "https://vamsialla.test"
PAUSED = "The demo is paused (monthly budget reached), please check back soon."  # the owner's words, 2026-12-01
# What Google's front end sent during the cold start the owner hit (2026-11-29), as HTML with a 503.
NOT_AVAILABLE_YET = (
    "<html><head><title>Error 503 (Server Error)!!1</title></head><body><h1>Error: Server Error</h1>"
    "<p>The service you requested is not available yet. Please try again in 30 seconds.</p></body></html>"
)


def csp() -> dict[str, list[str]]:
    content = re.search(r'http-equiv="Content-Security-Policy" content="([^"]+)"', PAGE)
    assert content, "the page has no CSP meta tag"
    return {part.split()[0]: part.split()[1:] for part in content.group(1).split("; ")}


def test_the_demo_url_matches_the_readme_and_the_hosting_guide() -> None:
    assert DEMO in (ROOT / "README.md").read_text(encoding="utf-8")
    assert f'id="wake-link" href="{DEMO}/login"' in PAGE  # the script reads its target from this one link


def test_it_probes_the_demos_own_stylesheet_never_healthz_and_never_a_blind_fetch() -> None:
    assert "healthz" not in PAGE
    assert "healthz" not in SCRIPT.replace("Never /healthz", "")  # only the comment explaining why may name it
    assert '"/static/console.css"' in SCRIPT and '"?wake="' in SCRIPT  # a fresh URL each try: no cached "awake"
    assert "fetch(" not in SCRIPT.split("*/", 1)[1]  # a cross-site fetch can't read the reply: that was the bug
    assert 'sheet.media = "print"' in SCRIPT and "removeChild(sheet)" in SCRIPT  # never applied on screen
    assert PAUSED in SCRIPT  # shown when the host refuses at once, again and again
    assert (ROOT / "app" / "web" / "static" / "console.css").is_file()  # the probe's file exists in the app


def test_the_csp_allows_the_demo_for_its_stylesheet_only_and_no_unsafe_inline() -> None:
    policy = csp()
    assert DEMO in policy["style-src"]
    for directive, sources in policy.items():
        assert "'unsafe-inline'" not in sources, directive
        if directive != "style-src":
            assert DEMO not in sources, directive
    assert policy["default-src"] == ["'self'"]


def test_every_inline_script_is_allowed_by_its_hash() -> None:
    allowed = set(csp()["script-src"])
    inline = re.findall(r"<script>(.*?)</script>", PAGE, re.S)
    assert len(inline) == 2  # the site's theme and GoatCounter checks, byte for byte
    for body in inline:
        digest = base64.b64encode(hashlib.sha256(body.encode("utf-8")).digest()).decode()
        assert f"'sha256-{digest}'" in allowed
    assert '<script src="assets/demo-wake.js" defer></script>' in PAGE
    assert ' style="' not in PAGE  # the site allows no inline styles


def test_external_links_open_safely_and_the_page_is_labelled_honestly() -> None:
    for link in re.findall(r'<a [^>]*href="https://[^"]+"[^>]*>', PAGE):
        if "vamsialla.com" not in link:
            assert 'rel="noopener noreferrer"' in link, link
    text = " ".join(PAGE.split())
    assert "mock AI and synthetic data" in text and "fictional hotel group" in text
    label = "about 10 seconds after a quiet spell (longer on the first visit of the day, when the daily reset runs)"
    assert label in text  # the 5.9 label (owner, 2026-11-27), measured (M12 row 47)
    assert "<h1>Waking the demo, about 15 s</h1>" in PAGE  # the owner's wording, 2026-11-29
    assert "20 s" not in text and "20 seconds" not in text and "about 90" not in text  # the old wait is gone
    assert "spending cap" in text and "not available yet" in text and "keeps waiting" in text
    assert "can't tell" not in text  # it can now: only the demo's own file counts
    assert '<meta name="robots" content="noindex, follow">' in PAGE
    assert PAGE.count("<h1>") == 1 and 'role="status"' in PAGE


def test_no_nav_item_is_marked_current() -> None:
    """The page isn't a section of the site, so the site's own `site_sync.py --check` wants no current item. The
    first copy, taken from now.html, still marked Now as current and failed that check (verification log M12 row 46)."""
    assert 'aria-current="page"' not in PAGE
    assert 'class="more current"' not in PAGE


def disabled(page: Any) -> bool:
    link = page.locator("#wake-link")
    return link.get_attribute("href") is None and link.get_attribute("aria-disabled") == "true"


def test_the_waits_are_the_owners_90_s_note_and_a_5_minute_last_resort() -> None:
    """LIVE-09 (owner, 2026-12-01): "taking longer than usual" after 90 s, not 120 s."""
    assert "Number(root.wakeSlowMs || 90000)" in SCRIPT
    assert "Number(root.wakeGiveUpMs || 300000)" in SCRIPT
    assert '<p id="wake-slow" class="small" hidden>This is taking longer than usual.' in PAGE
    assert 'id="wake-offline"' in PAGE and 'href="projects/loyalty-safe-ai-caching.html"' in PAGE


def fast(retry_ms: int, slow_ms: int) -> str:
    timing = f'data-wake-retry-ms="{retry_ms}" data-wake-retry-cap-ms="{retry_ms * 2}" data-wake-slow-ms="{slow_ms}"'
    return PAGE.replace('<html lang="en">', f'<html lang="en" {timing}>')


def run_page(chromium: Any, waking: Any, body: str) -> tuple[Any, Any, list[str], list[str]]:  # noqa: F811
    """Open the wake page against a fake demo. `waking(route, n)` answers the n-th request to the demo, any path, and
    returns True once it has answered for itself (as Cloud Run does once the instance is up); after that the demo
    answers normally. Returns the context, the page, the probe URLs and every page the visitor's tab showed, with its
    status."""
    probes: list[str] = []
    shown: list[str] = []
    seen = {"demo": 0, "up": False}
    context = chromium.new_context()
    page = context.new_page()

    def navigated(response: Any) -> None:
        if response.request.is_navigation_request() and response.frame == page.main_frame:
            shown.append(f"{response.status} {response.url}")

    page.on("response", navigated)

    def serve(route: Any) -> None:
        url = route.request.url
        if url == f"{SITE}/loyalty-demo.html":
            route.fulfill(status=200, content_type="text/html", body=body)
        elif url == f"{SITE}/assets/demo-wake.js":
            route.fulfill(status=200, content_type="text/javascript", body=SCRIPT)
        elif url.startswith(DEMO):
            if url.startswith(PROBE):
                probes.append(url)
            seen["demo"] += 1
            if not seen["up"] and waking(route, seen["demo"]):
                return
            seen["up"] = True
            if url.startswith(PROBE):
                route.fulfill(status=200, content_type="text/css", body="body{}")
            else:
                route.fulfill(status=200, content_type="text/html", body="<title>Sign in</title>the demo")
        else:
            route.fulfill(status=404, body="")  # fonts, styles, analytics: not needed here

    context.route("**/*", serve)
    page.goto(f"{SITE}/loyalty-demo.html")
    return context, page, probes, shown


@pytest.mark.browser
def test_googles_not_available_yet_page_means_still_waking(chromium: Any) -> None:  # noqa: F811
    def waking(route: Any, n: int) -> bool:
        if n <= 3:  # Google's front end answers while the instance starts
            route.fulfill(status=503, content_type="text/html; charset=UTF-8", body=NOT_AVAILABLE_YET)
            return True
        return False

    context, page, probes, shown = run_page(chromium, waking, fast(150, 60_000))
    try:
        playwright_api.expect(page.locator("#wake-status")).to_contain_text("Waking the demo, about 15 s")
        page.wait_for_url(f"{DEMO}/login", timeout=20_000)
        assert page.title() == "Sign in"
        assert len(probes) == 4 and len(set(probes)) == 4  # three 503s waited through, each try a fresh URL
        assert all(p.startswith(f"{PROBE}?wake=") for p in probes)
        assert shown == [f"200 {SITE}/loyalty-demo.html", f"200 {DEMO}/login"]  # never Google's error page
    finally:
        context.close()


@pytest.mark.browser
def test_a_refused_connection_also_means_still_waking(chromium: Any) -> None:  # noqa: F811
    def waking(route: Any, n: int) -> bool:
        if n <= 2:
            route.abort("connectionrefused")
            return True
        return False

    context, page, probes, shown = run_page(chromium, waking, fast(150, 60_000))
    try:
        page.wait_for_url(f"{DEMO}/login", timeout=20_000)
        assert len(probes) == 3 and shown == [f"200 {SITE}/loyalty-demo.html", f"200 {DEMO}/login"]
    finally:
        context.close()


@pytest.mark.browser
def test_a_demo_that_stays_unavailable_keeps_the_visitor_here(chromium: Any) -> None:  # noqa: F811
    def waking(route: Any, n: int) -> bool:
        route.fulfill(status=503, content_type="text/html; charset=UTF-8", body=NOT_AVAILABLE_YET)
        return True  # never wakes

    context, page, probes, shown = run_page(chromium, waking, fast(100, 60_000))
    try:
        playwright_api.expect(page.locator("#wake-status")).to_have_text(PAUSED, timeout=10_000)
        playwright_api.expect(page.locator("#wake-slow")).to_be_visible()
        assert page.evaluate("document.documentElement.dataset.wakeState") == "paused"
        page.wait_for_timeout(1_000)
        assert len(probes) == 5  # five quick refusals in a row, then it stopped: no waiting forever
        assert shown == [f"200 {SITE}/loyalty-demo.html"]  # it never sent the visitor anywhere
        assert disabled(page)  # LIVE-09: nothing to open while paused, so the button stays off
        in_flight = page.evaluate(f"document.querySelectorAll('link[href^=\"{PROBE}\"]').length")
        assert in_flight == 0  # each probe is removed when it settles; none piles up or styles the page
    finally:
        context.close()


@pytest.mark.browser
def test_slow_refusals_are_a_cold_start_not_a_pause(chromium: Any) -> None:  # noqa: F811
    """A cold start holds the request until the instance is ready, so a refusal that took time doesn't count toward
    "paused", however many come in a row."""
    import time

    def waking(route: Any, n: int) -> bool:
        if n <= 6:
            time.sleep(0.6)  # held, as Cloud Run holds a request while the instance starts
            route.fulfill(status=503, content_type="text/html; charset=UTF-8", body=NOT_AVAILABLE_YET)
            return True
        return False

    body = fast(100, 60_000).replace('<html lang="en" ', '<html lang="en" data-wake-fast-ms="400" ')
    context, page, probes, shown = run_page(chromium, waking, body)
    try:
        page.wait_for_url(f"{DEMO}/login", timeout=30_000)
        assert len(probes) == 7 and shown == [f"200 {SITE}/loyalty-demo.html", f"200 {DEMO}/login"]
    finally:
        context.close()


@pytest.mark.browser
def test_the_button_stays_off_until_the_demo_answers(chromium: Any) -> None:  # noqa: F811
    """LIVE-09: while Google answers "not available yet", "Open the demo now" can't be followed, so nobody reaches
    that page by hand either."""
    states: list[bool] = []

    def waking(route: Any, n: int) -> bool:
        if n <= 4:
            route.fulfill(status=503, content_type="text/html; charset=UTF-8", body=NOT_AVAILABLE_YET)
            return True
        return False

    context, page, _probes, shown = run_page(chromium, waking, fast(300, 60_000))
    try:
        playwright_api.expect(page.locator("#wake-link")).to_have_attribute("aria-disabled", "true")
        states.append(disabled(page))
        page.locator("#wake-link").click(force=True)  # a click on the disabled button goes nowhere
        page.wait_for_timeout(200)
        states.append(disabled(page))
        page.wait_for_url(f"{DEMO}/login", timeout=20_000)
        assert states == [True, True]
        assert shown == [f"200 {SITE}/loyalty-demo.html", f"200 {DEMO}/login"]
    finally:
        context.close()


@pytest.mark.browser
def test_a_slow_wake_says_so_and_keeps_trying(chromium: Any) -> None:  # noqa: F811
    def waking(route: Any, n: int) -> bool:
        if n <= 6:
            route.fulfill(status=503, content_type="text/html; charset=UTF-8", body=NOT_AVAILABLE_YET)
            return True
        return False

    body = fast(150, 700).replace('<html lang="en" ', '<html lang="en" data-wake-fast-ms="0" ')  # never "paused"
    context, page, _probes, _shown = run_page(chromium, waking, body)
    try:
        playwright_api.expect(page.locator("#wake-slow")).to_be_visible(timeout=5_000)
        playwright_api.expect(page.locator("#wake-slow")).to_contain_text("This is taking longer than usual")
        page.wait_for_url(f"{DEMO}/login", timeout=20_000)  # the note didn't stop it
    finally:
        context.close()


@pytest.mark.browser
def test_offline_mode_says_so_and_never_contacts_the_demo(chromium: Any) -> None:  # noqa: F811
    """LIVE-09 (d), LIVE-11: for the end of the free trial, one attribute retires the demo gracefully."""
    calls: list[int] = []

    def waking(route: Any, n: int) -> bool:
        calls.append(n)
        return False

    body = fast(100, 60_000).replace('<html lang="en" ', '<html lang="en" data-demo-offline ')
    context, page, probes, _shown = run_page(chromium, waking, body)
    try:
        playwright_api.expect(page.locator("#wake-status")).to_have_text("The live demo is offline.")
        playwright_api.expect(page.locator("main h1")).to_have_text("The live demo is offline")
        playwright_api.expect(page.locator("#wake-offline")).to_be_visible()
        page.wait_for_timeout(1_000)
        assert calls == [] and probes == []  # not one request to Cloud Run
        assert disabled(page) and page.evaluate("document.documentElement.dataset.wakeState") == "offline"
    finally:
        context.close()


@pytest.mark.browser
def test_after_the_give_up_time_the_button_comes_back_as_a_last_resort(chromium: Any) -> None:  # noqa: F811
    def waking(route: Any, n: int) -> bool:
        route.fulfill(status=503, content_type="text/html; charset=UTF-8", body=NOT_AVAILABLE_YET)
        return True

    body = fast(100, 60_000).replace(
        '<html lang="en" ', '<html lang="en" data-wake-fast-ms="0" data-wake-give-up-ms="1500" '
    )
    context, page, _probes, shown = run_page(chromium, waking, body)
    try:
        playwright_api.expect(page.locator("#wake-link")).to_have_text("Try opening the demo anyway", timeout=10_000)
        assert page.locator("#wake-link").get_attribute("href") == f"{DEMO}/login"
        assert page.locator("#wake-link").get_attribute("aria-disabled") is None
        assert shown == [f"200 {SITE}/loyalty-demo.html"]  # it still didn't send the visitor anywhere by itself
    finally:
        context.close()


def test_the_cold_start_check_counts_any_5xx_or_googles_text_as_an_error() -> None:
    from scripts.wake_page_check import is_error

    ok = [{"status": 200, "url": "https://vamsialla.com/loyalty-demo.html"}, {"status": 200, "url": f"{DEMO}/login"}]
    assert not is_error(ok, ["Sign in"])
    assert is_error([*ok[:1], {"status": 503, "url": f"{DEMO}/login"}], [])
    assert is_error(ok, ["Error: Server Error The service you requested is not available yet."])


def test_the_cold_start_workflow_reads_no_secret_waits_first_and_keeps_its_record() -> None:
    import yaml

    text = (ROOT / ".github" / "workflows" / "wake-page-cold-start.yml").read_text(encoding="utf-8")
    workflow = yaml.safe_load(text)
    assert "secrets." not in text and workflow["permissions"] == {"contents": "read"}
    for forbidden in ("gcloud", "neon.tech", "run.app"):
        assert forbidden not in text  # it opens the public wake page only, and never touches Cloud Run's settings
    steps = workflow["jobs"]["cold-start"]["steps"]
    names = [step.get("name", "") for step in steps]
    assert names.index("Wait with the demo untouched, so it scales to zero") < names.index(
        "Open vamsialla.com/loyalty-demo.html headless and record what the tab shows"
    )
    assert any(step.get("uses", "").startswith("actions/upload-artifact@") for step in steps)
