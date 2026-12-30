"""Exercise the real WASM field reader and TypeScript cell selector in offline Chromium."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

from playwright.sync_api import sync_playwright

web = Path(sys.argv[1])
pkg = Path("ui/src/compute/pkg")
origin = "https://sturgeon.invalid/"
helper = subprocess.check_output(["node", "--input-type=module", "-e",
                                  """import {stripTypeScriptTypes} from 'node:module';
import {readFileSync} from 'node:fs';
console.log(stripTypeScriptTypes(readFileSync('ui/src/compute-interface/floodplain.ts','utf8')));"""])
real = Path(sys.argv[2]).read_bytes()
sources = {"app": ("text/html", b"<!doctype html><title>Local floodplain test</title>"),
           "engine.js": ("text/javascript", (pkg / "fdmr_wasm.js").read_bytes()),
           "fdmr_wasm_bg.wasm": ("application/wasm", (pkg / "fdmr_wasm_bg.wasm").read_bytes()),
           "pulse.json": ("application/json", (web / "pulse.json").read_bytes()),
           "pulse.fdf": ("application/octet-stream", (web / "pulse.fdf").read_bytes()),
           "archive.fdf": ("application/octet-stream", real),
           "cells.js": ("text/javascript", helper)}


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
        const mod=await import("./engine.js");
        await mod.default();
        const {groundCells,wetCells}=await import("./cells.js");
        const {g,n,ground,steps,sha256}=await (await fetch("./pulse.json")).json();
        const cells=groundCells(g), expected=new Set(ground);
        if (cells.length!==expected.size || cells.some(c=>!expected.has(c.pool))) throw Error('index');
        const pulse=new Uint8Array(await (await fetch("./pulse.fdf")).arrayBuffer());
        const archive=new Uint8Array(await (await fetch("./archive.fdf")).arrayBuffer());
        function select(bytes,t,test=false){
            const ne=new mod.NetworkEngine([0],[1],[100],n,[],g.length,[],[],t,47,5.);
            ne.load_nodes(bytes);
            const vol=ne.pool_field("volume");
            const field=test?ne.pool_field("ec"):undefined;
            const {wetGround,groundValue}=wetCells(cells,vol,g.length,"salinity",field);
            if (test && wetGround.some((p,j)=>groundValue[j]!==n+p)) throw Error("wrong value");
            ne.free();
            return {supported:vol.length, wet:[...wetGround]};
        }
        const results=[];
        for (const [step,target] of Object.entries(steps)){
            const {wet,supported}=select(pulse,Number(step)*300,true);
            const miss=target.filter(p=>!wet.includes(p)).length;
            const extra=wet.filter(p=>!target.includes(p)).length;
            results.push({step:Number(step),supported,wet:wet.length,expected:target.length,miss,extra});
        }
        const archived=select(archive,1795132800);
        const absent=select(pulse,1e10);
        return {results,geometry_sha256:sha256,conditional:cells.length,permanent:g.length-cells.length,
                archived:archived.wet.length,archived_support:archived.supported,
                held_past_coverage:absent.wet.length,unsupported_fields:absent.supported};
    }""")
    metrics["chromium"] = browser.version
    metrics["archive_sha256"] = hashlib.sha256(real).hexdigest()
    browser.close()
    print(json.dumps(metrics, indent=2))
    assert all(r["miss"] == 0 and r["extra"] == 0 and r["supported"] == 3109 for r in metrics["results"])
    assert metrics["archived"] == metrics["held_past_coverage"] == metrics["unsupported_fields"] == 0
    assert metrics["archived_support"] == 3109
    Path(__file__).with_name("browser.json").write_text(json.dumps(metrics, indent=2)+"\n")
