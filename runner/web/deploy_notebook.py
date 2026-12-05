"""Publish a reviewed static notebook without deploying research model code.

On the runner: use the full guarded runner/update.sh (the app role is disabled).
On the web edge: python deploy_notebook.py edge --manifest-sha256 HASH --source-commit SHA
For an existing route: add --content-only to preserve website/config edits.
The edge copies the exact committed notebook from the verified viewer build.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tempfile
import urllib.request
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from require_main import verify_notebook

MAX_MANIFEST_BYTES = 16_000_000
# Match the notebook builder's per-evidence-item limit. Pages and other assets
# share this bound; publication must reject oversized bodies before activation.
MAX_ASSET_BYTES = 8_000_000


def read_bounded(response, limit):
    data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError(f"Notebook response exceeds {limit} bytes")
    return data


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def atomic(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        stream.write(data)
    temporary.chmod(path.stat().st_mode & 0o777 if path.exists() else 0o644)
    temporary.replace(path)


def app(archive, expected, stamp, source_commit):
    # Cloning an existing viewer could republish unproven code or invalidate its
    # build manifest. A full guarded build establishes one committed artifact.
    raise ValueError("Notebook-only app publication is disabled; use runner/update.sh "
                     "from a commit on main, then the verified edge role")


LEGACY_ROUTE = '''    # Sturgeon lab notebook: static pages shipped with the viewer.
    redir /sturgeon/lab-notebook /sturgeon/lab-notebook/ 308
    handle /sturgeon/lab-notebook/* {
        uri strip_prefix /sturgeon
        reverse_proxy 192.168.5.231:8091
    }
'''
ROUTE = '''    # Sturgeon lab notebook: independently retained static science record.
    redir /sturgeon/lab-notebook /sturgeon/lab-notebook/ 308
    handle_path /sturgeon/lab-notebook/* {
        root * /srv/sturgeon-notebook/current
        header Cache-Control "no-cache"
        file_server
    }
'''
LINK = '<a class="curiosity" data-sturgeon-notebook="1" href="/sturgeon/lab-notebook/">Lab notebook <span aria-hidden="true">→</span></a>'


def edge(stamp, expected_manifest, source_commit, content_only=False):
    # Copy the already verified artifact to an independent web release. Future
    # model/viewer builds cannot remove the canonical scientific record.
    base = "http://192.168.5.231:8091/lab-notebook/"
    with urllib.request.urlopen(base + "manifest.json", timeout=30) as response:
        manifest_bytes = read_bounded(response, MAX_MANIFEST_BYTES)
    if hashlib.sha256(manifest_bytes).hexdigest() != expected_manifest:
        raise ValueError("Reviewed manifest does not match the staged viewer artifact")
    provenance = verify_notebook(source_commit, manifest_bytes)
    manifest = json.loads(manifest_bytes)
    notebook_root = Path("/srv/sturgeon-notebook")
    release = notebook_root / "releases" / stamp
    release.mkdir(parents=True)
    for name, expected_sha in manifest["files"].items():
        path = (release / name).resolve()
        if not path.is_relative_to(release) or ".." in PurePosixPath(name).parts:
            raise ValueError("Unsafe manifest path")
        with urllib.request.urlopen(base + quote(name), timeout=30) as response:
            data = read_bounded(response, MAX_ASSET_BYTES)
        if hashlib.sha256(data).hexdigest() != expected_sha:
            raise ValueError("Independent web copy hash mismatch")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    (release / "manifest.json").write_bytes(manifest_bytes)
    if not (release / "index.html").is_file():
        raise ValueError("Missing notebook index")
    for path in [notebook_root, notebook_root / "releases", release, *release.rglob("*")]:
        path.chmod(0o755 if path.is_dir() else 0o644)
    current = notebook_root / "current"
    old_link = os.readlink(current) if current.is_symlink() else None
    if current.exists() and not current.is_symlink():
        raise ValueError("Unexpected canonical notebook current path")
    config = Path("/etc/caddy/Caddyfile")
    if content_only:
        if config.read_text().count(ROUTE) != 1:
            raise ValueError("Content-only publication requires the existing canonical route")
        if old_link is None or os.readlink(current) != old_link:
            raise ValueError("Canonical notebook release changed during preparation")
        pending = notebook_root / (".current-" + stamp)
        pending.symlink_to(release.relative_to(notebook_root))
        pending.replace(current)
        try:
            request = urllib.request.Request("http://127.0.0.1/sturgeon/lab-notebook/manifest.json", headers={"Host": "tripofisch.com"})
            with urllib.request.urlopen(request, timeout=30) as response:
                if response.status != 200 or hashlib.sha256(read_bounded(response, MAX_MANIFEST_BYTES)).hexdigest() != expected_manifest:
                    raise ValueError("Canonical notebook content smoke check failed")
        except Exception:
            pending.symlink_to(old_link)
            pending.replace(current)
            raise
        receipt = {"url": "https://tripofisch.com/sturgeon/lab-notebook/", "release": str(release),
                   "previous_release": old_link, "manifest_sha256": expected_manifest,
                   "content_only": True, "website_and_config_edited": False,
                   "main_verification": provenance}
        (notebook_root / (stamp + ".receipt.json")).write_text(json.dumps(receipt, indent=2) + "\n")
        print(json.dumps(receipt))
        return
    landing = Path("/srv/tripofisch/current/sturgeon/index.html")
    before_config, before_page = config.read_bytes(), landing.read_bytes()
    text = before_config.decode()
    if LEGACY_ROUTE in text:
        text = text.replace(LEGACY_ROUTE, ROUTE)
    anchor = "    redir /sturgeon/bay-delta /sturgeon/bay-delta/ 308"
    if "/sturgeon/lab-notebook/*" not in text:
        if text.count(anchor) != 1:
            raise ValueError("Cannot identify the Sturgeon route uniquely")
        text = text.replace(anchor, ROUTE + anchor)
    if text.count(ROUTE) != 1:
        raise ValueError("Unrecognized or duplicate notebook route; inspect before editing")
    page = before_page.decode()
    anchor = '<div class="page-meta-links">'
    if 'data-sturgeon-notebook="1"' not in page:
        if page.count(anchor) != 1:
            raise ValueError("Cannot identify the Sturgeon navigation uniquely")
        page = page.replace(anchor, anchor + LINK)
    backup = Path("/srv/sturgeon-notebook-deployments") / stamp
    backup.mkdir(parents=True)
    (backup / "Caddyfile.before").write_bytes(before_config)
    (backup / "index.before.html").write_bytes(before_page)
    candidate = backup / "Caddyfile"
    candidate.write_text(text)
    subprocess.run(["caddy", "validate", "--config", str(candidate), "--adapter", "caddyfile"], check=True)
    try:
        pending = notebook_root / (".current-" + stamp)
        pending.symlink_to(release.relative_to(notebook_root))
        pending.replace(current)
        atomic(config, text.encode())
        atomic(landing, page.encode())
        subprocess.run(["systemctl", "reload", "caddy"], check=True)
        for url, expected in [("/sturgeon/", b"data-sturgeon-notebook"),
                              ("/sturgeon/lab-notebook/", b"Lab notebook"),
                              ("/sturgeon/lab-notebook/manifest.json", b"record_sha256")]:
            request = urllib.request.Request("http://127.0.0.1" + url, headers={"Host": "tripofisch.com"})
            with urllib.request.urlopen(request, timeout=30) as response:
                data = read_bounded(response, MAX_MANIFEST_BYTES if url.endswith("manifest.json") else MAX_ASSET_BYTES)
                if response.status != 200 or expected not in data:
                    raise ValueError("Published route verification failed")
                if url.endswith("manifest.json") and hashlib.sha256(data).hexdigest() != expected_manifest:
                    raise ValueError("Published canonical notebook is stale or shadowed")
    except Exception:
        if old_link is None:
            current.unlink(missing_ok=True)
        else:
            pending = notebook_root / (".rollback-" + stamp)
            pending.symlink_to(old_link)
            pending.replace(current)
        atomic(config, before_config)
        atomic(landing, before_page)
        subprocess.run(["systemctl", "reload", "caddy"], check=True)
        raise
    receipt = {"backup": str(backup), "config_sha256": sha(config), "landing_sha256": sha(landing),
               "url": "https://tripofisch.com/sturgeon/lab-notebook/",
               "release": str(release), "previous_release": old_link,
               "manifest_sha256": expected_manifest, "main_verification": provenance}
    (backup / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role", choices=["app", "edge"])
    parser.add_argument("archive", nargs="?")
    parser.add_argument("--sha256")
    parser.add_argument("--manifest-sha256")
    parser.add_argument("--source-commit", required=True,
                        help="full commit already in main containing the exact generated notebook")
    parser.add_argument("--content-only", action="store_true")
    args = parser.parse_args()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    if args.role == "app":
        if not args.archive or not args.sha256:
            parser.error("app requires an archive and --sha256")
        app(args.archive, args.sha256, stamp, args.source_commit)
    else:
        if os.geteuid() != 0:
            parser.error("edge requires root for Caddy reload")
        if not args.manifest_sha256:
            parser.error("edge requires the reviewed --manifest-sha256")
        edge(stamp, args.manifest_sha256, args.source_commit, args.content_only)


if __name__ == "__main__":
    main()
