"""Check the fish report with captured public payloads and isolated failure fixtures."""

import argparse
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright

from humboldt_compare import BAY, REGIONS
from humboldt_water import HERE, read, save

PUBLIC = HERE.parents[2] / "ui/public"


def check(browser, folder, region, mode="published", screen=None):
    slug = "bay-delta" if region == BAY else region
    url = "https://tripofisch.com/sturgeon/" + slug + "/"
    base = "/sturgeon/" + slug + "/data/" + region + "/current/" + ("versions/ours/" if region == BAY else "")
    prefix = ("ours-" if region == BAY else "") + region + "-"
    page = browser.new_page(viewport=dict(width=1440, height=965))
    errors, requests = [], []
    page.on("pageerror", lambda e: errors.append(str(e)))

    def respond(route):
        path = urlsplit(route.request.url).path
        name = path.rsplit("/", 1)[-1]
        if name in ("fishing.html", "pages.js", "palette.css"):
            return route.fulfill(path=PUBLIC / name)
        if "/data/" not in path:
            return route.abort()
        requests.append(path)
        if path != base + name or mode == "unavailable":
            return route.fulfill(status=404, body="")
        data = read(folder / (prefix + name))
        if name == "fishing.json":
            if mode == "mismatch":
                data["generated_for_cycle"] = "different"
            if mode == "zero":
                a = data["species"]["california_halibut"]["days"][0]
                a.update(best_score=0, reaches={"tidal": [0, None]})
                d = data["species"]["green_sturgeon_protected"]["days"]
                d[0].update(reaches={"tidal": []})
                d[1].update(in_season=False)
        return route.fulfill(json=data)

    page.route("**/*", respond)
    page.goto(url + "fishing.html", wait_until="domcontentloaded", timeout=18000)
    page.wait_for_function("!document.querySelector('#out').textContent.includes('Loading')", timeout=8000)
    text = page.locator("#out").inner_text()
    rows = page.locator("tbody tr").count()
    assert requests and all(v.startswith(base) for v in requests) and not errors, (requests, errors)
    if mode in ("unavailable", "mismatch"):
        assert "report is unavailable" in text and rows == 0
    elif region == "rhine-meuse":
        assert "publishes no fish habitat" in text and rows == 0
    else:
        fx = read(folder / (prefix + "fishing.json"))
        assert rows == sum(len(s["days"]) for s in fx["species"].values()), (region, rows, text[:140])
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        if region == BAY:
            assert "Sturgeon’s Delta water" in text and "missing temperature" in text
        if region == "columbia":
            assert "Closed" in text
        if region == "humboldt-bay":
            assert "Unavailable" in text and "missing temperature" in text
            if mode == "zero":
                assert "1 of 2 scored" in text and "0 in range" in text and "Outside the model months" in text
                assert page.locator(".score").first.inner_text().startswith("0")
        if screen and mode == "published" and region in (BAY, "humboldt-bay"):
            page.screenshot(path=screen / (region + ".png"))
    page.close()
    return dict(rows=rows, requests=requests)


def verify(folder, channel, screen=None):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=channel, headless=True)
        results = {s: check(browser, folder, s, screen=screen) for s in REGIONS}
        for mode in ("mismatch", "unavailable", "zero"):
            results[mode] = check(browser, folder, "humboldt-bay" if mode == "zero" else BAY, mode)
        browser.close()
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--screen", type=Path)
    args = parser.parse_args()
    both = {channel: verify(args.folder, channel, args.screen) for channel in ("chrome", "msedge")}
    assert both["chrome"] == both["msedge"]
    save(HERE / "browsers.json", both)
    print({k: v["rows"] for k, v in both["chrome"].items()})
