"""Exercise a local ui/dist build in a fresh desktop browser for each region.

Requires optional Python Playwright and an installed browser. Defaults to
the local data server described in ui/README.md. With --public-data only
the public forecasts and basemap are fetched. Never submits a model edit.
"""

import argparse
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "ui" / "dist"
WORDS = json.loads((ROOT / "text/en.json").read_text(encoding="utf-8"))
# Revisit reported problem areas. Otherwise use the region's opening view.
VIEWS = {
    "sf-bay-delta": "9.45/37.8304/-122.4621",
    "columbia": "10.37/46.225/-123.86",
    "rhine-meuse": "9.39/51.6548/4.1807",
    "ny-harbor": "9.65/40.6253/-74.0208",
}
# Compare the occupied pixels rather than colour changes or basemap tile loads.
# Pick a visible particle near the middle of the water for the trace check.
FRAME = """() => {
    const c = document.querySelector('.fdmr-particle-canvas');
    if (!c?.width || !c.height) return null;
    const rect = c.getBoundingClientRect();
    const pixels = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
    let count = 0, hash = 0, best = Infinity, point;
    for (let i = 3; i < pixels.length; i += 4) {
        if (!pixels[i]) continue;
        count++;
        hash = (hash * 31 + i) | 0;
        const x = ((i >> 2) % c.width) / c.width;
        const y = Math.floor((i >> 2) / c.width) / c.height;
        const distance = (x - 0.5) ** 2 + (y - 0.4) ** 2;
        if (distance < best) {
            point = [rect.left + x * rect.width, rect.top + y * rect.height];
            best = distance;
        }
    }
    return count ? {count, hash, point} : null;
}"""


def serve(route, base: str, result: dict):
    """Keep the test build local even if a file is missing from dist."""
    request = route.request
    path = unquote(urlsplit(request.url).path)
    prefix = urlsplit(base).path
    if not request.url.startswith(base) or request.method not in {"GET", "HEAD"}:
        return route.abort()
    name = path.removeprefix(prefix)
    if name.startswith(("data/", "basemap/")):
        return route.continue_()
    file = (DIST / (name or "index.html")).resolve()
    if not file.is_relative_to(DIST) or not file.is_file():
        return route.fulfill(status=404, body="Missing local viewer asset")
    if file.suffix == ".wasm":
        result["local_wasm"] = True
    return route.fulfill(path=file)


def exercise(page, region: str, base: str, result: dict, screenshot: Path):
    page.route("**/*", lambda route: serve(route, base, result))
    page.on("pageerror", lambda exc: result["errors"].append(str(exc)))
    page.on("response", lambda res: result["errors"].append(f"{res.status} {res.url}") if res.status >= 400 else None)
    url = f"{base}?region={region}"
    if region in VIEWS:
        url += "#view=" + VIEWS[region]
    page.goto(url, wait_until="domcontentloaded")
    play = page.locator(".playbtn")
    play.wait_for(timeout=60_000)
    page.locator('select:has(option[value="speed"])').select_option("speed")
    if play.get_attribute("aria-pressed") == "true":
        play.click()
    # A river-only frame can arrive while the network is still loading.
    # Wait for the trace control to be usable before sampling any points.
    trace = page.get_by_role("button", name=WORDS["back_trace"], exact=True)
    trace.click(trial=True, timeout=60_000)
    # At the fixed desktop viewport even the sparsest of the nine views
    # fills over 2,000 pixels. Reject transient river-only thumbnails.
    ready = "() => {const f = (" + FRAME + ")(); return f && f.count >= 1000 ? f : null}"
    before = page.wait_for_function(ready, polling=300).json_value()
    clock = page.get_by_role("slider", name=WORDS["time_slider"])
    start = int(clock.input_value())
    play.click()
    page.wait_for_function(
        """t => Number(document.querySelector('input[type="range"]').value) !== t""", arg=start,
    )
    changed = "old => {const f = (" + FRAME + ")(); return f && f.count >= 1000 && f.hash !== old ? f : null}"
    after = page.wait_for_function(changed, arg=before["hash"], polling=300).json_value()
    play.click()
    result["clock"] = [start, int(clock.input_value())]
    result["occupied_pixels"] = [before["count"], after["count"]]
    page.screenshot(path=screenshot, quality=85)
    panel = page.locator(".trace")
    trace.click()
    panel.get_by_text(WORDS["cancel"], exact=True).click()
    panel.wait_for(state="hidden")
    result["cancelled"] = True
    if region in {"ny-harbor", "columbia"}:
        trace.click()
        page.mouse.click(*after["point"])
        panel.locator(".lags button, .note").first.wait_for(timeout=90_000)
        if not panel.locator(".lags button").count():
            raise ValueError(panel.locator(".note").inner_text())
        # A partial result offers lag buttons before the final batch arrives.
        panel.get_by_role("status").wait_for(state="hidden", timeout=90_000)
        summary = re.search(r"(\d+) parcels traced back.*?add up to ([\d.]+)%", panel.inner_text())
        if not summary or int(summary[1]) != 4000 or float(summary[2]) != 100:
            raise ValueError("Expected all 4,000 traced parcels to be accounted for")
        result["trace"] = summary[0]
        panel.get_by_role("button", name=WORDS["back_close"], exact=True).click()
        panel.wait_for(state="hidden")
    if not result.get("local_wasm"):
        raise ValueError("The local Wasm module was never loaded")


def main():
    from playwright.sync_api import sync_playwright

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--channel", choices=["chrome", "msedge", "chromium"], default="chromium")
    parser.add_argument("--out", type=Path, required=True, help="directory for per-region JSON and screenshots")
    parser.add_argument("--public-data", action="store_true", help="use tripofisch.com for data and basemap reads")
    regions = sorted(p.parent.name for p in (ROOT / "regions").glob("*/region.toml") if not p.parent.name.startswith("test-"))
    parser.add_argument("--region", choices=regions, action="append", help="repeat to narrow the run")
    args = parser.parse_args()
    if not (DIST / "index.html").is_file():
        parser.error("Build the viewer before running the check")
    args.out.mkdir(parents=True, exist_ok=True)
    failed = False
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=args.channel, headless=True)
        for region in args.region or regions:
            slug = "bay-delta" if region == "sf-bay-delta" else region
            base = f"https://tripofisch.com/sturgeon/{slug}/" if args.public_data else "http://127.0.0.1:8090/"
            result = {"region": region, "channel": args.channel, "errors": []}
            page = browser.new_page(viewport={"width": 1600, "height": 880}, service_workers="block")
            try:
                exercise(page, region, base, result, args.out / f"{region}.jpg")
                body = page.locator("body").inner_text()
                result["warnings"] = [WORDS[k] for k in ("display_water_mismatch", "interface_support_missing")
                                      if WORDS[k] in body]
            except Exception as exc:
                result["errors"].append(str(exc))
            finally:
                page.close()
            failed |= bool(result["errors"])
            (args.out / f"{region}.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
            print(region, result["errors"] or "OK", result.get("warnings", []), flush=True)
        browser.close()
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
