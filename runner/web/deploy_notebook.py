"""Publish a reviewed static notebook without deploying research model code.

On the runner: python deploy_notebook.py app ARCHIVE --sha256 HASH
On the web edge: python deploy_notebook.py edge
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


ROUTE = '''    # Sturgeon lab notebook: static pages shipped with the viewer.
    redir /sturgeon/lab-notebook /sturgeon/lab-notebook/ 308
    handle /sturgeon/lab-notebook/* {
        uri strip_prefix /sturgeon
        reverse_proxy 192.168.5.231:8091
    }
'''
LINK = '<a class="curiosity" data-sturgeon-notebook="1" href="/sturgeon/lab-notebook/">Lab notebook <span aria-hidden="true">→</span></a>'


def edge(stamp):
    config = Path("/etc/caddy/Caddyfile")
    landing = Path("/srv/tripofisch/current/sturgeon/index.html")
    before_config, before_page = config.read_bytes(), landing.read_bytes()
    text = before_config.decode()
    anchor = "    redir /sturgeon/bay-delta /sturgeon/bay-delta/ 308"
    if "/sturgeon/lab-notebook/*" not in text:
        if text.count(anchor) != 1:
            raise ValueError("Cannot identify the Sturgeon route uniquely")
        text = text.replace(anchor, ROUTE + anchor)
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
        atomic(config, text.encode())
        atomic(landing, page.encode())
        subprocess.run(["systemctl", "reload", "caddy"], check=True)
        for url, expected in [("/sturgeon/", b"data-sturgeon-notebook"),
                              ("/sturgeon/lab-notebook/", b"Lab notebook"),
                              ("/sturgeon/lab-notebook/manifest.json", b"record_sha256")]:
            request = urllib.request.Request("http://127.0.0.1" + url, headers={"Host": "tripofisch.com"})
            with urllib.request.urlopen(request, timeout=30) as response:
                if response.status != 200 or expected not in response.read():
                    raise ValueError("Published route verification failed")
    except Exception:
        atomic(config, before_config)
        atomic(landing, before_page)
        subprocess.run(["systemctl", "reload", "caddy"], check=True)
        raise
    receipt = {"backup": str(backup), "config_sha256": sha(config), "landing_sha256": sha(landing),
               "url": "https://tripofisch.com/sturgeon/lab-notebook/"}
    (backup / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role", choices=["app", "edge"])
    parser.add_argument("archive", nargs="?")
    parser.add_argument("--sha256")
    args = parser.parse_args()
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    if args.role == "app":
        if not args.archive or not args.sha256:
            parser.error("app requires an archive and --sha256")
        app(args.archive, args.sha256, stamp)
    else:
        if os.geteuid() != 0:
            parser.error("edge requires root for Caddy reload")
        edge(stamp)


if __name__ == "__main__":
    main()
