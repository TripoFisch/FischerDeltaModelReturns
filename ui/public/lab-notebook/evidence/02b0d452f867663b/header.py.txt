"""Check the built map header offline using synthetic index fixtures.

Run after building ui/dist. Playwright and Chromium required. Deliberately
stop before loading geometry. No maps, measurements or network access are needed.
"""
import json
import mimetypes
import os
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

DIST = Path("ui/dist").resolve()
SEA = {"id": "sea", "now": "2026-12-29T22:00Z"}
BASE = {"id": "river", "kind": "river-routing"}
ROOT = "https://test.invalid/"
CASES = [
    ("linked reach sea", [BASE, SEA], "Offshore update delayed. Showing offshore data from 2026-12-29 22:00 UTC."),
    ("sea", [BASE], "Offshore forecast unavailable for this update."),
    ("sea", [BASE, {"id": "sea", "now": "bad clock"}], "Offshore update delayed. The offshore forecast time is unavailable."),
    ("temperature", [BASE, SEA], "Some parts of this forecast may be missing or out of date."),
    ("ok", [BASE, SEA], ""),
    ("legacy", [BASE], ""),
]


def check(browser, step, reaches, expected):
    page = browser.new_page()
    page.set_default_timeout(4500)
    index = {"reaches": reaches, "now": "2026-12-30T11:00Z", "release": "test-build"}
    if step != "legacy":
        index.update(status="ok" if step == "ok" else "degraded")
        if step != "ok":
            index["problems"] = [{"step": step, "error": "do-not-display /private"}]

    def serve(route):
        url = route.request.url
        if not url.startswith(ROOT):
            return route.abort()
        name = urlsplit(url).path.lstrip("/") or "index.html"
        if name == "data/rhine-meuse/current/index.json":
            return route.fulfill(json=index)
        if name.endswith("/geometry/river.json"):
            return route.abort()
        path = (DIST / name).resolve()
        if path.is_relative_to(DIST) and path.is_file():
            return route.fulfill(path=path, content_type=mimetypes.guess_type(path)[0])
        return route.abort()

    page.route("**/*", serve)
    page.goto(ROOT + "?region=rhine-meuse", wait_until="domcontentloaded")
    page.locator("header .release-line").filter(has_text="test-build").first.wait_for()
    actual = page.locator("header .forecast-notice").all_text_contents()
    assert actual == ([expected] if expected else []), actual
    assert "do-not-display" not in page.locator("body").inner_text()
    page.locator("header .brand-toggle").click()
    assert bool(page.locator(".brand-toggle.has-notice").count()) == bool(expected)
    page.unroute_all(behavior="wait")
    page.close()
    return {"case": step, "notice": actual, "collapsed_badge": bool(expected)}


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("SHELL_BIN"), headless=True)
        results = [check(browser, *case) for case in CASES]
        print(json.dumps({"chromium": browser.version, "cases": results}, indent=2))
        browser.close()
