"""Offline Chromium transfer test with archived pool geometry and a receiving worker fixture."""

import asyncio
import hashlib
import itertools
import json
import os
import struct
import sys
import time
from pathlib import Path
from urllib.parse import urlparse

from playwright.async_api import async_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RECEIPTS = json.loads(
    (HERE.with_name("shoreline_pool_replay_20261230") / "receipt.json").read_bytes()
)
PINNED = json.loads(
    (HERE.with_name("water_support_20261230") / "inputs.json").read_bytes()
)
MANIFEST = json.loads((ROOT / "ui/src/ui/bankManifest.json").read_bytes())
SITE, ARCHIVE, OUTPUT = map(Path, sys.argv[1:4])
ORIGIN = "https://sturgeon.test"
WORKER = """
import init, { PoolBanks } from '/proof.js';
const ready = init({module_or_path: '/proof.wasm'});
self.onmessage = async ({ data: m }) => {
  if (m.type === 'open') {
    self.postMessage({type:'ready',start:0,end:86400,now:3600,timezone:'UTC',length:20000,
      certainty:[1,1],step:86400,lines:[],networks:[m.reach],meshes:[],depthLayers:[],
      views:false,library:null,banksTyped:false});
  } else if (m.type === 'pool-banks') {
    await ready;
    const banks = new PoolBanks(m.segments);
    banks.free();
    const bytes = new Uint8Array(m.segments.buffer,m.segments.byteOffset,m.segments.byteLength);
    const hash = await crypto.subtle.digest('SHA-256',bytes);
    const hex = Array.from(new Uint8Array(hash),x=>x.toString(16).padStart(2,'0')).join('');
    await fetch('/proof',{method:'POST',body:JSON.stringify({wasm:true,reaches:m.reaches,sha256:hex,edges:bytes.length/32})});
  }
};
"""


def original_mask_digest(source, changed=False):
    raw = json.loads(source.read_bytes())
    w, s, e, n = raw["coverage_bbox"]
    if changed:
        w -= 0.00001
    data = hashlib.sha256(
        struct.pack("<16d", w, s, w, n, w, n, e, n, e, n, e, s, e, s, w, s)
    )
    for f in raw["geojson"]["features"]:
        g = f["geometry"]
        for poly in [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]:
            for ring in poly:
                for a, b in itertools.pairwise(ring):
                    if a != b:
                        data.update(struct.pack("<4d", *a, *b))
    return data.hexdigest()


