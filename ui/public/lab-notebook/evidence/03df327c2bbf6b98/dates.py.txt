"""Chromium check for the inclusive end of a synthetic shared week."""
import json
import os
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright


def check(browser, mode):
    page = browser.new_page()
    page.set_default_timeout(5000)
    now = int(datetime.fromisoformat("2026-12-30T00:00+00:00").timestamp())
    day = 86400
    index = {"region": "sf-bay-delta", "cycle": "20261230T1100Z", "now": "2026-12-30T11:00Z",
             "reaches": [], "overlays": "overlays.json", "status": "ok"}
    area = {"site": "area:delta", "t": now}
    overlay = {"stations": [], "structures": [], "soil_moisture": {"areas": [area]}}
    if mode != "legacy":
        sample = {"result": "http-404", "through": now - day}
        if mode == "held":
            sample["latest_day"] = now - 13 * day
            area.update(et_7d_mm=5, et_samples=6, et_day_end=now - 13 * day)
        index["fetch_status"] = {"attempts": 0, "failed": [], "failures": 0, "finished": now,
                                 "openet": {"samples": {"area:delta/s1": sample}, "attempted": now}}

    def serve(route):
        name = urlsplit(route.request.url).path.split("/")[-1]
        if name in ("pages.js", "check.html"):
            return route.fulfill(path=Path("ui/public") / name)
        if name in ("index.json", "overlays.json"):
            return route.fulfill(json=index if name == "index.json" else overlay)
        return route.fulfill(status=404, body="")

    page.route("**/*", serve)
    page.goto("https://test.invalid/check.html")
    page.wait_for_function('!document.querySelector("#out").textContent.includes("Loading")')
    text = page.locator("#out").inner_text()
    assert "Failed:" not in text, text[:170]
    assert ("http-404" in text) == (mode != "legacy")
    if mode == "held":
        assert "2026-12-29" in text and "2026-12-17" in text
        row = page.locator("tr").filter(has_text="2026-12-16")
        assert row.locator("td").all_text_contents()[-2:] == ["2026-12-16", "13"]
    elif mode == "empty":
        assert "unknown" in text and "2026-12-16" not in text
    page.close()
    return mode


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("SHELL_BIN"), headless=True)
        cases = [check(browser, mode) for mode in ("held", "empty", "legacy")]
        print(json.dumps({"chromium": browser.version, "passed": cases,
                          "requested": "2026-12-29", "held_box": "2026-12-17",
                          "week_last_included": "2026-12-16", "days_behind": 13}, indent=2))
        browser.close()
