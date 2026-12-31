"""Fail closed unless release source bytes belong to a commit already on main.

Uses public GitHub metadata only: a pinned main ref, one ancestry comparison,
and complete trees. Optional read-only GitHub token raises API rate limits
without altering main-ancestry or blob checks; no per-file requests or bypass switch.
Archive deployments and Git checkouts are checked against the same blob hashes.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import urllib.request

REPOSITORY = "TripoFisch/FischerDeltaModelReturns"
API = "https://api.github.com/repos/" + REPOSITORY
MAX_RESPONSE = 16_000_000
MAX_TREE_RESPONSE = 48 * 1024 * 1024
MAX_TREE_REQUESTS = 48
MAX_TREE_ENTRIES = 300_000
SHA = re.compile(r"[0-9a-f]{40}\Z")


def github_token():
    for var in ("FDMR_GITHUB_TOKEN", "GITHUB_TOKEN"):
        val = os.environ.get(var, "").strip()
        if val:
            return val
    for candidate in (Path.home() / ".config/fdmr/github-token", Path("/etc/fdmr/github-token")):
        try:
            if candidate.is_file():
                val = candidate.read_text(encoding="utf-8").strip()
                if val:
                    return val
        except OSError:
            continue
    return None


def get_json(endpoint):
    # Only the complete file inventory for a pinned commit needs the larger bound.
    limit = MAX_TREE_RESPONSE if re.fullmatch(r"/git/trees/[0-9a-f]{40}\?recursive=1", endpoint) else MAX_RESPONSE
    headers = {
        "User-Agent": "fdmr-main-deployment-guard",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = github_token()
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(API + endpoint, headers=headers)
    with urllib.request.urlopen(request, timeout=20) as response:
        data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError("GitHub release metadata exceeds the bounded response size")
    return json.loads(data)


def complete_tree(commit, fetch):
    """Discard partial listings. Split only a pinned tree that GitHub truncated."""
    pending = [("", commit)]
    requests = entries = 0
    while pending:
        prefix, sha = pending.pop()
        for recursive in (True, False):
            requests += 1
            if requests > MAX_TREE_REQUESTS:
                raise ValueError("Source tree exceeds request budget")
            endpoint = f"/git/trees/{sha}" + ("?recursive=1" if recursive else "")
            page = fetch(endpoint)
            # GitHub echoes the exact commit or tree requested in the URL.
            if page.get("sha") != sha:
                raise ValueError("Cannot establish complete source tree identity")
            if page.get("truncated") is False:
                break
            if page.get("truncated") is not True or not recursive:
                raise ValueError("A complete source tree is required")
        items = page.get("tree")
        if not isinstance(items, list) or not items:
            raise ValueError("A complete, nonempty source tree is required")
        entries += len(items)
        if entries > MAX_TREE_ENTRIES:
            raise ValueError("Source tree exceeds entry budget")
        children = set()
        for item in items:
            name = item["path"]
            if not recursive and "/" in name:
                raise ValueError("Unexpected nested path in direct source tree")
            if name in children or not name or name in (".", "..") or name.startswith("/"):
                raise ValueError("Unsafe path or duplicate in source tree")
            children.add(name)
            if item["type"] == "tree":
                if item.get("mode") != "040000" or not SHA.fullmatch(item.get("sha", "")):
                    raise ValueError("Invalid source subtree")
                if not recursive:
                    pending.append((prefix + name + "/", item["sha"]))
            yield {**item, "path": prefix + name}


def release_tree(commit, fetch=None):
    """Pin remote main, establish exact ancestry, and return the complete tree."""
    if not isinstance(commit, str) or not SHA.fullmatch(commit):
        raise ValueError("An explicit full lowercase source commit SHA is required")
    fetch = get_json if fetch is None else fetch
    ref = fetch("/git/ref/heads/main")
    main = ref["object"]["sha"]
    if ref.get("ref") != "refs/heads/main" or ref["object"].get("type") != "commit" or not SHA.fullmatch(main):
        raise ValueError("Cannot establish the authoritative main commit")
    comparison = fetch(f"/compare/{commit}...{main}?per_page=1")
    if (comparison.get("status") not in {"ahead", "identical"}
            or comparison.get("base_commit", {}).get("sha") != commit
            or comparison.get("merge_base_commit", {}).get("sha") != commit):
        raise ValueError("Source commit is not an exact ancestor of pinned GitHub main")
    blobs = {}
    for item in complete_tree(commit, fetch):
        name = item["path"]
        path = PurePosixPath(name)
        if (not name or path.is_absolute() or ".." in path.parts or "\\" in name
                or path.as_posix() != name or ":" in name):
            raise ValueError("Unsafe path in source tree")
        if item["type"] == "tree":
            continue
        if item["type"] != "blob" or item["mode"] not in {"100644", "100755", "120000"}:
            raise ValueError("Unsupported source tree entry: " + name)
        if name in blobs or not SHA.fullmatch(item["sha"]):
            raise ValueError("Duplicate or invalid source blob: " + name)
        blobs[name] = item
    if not blobs:
        raise ValueError("Source tree contains no files")
    return blobs, {"repository": REPOSITORY, "source_commit": commit,
                   "verified_main": main, "verified_at": datetime.now(timezone.utc).isoformat(),
                   "policy": "exact-main-ancestry-and-source-bytes"}


def blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def generated_path(name):
    """Only known build/cache locations may add files to a staged Git archive."""
    path = PurePosixPath(name)
    prefixes = (".git", "venv", ".venv", "target", "ui/node_modules", "ui/dist",
                "ui/src/compute/pkg", "python/build", ".pytest_cache", ".ruff_cache",
                "python/.pytest_cache", "python/.ruff_cache")
    return (name in {".deployed", "Cargo.lock"}
            or any(name == prefix or name.startswith(prefix + "/") for prefix in prefixes)
            or (path.parts[0] in {"python", "runner", "tools"} and "__pycache__" in path.parts)
            or (len(path.parts) >= 2 and path.parts[0] == "python" and path.parts[1].endswith(".egg-info")))


def reject_extra_source(root, tracked):
    for directory, directories, files in os.walk(root, followlinks=False):
        # Compute the common prefix once, even for large evidence directories.
        current = Path(directory)
        prefix = "" if current == root else current.relative_to(root).as_posix() + "/"
        for name in list(directories):
            path = current / name
            relative = prefix + name
            if generated_path(relative):
                directories.remove(name)
            elif path.is_symlink():
                directories.remove(name)
                if relative not in tracked:
                    raise ValueError("Untracked source symlink: " + relative)
        for name in files:
            relative = prefix + name
            if relative not in tracked and not generated_path(relative):
                raise ValueError("Untracked source file: " + relative)


def _file_blob(path, name, expected_executable):
    """Stream a Git blob from a regular file without making a second payload copy."""
    try:
        info = os.lstat(path)
    except FileNotFoundError:
        raise ValueError("Missing or substituted tracked source: " + name) from None
    if not stat.S_ISREG(info.st_mode):
        raise ValueError("Missing or substituted tracked source: " + name)
    if os.name == "posix" and bool(info.st_mode & 0o111) != expected_executable:
        raise ValueError("Tracked source executable mode differs: " + name)

    digest = hashlib.sha1(b"blob " + str(info.st_size).encode() + b"\0")
    with open(path, "rb") as stream:
        if not os.path.samestat(info, os.fstat(stream.fileno())):
            raise ValueError("Substituted source during verification: " + name)
        size = 0
        block_size = min(info.st_size + 1, 1024 * 1024)
        while chunk := stream.read(block_size):
            digest.update(chunk)
            size += len(chunk)
    if size != info.st_size:
        raise ValueError("Source size changed during verification: " + name)
    return digest.hexdigest(), size


def verify_source(root, commit, fetch=None):
    """Check tracked files and reject extras outside specific build/cache paths."""
    blobs, receipt = release_tree(commit, fetch)
    root = Path(root).resolve(strict=True)
    prefix = str(root) + os.sep
    total = 0
    for name, item in blobs.items():
        # release_tree has already rejected absolute and noncanonical paths.
        # Check every parent, from the root down, again for every tracked file.
        # Never cache a directory identity across files or verification runs.
        path = prefix
        for part in name.split("/")[:-1]:
            path += part
            if os.path.islink(path):
                raise ValueError("Symlinked source directory: " + name)
            path += os.sep
        path = prefix + name
        if item["mode"] == "120000":
            if not os.path.islink(path):
                raise ValueError("Missing source symlink: " + name)
            data = os.fsencode(os.readlink(path))
            digest, size = blob_sha(data), len(data)
        else:
            digest, size = _file_blob(path, name, item["mode"] == "100755")
        if digest != item["sha"]:
            raise ValueError("Tracked source differs from the main commit: " + name)
        total += size
    reject_extra_source(root, blobs)
    receipt.update(checked_files=len(blobs), checked_bytes=total)
    return receipt


def viewer_files(dist):
    dist = Path(dist)
    if not (dist / "index.html").is_file():
        raise ValueError("Viewer build is missing index.html")
    files = {}
    for path in sorted(dist.rglob("*")):
        if path.is_symlink():
            raise ValueError("Viewer build contains a symlink")
        if path.is_file() and path != dist / ".release.json":
            files[path.relative_to(dist).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return files


def write_viewer_manifest(dist, provenance):
    manifest = {"schema": 1, "main_verification": provenance, "files": viewer_files(dist)}
    (Path(dist) / ".release.json").write_text(json.dumps(manifest, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def verify_viewer_manifest(dist, commit):
    manifest = json.loads((Path(dist) / ".release.json").read_bytes())
    if (manifest.get("schema") != 1
            or manifest.get("main_verification", {}).get("source_commit") != commit
            or manifest.get("files") != viewer_files(dist)):
        raise ValueError("Viewer artifact bytes do not match the verified build manifest")
    return hashlib.sha256((Path(dist) / ".release.json").read_bytes()).hexdigest()


def verify_notebook(commit, manifest_bytes, fetch=None):
    """Bind the existing SHA-256 file manifest to its exact committed Git blob."""
    blobs, receipt = release_tree(commit, fetch)
    entry = blobs.get("ui/public/lab-notebook/manifest.json")
    if entry is None or entry["mode"] != "100644" or blob_sha(manifest_bytes) != entry["sha"]:
        raise ValueError("Notebook manifest is not the exact tracked blob at the main commit")
    receipt["manifest_sha256"] = hashlib.sha256(manifest_bytes).hexdigest()
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--commit", required=True)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--write-viewer-manifest", type=Path)
    action.add_argument("--verify-viewer-manifest", type=Path)
    args = parser.parse_args()
    try:
        receipt = verify_source(args.root, args.commit)
        if args.write_viewer_manifest:
            write_viewer_manifest(args.write_viewer_manifest, receipt)
        if args.verify_viewer_manifest:
            receipt["viewer_manifest_sha256"] = verify_viewer_manifest(args.verify_viewer_manifest, args.commit)
        print(json.dumps(receipt, sort_keys=True))
    except (ValueError, OSError, KeyError, TypeError) as error:
        parser.exit(1, f"Main-only deployment refused: {error}\n")


if __name__ == "__main__":
    main()
