"""Exercise the shipped browser worker and WebAssembly against both staged versions.

Requires the built viewer .zip, Chromium, Playwright and the original issued
cycle. The page and every request from its worker are fulfilled in memory.
No live site, stations, analytics, map or other network requests are needed.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
from zipfile import ZipFile

from playwright.sync_api import sync_playwright

from fdmr_runner.native import stage


def exercise(browser, root, worker, bundle):
    context = browser.new_context(service_workers="block")
    failures, events = [], []
    page = context.new_page()
    page.on("pageerror", lambda exc: failures.append(str(exc)))
    page.on("console", lambda m: events.append(m.text[:220]) if m.type in ("error", "warning") else None)

    def route(request):
        url = urlsplit(request.request.url)
        path = Path(url.path.lstrip("/"))
        if url.netloc != "localhost" or ".." in path.parts:
            failures.append("blocked foreign request")
            return request.abort()
        if not path.parts:
            return request.fulfill(content_type="text/html", body="<title>Sturgeon field check</title>")
        if path.parts[0] == "cycle":
            p = root.joinpath(*path.parts[1:])
            if p.is_file() and root.resolve() in p.resolve().parents:
                return request.fulfill(path=p)
        elif path.suffix in (".wasm", ".js"):
            name = "dist/assets/" + path.name
            if name in bundle.namelist():
                return request.fulfill(body=bundle.read(name), content_type=(
                    "application/wasm" if name.endswith(".wasm") else "application/javascript"))
        failures.append("missing local resource " + str(path))
        return request.fulfill(status=404, body="")

    context.route("**/*", route)
    try:
        page.goto("http://localhost/")
        page.evaluate("""worker => {
          const w = window.engine = new Worker(worker, {type: "module"});
          window.state = {messages: 0, ready: false, complete: false, error: null};
          w.onerror = e => state.error = e.message || 'worker error';
          w.onmessage = ({data:r}) => {
            state.messages++;
            if (r.type === 'error') state.error = r.message;
            if (r.type === 'ready') {
              state.ready = true;
              state.expected = [r.lines.length, r.networks.length, r.meshes.length];
            }
            if (r.type === 'frame') {
              state.loaded = [r.lines, r.networks, r.meshes].map(a => Object.keys(a).length);
              state.complete = state.ready && state.expected.join() === state.loaded.join();
              if (state.complete && !state.seek) {
                state.seek = true;
                w.postMessage({type:'seek', t: r.t + 3600, seq: 42});
              }
              if (r.seq === 42) state.stepped = true;
            }
          };
          w.postMessage({type: "open", cycle:"http://localhost/cycle", reach:"river", particles:100, seq: 1});
        }""", "/assets/" + Path(worker).name)
        page.wait_for_function("state.error || (state.complete && state.stepped)", timeout=75000)
        state = page.evaluate("state")
        if failures or state["error"] or state["loaded"] != [14, 2, 2]:
            raise ValueError((failures[:8], state, events[:5]))
        return state["loaded"]
    except Exception:
        print(page.evaluate("window.state"), failures[:8], events[:6])
        raise
    finally:
        context.close()


def run(source, viewer, executable):
    with TemporaryDirectory(dir=source.resolve().parent) as tmp, ZipFile(viewer) as bundle:
        root = Path(tmp) / "native"
        stage(source, root, link_unchanged=True)
        files = json.loads(bundle.read("build.json"))["files"]
        worker, = [n for n in files if n.startswith("dist/assets/worker-") and n.endswith(".js")]
        wasm, = [n for n in files if n.startswith("dist/assets/") and n.endswith(".wasm")]
        for name in (worker, wasm):
            if sha256(bundle.read(name)).hexdigest() != files[name]:
                raise ValueError("archive integrity mismatch")
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=executable, headless=True)
            for rel in (".", "versions/ours"):
                print(rel, exercise(browser, root / rel, worker, bundle), flush=True)
            browser.close()
        print("Verified worker and WebAssembly", files[worker], files[wasm])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("viewer", type=Path)
    p.add_argument("--chromium")
    args = p.parse_args()
    run(args.source, args.viewer, args.chromium)
