"""Publish a reviewed static notebook without deploying research model code.

On the runner: use the full guarded runner/update.sh (the app role is disabled).
On the web edge: python deploy_notebook.py edge --manifest-sha256 HASH --source-commit SHA
For an existing route: add --content-only to preserve website/config edits.
The edge copies or hardlink-reuses the exact committed notebook from the verified viewer build.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import urllib.request
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from require_main import verify_notebook

MAX_MANIFEST_BYTES = 32 * 1024 * 1024
# Match the notebook builder's per-evidence-item limit. Pages and other assets
# share this bound; publication must reject oversized bodies before activation.
MAX_ASSET_BYTES = 8_000_000
MIN_FREE_BYTES = 256 * 1024 * 1024
NOTEBOOK_ROOT = Path("/srv/sturgeon-notebook")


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


def validate_manifest_path(name):
    rel = PurePosixPath(name)
    if (not name or rel.is_absolute() or ".." in rel.parts or "\\" in name
            or ":" in name or rel.as_posix() != name):
        raise ValueError("Unsafe manifest path")
    return rel


def verified_reusable_file(base_dir, name, expected_sha):
    """Return (candidate_path, size_bytes) only if regular, non-symlinked, and SHA-256 verified."""
    if base_dir is None or base_dir.is_symlink() or not base_dir.is_dir():
        return None
    rel = validate_manifest_path(name)
    cursor = base_dir
    for part in rel.parts[:-1]:
        cursor = cursor / part
        if cursor.is_symlink() or not cursor.is_dir():
            return None
    candidate = cursor / rel.parts[-1]
    try:
        info = os.lstat(candidate)
    except OSError:
        return None
    if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_ASSET_BYTES:
        return None
    data = candidate.read_bytes()
    if len(data) > MAX_ASSET_BYTES or hashlib.sha256(data).hexdigest() != expected_sha:
        return None
    return candidate, len(data)


def resolve_previous_release(notebook_root, old_link):
    if not old_link:
        return None
    releases_dir = notebook_root / "releases"
    if releases_dir.is_symlink() or not releases_dir.is_dir():
        return None
    candidate = notebook_root / old_link
    if candidate.is_symlink() or not candidate.is_dir():
        return None
    resolved = candidate.resolve()
    if resolved.parent != releases_dir.resolve():
        return None
    return resolved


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


def edge(stamp, expected_manifest, source_commit, content_only=False, notebook_root=None):
    # Copy or hardlink-reuse the already verified artifact to an independent web
    # release. Future model/viewer builds cannot remove the canonical record.
    t0 = time.monotonic()
    base = "http://192.168.5.231:8091/lab-notebook/"
    with urllib.request.urlopen(base + "manifest.json", timeout=30) as response:
        manifest_bytes = read_bounded(response, MAX_MANIFEST_BYTES)
    if hashlib.sha256(manifest_bytes).hexdigest() != expected_manifest:
        raise ValueError("Reviewed manifest does not match the staged viewer artifact")
    provenance = verify_notebook(source_commit, manifest_bytes)
    manifest = json.loads(manifest_bytes)
    for name in manifest["files"]:
        validate_manifest_path(name)

    notebook_root = NOTEBOOK_ROOT if notebook_root is None else Path(notebook_root)
    current = notebook_root / "current"
    if current.exists() and not current.is_symlink():
        raise ValueError("Unexpected canonical notebook current path")
    old_link = os.readlink(current) if current.is_symlink() else None
    prev_release = resolve_previous_release(notebook_root, old_link)

    reusable = {}
    to_fetch = []
    for name, expected_sha in manifest["files"].items():
        hit = verified_reusable_file(prev_release, name, expected_sha)
        if hit is not None:
            reusable[name] = hit
        else:
            to_fetch.append((name, expected_sha))

    usage_probe = notebook_root if notebook_root.exists() else notebook_root.parent
    free_before = shutil.disk_usage(usage_probe).free
    if free_before < len(manifest_bytes) + MIN_FREE_BYTES:
        raise ValueError("Insufficient edge disk space before notebook staging")

    release = notebook_root / "releases" / stamp
    release.mkdir(parents=True)
    reused_files = 0
    reused_bytes = 0
    copied_files = 0
    copied_bytes = 0
    try:
        release_resolved = release.resolve()
        for name, (src_path, nbytes) in reusable.items():
            path = (release / name).resolve()
            if not path.is_relative_to(release_resolved):
                raise ValueError("Unsafe manifest path")
            path.parent.mkdir(parents=True, exist_ok=True)
            try:
                os.link(src_path, path)
                reused_files += 1
                reused_bytes += nbytes
            except OSError:
                to_fetch.append((name, manifest["files"][name]))

        for name, expected_sha in to_fetch:
            path = (release / name).resolve()
            if not path.is_relative_to(release_resolved):
                raise ValueError("Unsafe manifest path")
            with urllib.request.urlopen(base + quote(name), timeout=30) as response:
                data = read_bounded(response, MAX_ASSET_BYTES)
            if hashlib.sha256(data).hexdigest() != expected_sha:
                raise ValueError("Independent web copy hash mismatch")
            if shutil.disk_usage(release).free < len(data) + len(manifest_bytes) + MIN_FREE_BYTES:
                raise ValueError("Insufficient edge disk space for notebook release")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            path.chmod(0o644)
            copied_files += 1
            copied_bytes += len(data)

        if shutil.disk_usage(release).free < len(manifest_bytes) + MIN_FREE_BYTES:
            raise ValueError("Insufficient edge disk space for notebook manifest")
        manifest_path = release / "manifest.json"
        manifest_path.write_bytes(manifest_bytes)
        manifest_path.chmod(0o644)
        copied_bytes += len(manifest_bytes)
        if not (release / "index.html").is_file():
            raise ValueError("Missing notebook index")
        for directory in [notebook_root, notebook_root / "releases", release,
                          *(p for p in release.rglob("*") if p.is_dir())]:
            directory.chmod(0o755)
    except BaseException:
        shutil.rmtree(release, ignore_errors=True)
        raise

    storage = {
        "reused_files": reused_files,
        "reused_bytes": reused_bytes,
        "copied_files": copied_files,
        "copied_bytes": copied_bytes,
        "free_bytes_before": free_before,
        "free_bytes_after": shutil.disk_usage(notebook_root).free,
        "elapsed_seconds": round(time.monotonic() - t0, 3),
    }
    config = Path("/etc/caddy/Caddyfile")
    if content_only:
        if config.read_text().count(ROUTE) != 1:
            shutil.rmtree(release, ignore_errors=True)
            raise ValueError("Content-only publication requires the existing canonical route")
        if old_link is None or os.readlink(current) != old_link:
            shutil.rmtree(release, ignore_errors=True)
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
                   "storage": storage, "main_verification": provenance}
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
               "manifest_sha256": expected_manifest, "storage": storage,
               "main_verification": provenance}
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