async def exercise(browser, name, kind):
    slug = "bay-delta" if name == "sf-bay-delta" else name
    reach = "delta" if name == "sf-bay-delta" else "tidal"
    geometry = ARCHIVE / name / (reach + ".json")
    assert (
        hashlib.sha256(geometry.read_bytes()).hexdigest()
        == PINNED[name]["geometry"][reach]
    )
    source = ROOT / "regions" / name / "display_water.json"
    base = "/sturgeon/" if kind == "generic" else f"/sturgeon/{slug}/"
    index = {
        "version": "ours",
        "reaches": [
            {
                "id": reach,
                "kind": "1d-tidal-network",
                "flow_source": "our Saint-Venant solver",
            }
        ],
        "display_water": "display_water.json",
    }
    ctx = await browser.new_context(
        service_workers="block", viewport={"width": 1120, "height": 720}
    )
    page = await ctx.new_page()
    proof = asyncio.get_running_loop().create_future()
    requests = []
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)[:250]))

    async def serve(route):
        url = urlparse(route.request.url)
        path = url.path
        if url.hostname != "sturgeon.test":
            return await route.abort()
        if path == "/proof.js":
            return await route.fulfill(
                path=ROOT / "ui/src/compute/pkg/fdmr_wasm.js",
                content_type="text/javascript",
            )
        if path == "/proof.wasm":
            (wasm,) = (SITE / "assets").glob("fdmr_wasm_bg-*.wasm")
            return await route.fulfill(path=wasm, content_type="application/wasm")
        if path == "/proof":
            if not proof.done():
                proof.set_result(json.loads(route.request.post_data))
            return await route.fulfill(body="ok")
        if not path.startswith(base):
            return await route.fulfill(status=404)
        asset = path[len(base) :]
        if not asset:
            entry = (
                SITE / "index.html"
                if kind == "generic"
                else SITE / "regional" / slug / "index.html"
            )
            return await route.fulfill(path=entry)
        if asset.endswith("/index.json"):
            return await route.fulfill(json=index)
        if asset.endswith("/geometry/" + reach + ".json"):
            return await route.fulfill(path=geometry)
        if asset.endswith("/display_water.json"):
            if kind == "changed":
                obj = json.loads(source.read_bytes())
                obj["coverage_bbox"][0] -= 0.00001
                return await route.fulfill(json=obj)
            return await route.fulfill(path=source)
        if asset.startswith("assets/worker-") and asset.endswith(".js"):
            return await route.fulfill(content_type="text/javascript", body=WORKER)
        if asset.startswith("assets/") and asset.endswith(".json"):
            requests.append(asset)
            if kind == "missing":
                return await route.fulfill(status=404)
            if kind == "corrupt":
                return await route.fulfill(content_type="application/json", body="{")
            if kind == "stale":
                return await route.fulfill(json={"source": "older", "target": "older"})
            if kind == "slow":
                # No reply until the page has fallen back and closed.
                return
        item = (SITE / asset).resolve()
        if item.is_relative_to(SITE) and item.is_file():
            return await route.fulfill(path=item)
        return await route.fulfill(status=404)

    await ctx.route("**/*", serve)
    try:
        url = ORIGIN + base + (("?region=" + name) if kind == "generic" else "")
        start = time.monotonic()
        await page.goto(url, wait_until="domcontentloaded", timeout=25000)
        try:
            result = await asyncio.wait_for(proof, timeout=30)
        except TimeoutError:
            print(
                "Missing worker receipt",
                name,
                kind,
                requests,
                errors,
                (await page.locator("body").inner_text())[:380],
                flush=True,
            )
            raise
        elapsed = time.monotonic() - start
        assert not errors, errors
        assert result["reaches"] == [reach]
        assert len(requests) == int(name in MANIFEST and kind != "changed"), requests
        if requests:
            assert requests[0].startswith("assets/" + name + "-")
        expected = RECEIPTS[name][
            "target"
            if name in MANIFEST and kind in ("regional", "generic")
            else "source"
        ]
        if kind == "changed":
            assert original_mask_digest(source) == expected
            assert result["sha256"] == original_mask_digest(source, True)
        else:
            assert result["sha256"] == expected, (name, result, expected)
        print(name, kind, result["edges"], len(requests), round(elapsed, 2), flush=True)
        return {
            "map": name,
            "case": kind,
            "asset_requests": len(requests),
            "worker": result,
        }
    finally:
        await ctx.close()


async def run():
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(
            headless=True,
            executable_path=os.environ["CHROME_BIN"],
            args=[
                "--disable-background-networking",
                "--disable-sync",
                "--disable-extensions",
                "--disable-component-update",
                "--disable-default-apps",
                "--disable-quic",
                "--enable-unsafe-swiftshader",
                "--use-angle=swiftshader",
                "--no-proxy-server",
                "--host-resolver-rules=MAP * ~NOTFOUND",
            ],
        )
        try:
            results = []
            bay = "sf-bay-delta"
            tests = (
                [(bay, "regional")]
                + [(n, "regional") for n in RECEIPTS if n != bay]
                + [
                    (bay, k)
                    for k in (
                        "generic",
                        "missing",
                        "corrupt",
                        "stale",
                        "changed",
                        "slow",
                    )
                ]
            )
            for n, k in tests:
                results.append(await exercise(browser, n, k))
            OUTPUT.write_text(
                json.dumps({"chromium": browser.version, "tests": results}, indent=2)
                + "\n"
            )
        finally:
            await browser.close()


asyncio.run(run())
