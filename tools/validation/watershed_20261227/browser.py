"""Offline headless checks. Vite builds a test entry in an isolated temporary folder.
The browser receives only local files. The daily examples are synthetic fixtures.
"""

import argparse
import hashlib
import json
import re
import sqlite3
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import urlparse

from fdmr_runner import tidal_scores as ts
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
REGIONS = REPO / "regions"
SF = "sf-bay-delta"
BUILD = """
import {build} from 'vite';
import {svelte} from '@sveltejs/vite-plugin-svelte';
import {readFileSync} from 'node:fs';
const probe = 'virtual:water-audit';
await build({configFile:false, publicDir:false, logLevel:'error', plugins:[svelte(),
 {name:'probe',resolveId(id){if(id===probe)return id},load(id){
 if(id===probe)return readFileSync(process.argv[1],'utf8')}}],
 build:{target:'es2022',minify:false,outDir:process.argv[2],emptyOutDir:false,
 rollupOptions:{input:probe,output:{entryFileNames:'probe.js',assetFileNames:'[name][extname]'}}}});
"""


def fixture(path):
    """Two target dates with real station configuration and known test readings."""
    db = sqlite3.connect(":memory:")
    db.executescript("""
    CREATE TABLE issues(token, cycle, published, clock, proof, version, predictions);
    CREATE TABLE series(id,site,source,parameter,unit,qualifier);
    CREATE TABLE obs(series_id,t,value);
    CREATE TABLE radar(site,t,value);
    """)
    gauges = ts.gauges_for(path)
    for i, g in enumerate(gauges):
        param, unit = (
            ("discharge", "m3/s") if g.measure == "flow" else ("water_level", "m")
        )
        db.execute(
            "INSERT INTO series VALUES(?,?,?,?,?,?)",
            (i, g.site, g.source, param, unit, g.qualifier),
        )
    for day in [11, 12]:
        t = day * ts.DAY
        fields = {}
        for i, g in enumerate(gauges):
            fields[g.site] = []
            for h in (1, 2, 3, 6, 7):
                target = t + h * ts.HOUR
                fields[g.site].append([target, 9 + h])
                db.execute("INSERT INTO obs VALUES(?,?,?)", (i, target, 9 + 0.5 * h))
                db.execute(
                    "INSERT INTO radar VALUES(?,?,?)", (g.site, target, 9 + 0.5 * h)
                )
        db.execute(
            "INSERT INTO issues VALUES(?,?,?,?,?,?,?)",
            (str(t), "fixture", t, t, "receipt", "{}", json.dumps(fields)),
        )
    result = ts.score(db, db, path.name, 12 * ts.DAY + 4 * ts.HOUR, gauges)
    db.close()
    return result


def respond(route, root, archive, tiles):
    req = route.request
    uri = urlparse(req.url)
    assert uri.hostname == "localhost", req.url
    path = uri.path
    if path == "/":
        css = (
            "<style>"
            + (REPO / "ui/public/palette.css").read_text("utf8")
            + "</style>"
            + "".join(
                f'<link rel="stylesheet" href="/{p.name}">' for p in root.glob("*.css")
            )
        )
        body = f"""<!doctype html><meta charset="utf-8">{css}
        <style>body{{margin:0;font:16px Arial}}#map{{width:1200px;height:640px}}</style>
        <main id="review"></main><div hidden id="map"></div>
        <script type="module" src="/probe.js"></script>"""
        return route.fulfill(body=body, content_type="text/html")
    if path == "/map.pmtiles":
        rg = re.fullmatch(r"bytes=(\d+)-(\d+)", req.headers["range"])
        lo, hi = map(int, rg.groups())
        size = tiles.stat().st_size
        assert 0 <= lo <= hi < size
        with tiles.open("rb") as f:
            f.seek(lo)
            buf = f.read(hi - lo + 1)
        return route.fulfill(
            status=206,
            body=buf,
            headers={
                "Content-Range": f"bytes {lo}-{hi}/{size}",
                "Accept-Ranges": "bytes",
                "Content-Type": "application/octet-stream",
            },
        )
    if path.startswith("/banks/"):
        return route.fulfill(path=REGIONS / path.split("/")[-1] / "display_water.json")
    if path.startswith("/geo/"):
        return route.fulfill(path=archive / path[5:])
    target = root / path.lstrip("/")
    if target.is_file() and target.resolve().is_relative_to(root.resolve()):
        return route.fulfill(
            path=target,
            content_type="text/javascript"
            if target.suffix in (".js", ".mjs")
            else "text/css",
        )
    return route.fulfill(status=404)


def run(browser, root, archive, tiles, figures):
    page = browser.new_page(viewport={"width": 1200, "height": 640})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.route("**/*", lambda route: respond(route, root, archive, tiles))
    page.on(
        "console",
        lambda msg: print(msg.text[:220], flush=True) if msg.type == "error" else None,
    )
    page.goto("http://localhost/")
    assert not errors, errors
    page.wait_for_function("typeof window.audit === 'function'", timeout=6000)
    result = {}
    for folder in sorted(REGIONS.glob("*/display_water.json")):
        region = folder.parent.name
        item = page.evaluate("r=>window.audit(r)", region)
        item["mask_sha256"] = hashlib.sha256(folder.read_bytes()).hexdigest()
        if (folder.parent / "tidal_scores.toml").exists():
            sample = fixture(folder.parent)
            page.evaluate("r=>window.station(r)", sample)
            page.get_by_text("Daily errors by gauge", exact=False).click()
            table = page.get_by_role("table", name="Daily forecast errors")
            n = len(sample["stations"])
            assert table.locator("tbody tr").count() == 2 * n
            assert "partial" in table.inner_text()
            page.get_by_role("button", name="6 to 24 hours").click()
            assert table.locator("tbody tr").count() == n, (
                region,
                page.locator("body").inner_text()[:540],
            )
            item["fixture_gauges"] = n
        result[region] = item
        print(region, sum(r["after"]["dots"] for r in item["results"]), flush=True)
    assert len(result) == 9
    page.evaluate("()=>window.shore('river',[-122.433,40.594],14.75)")
    for value, name in ((False, "before"), (True, "after")):
        page.evaluate("x=>window.paintProbe(x)", value)
        page.evaluate(
            "()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))"
        )
        assert page.evaluate("""()=>{const cs=document.querySelectorAll('canvas');
        const c=cs[cs.length-1];const p=c.getContext('2d').getImageData(0,0,c.width,c.height).data;
        return p.some((v,i)=>i%4===3&&v>0)}""")
        if figures:
            page.screenshot(path=figures / f"redding-{name}.png")
    assert not errors, errors
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument("archive", type=Path)
    p.add_argument("tiles", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--browsers", nargs="+", default=["chrome", "msedge"])
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as temp, sync_playwright() as pw:
        root = Path(temp)
        subprocess.run(
            [
                "node",
                "--input-type=module",
                "-e",
                BUILD,
                str(HERE / "probe.js.txt"),
                str(root),
            ],
            cwd=REPO / "ui",
            check=True,
        )
        results = None
        versions = {}
        for channel in args.browsers:
            browser = pw.chromium.launch(
                channel=channel, headless=True, args=["--enable-unsafe-swiftshader"]
            )
            record = run(
                browser, root, args.archive, args.tiles, None if results else args.out
            )
            versions[channel] = browser.version
            browser.close()
            assert results is None or results == record
            results = record
        (args.out / "browsers.json").write_text(
            json.dumps({"browsers": versions, "regions": results}, indent=2) + "\n",
            encoding="utf8",
            newline="\n",
        )


if __name__ == "__main__":
    main()
