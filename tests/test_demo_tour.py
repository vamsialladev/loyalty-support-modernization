"""The public demo's 2-minute guided tour (LIVE-13, Milestone 15): `app/web/templates/_tour.html`, `static/tour.js`.

Pre-registered (docs/m14-m17-plan.md): at most 8 steps and about 250 words, keyboard operable, dismissible, remembered
per browser, no new external script (the CSP unchanged), and a plain list without JavaScript. Every case it names is a
real sample case, and every page it links to is a real page.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.services import demo_samples
from app.settings import AppSettings
from app.web import console
from tests.arm_a import ArmA, make_arm_a
from tests.browser.test_legacy_e2e import chromium, playwright_api  # noqa: F401  (pytest fixtures)

ROOT = Path(__file__).resolve().parent.parent
TOUR = (ROOT / "app" / "web" / "templates" / "_tour.html").read_text(encoding="utf-8")
SCRIPT = (ROOT / "app" / "web" / "static" / "tour.js").read_text(encoding="utf-8")
BODY = TOUR.split("#}", 1)[1]  # without the template comment
STEPS = re.findall(r"<li data-step=\"([a-z-]+)\">(.*?)</li>", BODY, re.S)


def words(html: str) -> int:
    return len(re.sub(r"<[^>]+>", " ", html).split())


def test_at_most_8_steps_and_about_250_words() -> None:
    assert 5 <= len(STEPS) <= 8
    assert len({key for key, _ in STEPS}) == len(STEPS)
    assert words(BODY) <= 260, words(BODY)


def test_every_case_it_names_is_a_sample_case() -> None:
    texts = " ".join(s.request.text + " " + (s.request.form_name or "") for s in demo_samples.SAMPLES)
    named = re.findall(r"Open ([A-Z][a-z]+ [A-Z][a-z]+)'s case|([A-Z][a-z]+ [A-Z][a-z]+)'s case", BODY)
    names = {a or b for a, b in named}
    assert names == {"Clara Kowalski", "Thomas Costa", "Michael Ortega"}
    for name in names:
        assert name in texts, name


@pytest.fixture
def arm(mock_template: dict[str, Any], tmp_path: Path) -> ArmA:
    return make_arm_a(mock_template, tmp_path)


def demo_client(arm: ArmA, public: bool = True) -> TestClient:
    return TestClient(create_app(AppSettings(database_url=arm.app_url, public_demo_mode=public), arm.factory()))


def test_every_link_in_the_tour_is_a_real_page(arm: ArmA) -> None:
    client = demo_client(arm)
    for href in re.findall(r'href="(/[^"]*)"', BODY):
        assert client.get(href, follow_redirects=False).status_code in {200, 303}, href  # 303: sign in first
    for link in re.findall(r'<a [^>]*href="https://[^"]+"[^>]*>', BODY):
        assert 'rel="noopener noreferrer"' in link


def test_only_the_public_demo_shows_the_tour_and_the_csp_is_unchanged(arm: ArmA) -> None:
    page = demo_client(arm).get("/login")
    assert 'data-testid="tour"' in page.text and '<script src="/static/tour.js" defer></script>' in page.text
    assert page.headers["Content-Security-Policy"] == console.CSP
    assert "script-src 'self';" in console.CSP and "unsafe-inline" not in console.CSP
    assert 'data-testid="tour"' not in demo_client(arm, public=False).get("/login").text
    assert "<script>" not in TOUR and " style=" not in TOUR and "innerHTML" not in SCRIPT


@pytest.mark.browser
def test_the_tour_works_by_keyboard_and_is_remembered(arm: ArmA, chromium: Any) -> None:  # noqa: F811
    client = demo_client(arm)
    site = "http://demo.test"
    context = chromium.new_context()
    page = context.new_page()

    def serve(route: Any) -> None:
        path = route.request.url[len(site) :] or "/"
        answer = client.get(path, follow_redirects=False)
        route.fulfill(status=answer.status_code, headers=dict(answer.headers), body=answer.content)

    context.route(f"{site}/**", serve)
    try:
        page.goto(f"{site}/login")
        count = page.locator(".tour-count")
        playwright_api.expect(count).to_have_text(f"Step 1 of {len(STEPS)}")
        assert page.locator("#tour li[data-step]:visible").count() == 1  # one step at a time
        page.locator(".tour-next").focus()
        for n in range(2, len(STEPS) + 1):
            page.keyboard.press("Enter")
            playwright_api.expect(count).to_have_text(f"Step {n} of {len(STEPS)}")
        playwright_api.expect(page.locator(".tour-next")).to_have_text("Done")
        page.keyboard.press("ArrowLeft")
        playwright_api.expect(count).to_have_text(f"Step {len(STEPS) - 1} of {len(STEPS)}")
        page.keyboard.press("Escape")
        playwright_api.expect(page.locator("#tour")).to_be_hidden()
        playwright_api.expect(page.locator("#tour-show")).to_be_focused()
        page.reload()
        playwright_api.expect(page.locator("#tour")).to_be_hidden()  # remembered in this browser
        page.locator("#tour-show").press("Enter")
        playwright_api.expect(count).to_have_text(f"Step 1 of {len(STEPS)}")
    finally:
        context.close()


@pytest.mark.browser
def test_without_javascript_the_tour_is_a_plain_list(arm: ArmA, chromium: Any) -> None:  # noqa: F811
    client = demo_client(arm)
    context = chromium.new_context(java_script_enabled=False)
    page = context.new_page()
    context.route(
        "http://demo.test/**",
        lambda route: route.fulfill(
            status=200, content_type="text/html", body=client.get(route.request.url[len("http://demo.test") :]).content
        ),
    )
    try:
        page.goto("http://demo.test/login")
        assert page.locator("#tour li[data-step]:visible").count() == len(STEPS)
        assert page.locator("#tour-show").is_hidden()
    finally:
        context.close()
