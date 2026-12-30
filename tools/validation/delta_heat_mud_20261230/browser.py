"""Check the decoded water layer at particle positions in an offline Chromium worker engine.

Build the normal ui/src/compute/pkg first. The only URLs are intercepted fixtures.
"""
import json
import os
from pathlib import Path
import sys

from playwright.sync_api import sync_playwright

web = Path(sys.argv[1]) / "web"
pkg = Path("ui/src/compute/pkg")
origin = "https://sturgeon.invalid/"
sources = {"app": ("text/html", b"<!doctype html><title>Local field check</title>"),
           "engine.js": ("text/javascript", (pkg / "fdmr_wasm.js").read_bytes()),
           "fdmr_wasm_bg.wasm": ("application/wasm", (pkg / "fdmr_wasm_bg.wasm").read_bytes()),
           "fixture.json": ("application/json", (web / "fixture.json").read_bytes())}
for file in web.glob("*.fdf"):
    sources[file.name] = "application/octet-stream", file.read_bytes()


def local(route):
    entry = sources.get(route.request.url.removeprefix(origin))
    if not entry:
        return route.abort()
    route.fulfill(content_type=entry[0], body=entry[1])


with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True, executable_path=os.environ["SHELL_BIN"],
                                 args=["--disable-background-networking", "--host-resolver-rules=MAP * ~NOTFOUND"])
    page = browser.new_page(service_workers="block")
    page.route("**/*", local)
    page.goto(origin + "app")
    metrics = page.evaluate("""async () => {
        const mod = await import("./engine.js");
        await mod.default();
        const {layout: l, targets, t} = await (await fetch("./fixture.json")).json();
        const d = new Date(1000*t).toISOString().slice(0,10);
        const n = new mod.NetworkEngine(l.up, l.down, l.length, l.nodes, l.sea, l.pools,
                                        l.link_pool, l.link_node, t, 47, 5.);
        const bytes = async k => new Uint8Array(await (await fetch("./"+d+k+".fdf")).arrayBuffer());
        n.load_channels(await bytes(""));
        n.load_nodes(await bytes(".nodes"));
        n.load_links(await bytes(".links"));
        n.load_quality(await bytes(".quality"));
        // Controlled weighting only to exercise both particle types, not a map-area estimate.
        n.set_pool_areas(Array.from({length:l.pools}, (_,i) => i<10 ? 1e7 : 0));
        n.seed_flow_particles(12000);
        const names = ["temperature","ssc"];
        const f = n.frame(names, false);
        const e = f.particle_element, v = f.values, max = [0,0];
        const wet = new Set(e);
        let pools=0;
        for(let i=0; i<e.length; i++) {
            if(e[i]>=l.up.length) pools++;
            names.forEach((k,j) => {
                const error = Math.abs(v[i*2+j]-targets[k][e[i]]);
                if(!Number.isFinite(error)) throw Error("missing field "+k+" "+e[i]);
                max[j] = Math.max(max[j],error);
            });
        }
        return {n:e.length, pools, elements:wet.size, max_error_degC:max[0], max_error_mg_L:max[1], time:t};
    }""")
    metrics["chromium"] = browser.version
    print(json.dumps(metrics, indent=2))
    assert 0 < metrics["pools"] < metrics["n"]
    assert metrics["max_error_degC"] < .01 and metrics["max_error_mg_L"] < .01
    browser.close()
