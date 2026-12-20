"""Smoke-test each replay from disk. Set CHROMIUM to a browser executable if needed."""

from playwright.sync_api import sync_playwright
from pathlib import Path
import os

expected = dict(
    dispatch="60,477",
    uncertainty="0.003906",
    parts="9.9",
    orchard="4 zones",
    triage="events",
    agent="3,096",
)
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
    errors = []
    page = browser.new_page()
    page.on("pageerror", lambda error: errors.append(str(error)))
    paths = sorted(Path(".").glob("*/index.html"))
    assert len(paths) == 18
    for width in [360, 1280]:
        page.set_viewport_size(dict(width=width, height=800))
        for path in paths:
            page.goto(path.absolute().as_uri())
            key = path.parent.name
            result = page.locator("#lab > div")
            initial = result.inner_text()
            if width == 360:
                print(key, initial.splitlines()[0])
            assert expected.get(key, "") in initial, (key, initial)
            assert not errors, errors
            assert page.evaluate(
                "document.documentElement.scrollWidth <= innerWidth"
            ), key
            page.locator("#study summary").click()
            assert page.locator("#study table").is_visible()
            assert page.evaluate(
                "document.documentElement.scrollWidth <= innerWidth"
            ), key
            for el in page.locator("#lab select,#lab input").all():
                if el.evaluate("e=>e.tagName") == "SELECT":
                    for i in range(el.locator("option").count()):
                        el.select_option(index=i)
                        assert "NaN" not in result.inner_text()
                else:
                    for prop in ["min", "max"]:
                        el.evaluate(
                            "(e,p)=>{e.value=e[p];e.dispatchEvent(new Event('input',{bubbles:true}))}",
                            prop,
                        )
                        assert "NaN" not in result.inner_text()
            assert initial != result.inner_text(), key
            page.locator("#lab button").click()
            assert result.inner_text() == initial, key
            assert not errors, errors
    browser.close()
