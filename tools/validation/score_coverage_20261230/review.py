"""Exercise the release's real compiled calendar with offline report copies.

SCR points at the check.py input folder containing dist/ from Vite and demo/.
CARD is a local 2.1.4 scorecard. SHELL_BIN is the Chromium executable.
Intercept all requests. The fixture supplies only the report-specific files.
"""

import json
import os
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

work = Path(os.environ["SCR"])
dist = work / "dist"
card = Path(os.environ["CARD"])
origin = "https://sturgeon.invalid"
out = {}


def check(browser, region):
    root = f"/sturgeon/{region}/"
    fixtures = work / "demo" / region
    calendar = json.loads((fixtures / "forecasts.json").read_bytes())
    tidal = json.loads((fixtures / "tidal-forecasts.json").read_bytes())
    errors = []
    baseline = sum(1 for row in calendar["rows"] if row[1] != "tidal")
    capability = {r["name"] for r in tidal["stations"] if r["scores"]["next_day"]}
    rows = [r for r in calendar["rows"] if r[1] == "tidal"]
    dates = {(r[2], r[3]) for r in rows}
    page = browser.new_page(
        viewport={"width": 1300, "height": 900}, service_workers="block"
    )
    page.set_default_timeout(9000)
    page.on("pageerror", lambda e: errors.append(str(e)))

    def local(route):
        req = route.request
        url = urlsplit(req.url)
        if req.method != "GET" or url.hostname != "sturgeon.invalid":
            return route.abort()
        q = url.path.removeprefix(root)
        if q == "validation/":
            file = dist / "regional" / region / q / "index.html"
        elif q in {
            f"data/{region}/validation/{name}"
            for name in ("forecasts.json", "tidal-forecasts.json")
        }:
            file = fixtures / Path(q).name
        elif url.path == "/sturgeon/scorecards/2.1.4.json":
            file = card
        elif q in ("blocks.json", "validation.json") or q.startswith("assets/"):
            file = dist / q
            assert file.resolve().is_relative_to(dist.resolve())
        else:
            return route.fulfill(status=404, body="")
        return route.fulfill(path=str(file))

    page.route("**/*", local)
    page.goto(f"{origin}{root}validation/?region={region}")
    page.locator(".history summary").first.click()
    page.get_by_role("radio", name="Published tidal forecasts").click()
    cells = page.locator("svg.matrix rect[role=presentation]")
    assert cells.count() == len(dates)
    assert all(
        color != "url(#none)"
        for color in cells.evaluate_all(
            "(items) => items.map(x => x.getAttribute('fill'))"
        )
    )
    cells.first.hover()
    assert "matched pairs" in page.locator(".readout").inner_text()
    assert not page.locator(".barkey").count()
    assert len(capability) == page.locator(".points li").count()
    page.locator(".points li button").first.click()
    assert page.locator(".hourly").count() == 0
    page.locator("section.tidal").get_by_role("button", name="Next day").click()
    page.locator("section.tidal details").first.locator("summary").click()
    assert page.locator(
        "table[aria-label='Daily forecast errors'] tbody tr"
    ).count() == len(rows)
    if region == "bosporus":
        assert "2026-12-04 13:45 UTC" in page.locator("section.tidal").inner_text()
    assert not errors, errors
    out[region] = {
        "cells": len(dates),
        "stations": len(capability),
        "rows": len(rows),
        "prior_ordinary_rows": baseline,
        "page_errors": errors,
    }
    page.close()


with sync_playwright() as pw:
    browser = pw.chromium.launch(
        headless=True,
        executable_path=os.environ["SHELL_BIN"],
        args=[
            "--disable-background-networking",
            "--disable-sync",
            "--disable-extensions",
            "--host-resolver-rules=MAP * ~NOTFOUND",
        ],
    )
    for f in sorted((work / "demo").iterdir()):
        check(browser, f.name)
    print(json.dumps({"browser": browser.version, "reports": out}, indent=2))
    browser.close()
