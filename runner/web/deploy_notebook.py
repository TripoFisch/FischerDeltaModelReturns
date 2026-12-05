"""Publish a reviewed static notebook without deploying research model code.

On the runner: python deploy_notebook.py app ARCHIVE --sha256 HASH
On the web edge: python deploy_notebook.py edge --manifest-sha256 HASH
For an existing route: add --content-only to preserve website/config edits.
The app archive contains only lab-notebook/. Both steps retain prior versions.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import tarfile
import tempfile
import urllib.request
from urllib.parse import quote


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def atomic(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        stream.write(data)
    temporary.chmod(path.stat().st_mode & 0o777 if path.exists() else 0o644)
    temporary.replace(path)


def app(archive, expected, stamp):
    if sha(archive) != expected:
        raise ValueError("Artifact SHA-256 mismatch")
    root = Path("/srv/fdmr-data/app")
    old = (root / "current").resolve(strict=True)
    if old.parent != root or not (old / "index.html").is_file():
        raise ValueError("Unexpected live app path")
    stage = root / f"{stamp}-notebook"
    # The previous release preserves the previous notebook. Do not overlay old
    # pages which no longer belong to the reviewed artifact.
    shutil.copytree(old, stage, ignore=lambda directory, names: {"lab-notebook"} if Path(directory) == old else set())
    notebook = stage / "lab-notebook"
    with tarfile.open(archive) as bundle:
        for member in bundle.getmembers():
            if not (member.isfile() or member.isdir()) or not member.name.startswith("lab-notebook/"):
                raise ValueError("Artifact must contain only regular notebook files")
            parts = PurePosixPath(member.name).parts
            if ".." in parts or "\\" in member.name or not (stage / member.name).resolve().is_relative_to(notebook):
                raise ValueError("Unsafe artifact path")
        # Supported on the runner's Python; explicitly rejects links/traversal.
        bundle.extractall(stage, filter="data")
    manifest = json.loads((notebook / "manifest.json").read_text())
    required = {"index.html", "notebook.css", "palette.css", "coverage.html", "coverage.json"}
    for entry in manifest["entries"]:
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", entry["id"]):
            raise ValueError("Invalid entry ID")
        required.add(entry["id"] + ".html")
    if not required <= manifest["files"].keys():
        raise ValueError("Notebook is missing required pages")
    actual = {p.relative_to(notebook).as_posix() for p in notebook.rglob("*") if p.is_file()}
    if actual != set(manifest["files"]) | {"manifest.json"}:
        raise ValueError("Notebook contains unmanifested or missing files")
    for name, expected_file_sha in manifest["files"].items():
        path = (notebook / name).resolve()
        if not path.is_relative_to(notebook) or sha(path) != expected_file_sha:
            raise ValueError("Published file hash mismatch")
    if sha(notebook / "coverage.json") != manifest["coverage_sha256"]:
        raise ValueError("Coverage hash mismatch")
    for entry in manifest["entries"]:
        if sha(notebook / "records" / (entry["id"] + ".json")) != entry["record_sha256"]:
            raise ValueError("Experiment record hash mismatch")
        for evidence in entry["evidence"]:
            path = (notebook / evidence["url"]).resolve()
            if not path.is_relative_to(notebook) or sha(path) != evidence["sha256"]:
                raise ValueError("Evidence hash mismatch")
    for path in notebook.rglob("*"):
        path.chmod(0o755 if path.is_dir() else 0o644)
    notebook.chmod(0o755)
    if (root / "current").resolve(strict=True) != old:
        raise ValueError("Live viewer changed during preparation; retry from its new release")
    pending = root / f".notebook-{stamp}"
    pending.symlink_to(stage.name)
    pending.replace(root / "current")
    try:
        with urllib.request.urlopen("http://127.0.0.1:8091/lab-notebook/manifest.json", timeout=30) as response:
            if response.status != 200 or hashlib.sha256(response.read()).hexdigest() != sha(notebook / "manifest.json"):
                raise ValueError("Live app notebook smoke check failed")
    except Exception:
        pending.symlink_to(old.name)
        pending.replace(root / "current")
        raise
    receipt = {"previous": str(old), "current": str(stage), "artifact_sha256": expected,
               "manifest_sha256": sha(notebook / "manifest.json"), "entries": len(manifest["entries"])}
    (root / f"notebook-{stamp}.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt))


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


def edge(stamp, expected_manifest, content_only=False):
    # Copy the already verified artifact to an independent web release. Future
    # model/viewer builds cannot remove the canonical scientific record.
    base = "http://192.168.5.231:8091/lab-notebook/"
    with urllib.request.urlopen(base + "manifest.json", timeout=30) as response:
        manifest_bytes = response.read()
    if hashlib.sha256(manifest_bytes).hexdigest() != expected_manifest:
        raise ValueError("Reviewed manifest does not match the staged viewer artifact")
    manifest = json.loads(manifest_bytes)
    notebook_root = Path("/srv/sturgeon-notebook")
    release = notebook_root / "releases" / stamp
    release.mkdir(parents=True)
    for name, expected_sha in manifest["files"].items():
        path = (release / name).resolve()
        if not path.is_relative_to(release) or ".." in PurePosixPath(name).parts:
            raise ValueError("Unsafe manifest path")
        with urllib.request.urlopen(base + quote(name), timeout=30) as response:
            data = response.read()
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
                if response.status != 200 or hashlib.sha256(response.read()).hexdigest() != expected_manifest:
                    raise ValueError("Canonical notebook content smoke check failed")
        except Exception:
            pending.symlink_to(old_link)
            pending.replace(current)
            raise
        receipt = {"url": "https://tripofisch.com/sturgeon/lab-notebook/", "release": str(release),
                   "previous_release": old_link, "manifest_sha256": expected_manifest,
                   "content_only": True, "website_and_config_edited": False}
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
                data = response.read()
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
               "manifest_sha256": expected_manifest}
    (backup / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role", choices=["app", "edge"])
    parser.add_argument("archive", nargs="?")
    parser.add_argument("--sha256")
    parser.add_argument("--manifest-sha256")
    parser.add_argument("--content-only", action="store_true")
    args = parser.parse_args()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    if args.role == "app":
        if not args.archive or not args.sha256:
            parser.error("app requires an archive and --sha256")
        app(args.archive, args.sha256, stamp)
    else:
        if os.geteuid() != 0:
            parser.error("edge requires root for Caddy reload")
        if not args.manifest_sha256:
            parser.error("edge requires the reviewed --manifest-sha256")
        edge(stamp, args.manifest_sha256, args.content_only)


if __name__ == "__main__":
    main()
