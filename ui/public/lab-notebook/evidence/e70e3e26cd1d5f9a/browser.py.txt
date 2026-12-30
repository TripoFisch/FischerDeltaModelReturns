"""Verify the selected comparator and the Sturgeon-only empty state in Chromium."""

import json
import os
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

DIST = Path(os.environ["SCR"]) / "dist"
ORIGIN = "https://sturgeon.invalid"


def check(browser, slug, region):
    root = "/sturgeon/" + slug + "/"
    errors = []
    page = browser.new_page(
        viewport={"width": 1440, "height": 920}, service_workers="block"
    )
    page.set_default_timeout(6000)
    page.on("pageerror", lambda e: errors.append(str(e)))
    report = {
        "region": region,
        "window_days": 30,
        "generated": 978566400,
        "points": [
            {
                "site": "test",
                "source": "fixture",
                "name": "Test instrument",
                "reach": "river",
                "parameter": "discharge",
            }
        ],
        "columns": [
            "point",
            "kind",
            "issue_day",
            "target_day",
            "lead_days",
            "n",
            "bias",
            "rmse",
            "persistence_n",
            "persistence_rmse",
            "skill_vs_persistence",
            "source_n",
            "source_rmse",
            "skill_vs_source",
        ],
        "rows": [
            [0, "live", "2001-01-01", "2001-01-02", 1, 24, 0, 2, 24, 1, -1, 24, 4, 0.5],
            [
                0,
                "live",
                "2001-01-02",
                "2001-01-03",
                1,
                24,
                0,
                20,
                24,
                1,
                -19,
                6,
                4,
                0.5,
            ],
        ],
    }

    def local(route):
        url = urlsplit(route.request.url)
        if url.hostname != "sturgeon.invalid" or route.request.method != "GET":
            return route.abort()
        q = url.path.removeprefix(root)
        if q == "validation/":
            file = DIST / "regional" / slug / "validation/index.html"
        elif q.endswith("/validation/forecasts.json"):
            return route.fulfill(json=report)
        elif q in ("blocks.json", "validation.json") or q.startswith("assets/"):
            file = DIST / q
            assert file.resolve().is_relative_to(DIST.resolve())
        else:
            return route.fulfill(status=404, body="")
        return route.fulfill(path=str(file))

    page.route("**/*", local)
    page.goto(ORIGIN + root + "validation/?region=" + region)
    page.locator(".history summary").first.click()
    history = page.locator(".history")
    if region == "sf-bay-delta":
        assert "No matching readings are available" in history.inner_text()
        assert history.locator("svg.matrix").count() == 0
        history.get_by_role("radio", name="DSM2 comparison").click()
    cells = history.locator("svg.matrix rect[role=presentation]")
    assert cells.count() == 2
    history.get_by_role("radio", name="Compared with the original estimate").click()
    cells.first.hover()
    text = history.inner_text()
    assert "original estimate 4.00" in text, text[:750]
    cells.last.hover()
    assert "comparison covers 6 readings" in history.inner_text()
    assert history.locator(".column .bars").count() == 0
    history.get_by_role("radio", name="Compared with no change").click()
    cells.first.hover()
    assert "holding the last reading 1.00" in history.inner_text()
    assert not errors, errors
    page.close()
    return {
        "region": region,
        "squares": 2,
        "partial_pairs": 6,
        "source_error": 4,
        "held_error": 1,
        "reference_only": region == "sf-bay-delta",
    }


with sync_playwright() as driver:
    browser = driver.chromium.launch(
        headless=True,
        executable_path=os.environ["SHELL_BIN"],
        args=[
            "--disable-background-networking",
            "--disable-sync",
            "--disable-extensions",
            "--host-resolver-rules=MAP * ~NOTFOUND",
        ],
    )
    print(
        json.dumps(
            {
                "browser": browser.version,
                "checks": [
                    check(browser, "ny-harbor", "ny-harbor"),
                    check(browser, "bay-delta", "sf-bay-delta"),
                ],
            },
            indent=2,
        )
    )
    browser.close()
