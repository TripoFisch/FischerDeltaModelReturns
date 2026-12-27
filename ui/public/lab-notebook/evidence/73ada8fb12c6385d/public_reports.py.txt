"""Check public Sturgeon reports against the actual cycle and the committed scores."""
import argparse
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from hashlib import sha256
import json
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
SCORES = HERE
BASE = "https://tripofisch.com/sturgeon/"
BAY = "sf-bay-delta"


def timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def scorecards():
    scores = json.loads((SCORES / "forecast-days.json").read_bytes())["regions"]
    for region, values in json.loads((SCORES / "shared-days.json").read_bytes())["regions"].items():
        scores[region].extend(values)
    assert len(scores) == 9
    return scores


def count(comparison):
    if not comparison:
        return "N/A"
    text = f"{comparison['wins']} of {comparison['stations']}"
    return text + (f" ({comparison['ties']} tied)" if comparison.get("ties") else "")


def expected_cells(lead, row, rival):
    if row is None:
        return [str(lead), "No matching measurements"]
    dates = str(row["minDates"])
    if row["minDates"] != row["maxDates"]:
        dates += "–" + str(row["maxDates"])
    error = Decimal(str(row["error"])).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return [
        str(lead), str(row["stations"]), dates, f"{row['pairs']:,}",
        f"{error:,.2f}".rstrip("0").rstrip("."),
        count(row.get(rival)), count(row.get("hold")),
    ]


def check_review(page, path, region, series):
    response = page.goto(path + "validation/?region=" + region, wait_until="domcontentloaded", timeout=55000)
    assert response.ok
    header = page.get_by_role("heading", name="How accurate were forecasts through day 14?")
    header.wait_for(state="visible", timeout=39000)
    tables = header.locator("..").locator("details")
    assert tables.count() == len(series)
    measured = paired = hold = 0
    for table, values in zip(tables.all(), series):
        title = table.locator("summary")
        assert values["label"] in title.inner_text()
        title.click()
        rival = "NOAA" if values.get("area") == "bay" else "DSM2"
        rows = table.locator("tbody tr:visible").evaluate_all(
            "rows => rows.map(row => Array.from(row.cells, c => c.innerText.trim()))"
        )
        assert len(rows) == len(values["days"]) == 14
        for lead, (cells, day) in enumerate(zip(rows, values["days"]), 1):
            expected = expected_cells(lead, day, rival)
            assert cells == expected, (values["label"], lead, cells, expected)
            if day:
                measured += 1
                paired += bool(day.get(rival))
                hold += bool(day.get("hold"))
        title.click()
    return dict(series=len(series), measured_rows=measured, paired_rows=paired, hold_rows=hold)


def check_habitat(page, path, region):
    root = urlsplit(path).path + "data/" + region + "/current/"
    if region == BAY:
        root += "versions/ours/"
    responses = []

    def collect(response):
        if "/data/" in urlsplit(response.url).path:
            responses.append(response)

    page.on("response", collect)
    response = page.goto(path + "fishing.html", wait_until="domcontentloaded", timeout=55000)
    assert response.ok
    page.wait_for_function("!document.querySelector('#out').textContent.includes('Loading')", timeout=35000)
    page.remove_listener("response", collect)
    result = {"url": response.url, "checked_utc": timestamp(), "payloads": {}}
    assert responses and all(r.ok for r in responses)
    data = {}
    for r in responses:
        name = urlsplit(r.url).path.split("/")[-1]
        assert urlsplit(r.url).path == root + name, r.url
        payload = r.body()
        data[name] = json.loads(payload)
        result["payloads"][name] = dict(url=r.url, sha256=sha256(payload).hexdigest())
    index = data["index.json"]
    assert index["region"] == region
    result["issue"] = index["now"]
    text = page.locator("#out").inner_text()
    tables = page.locator("#out table")
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
    if not index.get("fishing"):
        assert "publishes no fish habitat" in text and tables.count() == 0
        result["rows"] = 0
        result["report"] = "unavailable"
        return result
    assert index["fishing"] == "fishing.json"
    report = data["fishing.json"]
    assert report["now"] == index["now"]
    assert report["generated_for_cycle"] in (index["now"], index.get("cycle"))
    if region == BAY:
        assert "Sturgeon’s Delta water" in text
        delta = next(r for r in index["reaches"] if r["id"] == "delta")
        result["delta_fields"] = delta["quality_fields"]
        if "temperature" not in delta["quality_fields"]:
            assert "Delta lacks water temperature" in text
    assert tables.count() == len(report["species"]) > 0
    support = Counter()
    for table, species in zip(tables.all(), report["species"].values()):
        assert table.get_attribute("aria-label") == species["name"]
        rows = table.locator("tbody tr").evaluate_all(
            "rows => rows.map(row => Array.from(row.cells, c => c.innerText.trim()))"
        )
        assert len(rows) == len(species["days"]) == len(report["days"]) > 0
        for cells, day in zip(rows, species["days"]):
            assert cells[0] == day["date"]
            if species["kind"] == "protected":
                assert len(cells) == 2
                support["protected"] += 1
                continue
            assert len(cells) == 4
            score = cells[1].splitlines()[0]
            advice = day.get("bite_advisory") or {}
            if day.get("closed") or advice.get("bite_state") == "closed_season":
                assert score == "Closed"
                support["closed"] += 1
            elif day["best_score"] is None:
                assert score == "Unavailable" and "Unavailable" in cells[2]
                support["missing"] += 1
            else:
                assert float(score) == day["best_score"]
                support["positive" if day["best_score"] else "zero"] += 1
    result.update(rows=sum(support.values()), counts=dict(support), dates=report["days"])
    return result


def run(browser, screen=None):
    results = {}
    for region, values in scorecards().items():
        path = BASE + ("bay-delta" if region == BAY else region) + "/"
        page = browser.new_page(viewport={"width": 1440, "height": 965})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        habitat = check_habitat(page, path, region)
        if screen and region in (BAY, "humboldt-bay", "rhine-meuse", "columbia"):
            page.screenshot(path=screen / (region + ".png"))
        review = check_review(page, path, region, values)
        assert not errors, (region, errors)
        results[region] = dict(habitat=habitat, review=review)
        print(region, habitat["rows"], review, flush=True)
        page.close()
    return results


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("browser", choices=("chrome", "msedge"))
    p.add_argument("output", type=Path)
    p.add_argument("--screen", type=Path)
    args = p.parse_args()
    assert not args.output.exists()
    with sync_playwright() as manager:
        instance = manager.chromium.launch(channel=args.browser, headless=True)
        audit = dict(browser=args.browser, version=instance.version, start_utc=timestamp())
        audit["regions"] = run(instance, args.screen)
        instance.close()
    audit["end_utc"] = timestamp()
    with args.output.open("xb") as dest:
        dest.write((json.dumps(audit, indent=2) + "\n").encode())
