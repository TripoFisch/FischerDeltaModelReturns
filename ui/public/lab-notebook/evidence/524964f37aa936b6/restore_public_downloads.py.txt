"""Restore the exact frozen package from its notebook downloads (stdlib only).

python restore_public_downloads.py public-downloads.json OUTPUT --base-url NOTEBOOK_URL
Use --downloads DIRECTORY instead for a saved notebook evidence directory.
This restores and verifies bytes; it does not execute any scientific audit.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
from pathlib import Path, PurePosixPath
from urllib.parse import urljoin, urlparse
from urllib.request import urlopen


def checked_path(root: Path, name: str) -> Path:
    relative = PurePosixPath(name)
    if relative.is_absolute() or ".." in relative.parts or "\\" in name or ":" in name:
        raise ValueError(f"unsafe relative path: {name}")
    path = root.joinpath(*relative.parts)
    if not path.resolve().is_relative_to(root.resolve()):
        raise ValueError(f"path leaves destination: {name}")
    return path


def verify(data: bytes, record: dict, label: str) -> None:
    if len(data) != record["bytes"] or hashlib.sha256(data).hexdigest() != record["sha256"]:
        raise ValueError(f"byte count or SHA-256 mismatch: {label}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mapping", type=Path)
    parser.add_argument("output", type=Path)
    origin = parser.add_mutually_exclusive_group(required=True)
    origin.add_argument("--base-url", help="directory URL containing the public notebook index.html")
    origin.add_argument("--downloads", type=Path, help="saved notebook tree containing evidence/<hash>/ files")
    args = parser.parse_args()
    mapping = json.loads(args.mapping.read_text(encoding="utf-8"))
    if mapping.get("schema") != 1:
        raise ValueError("unsupported download-map schema")
    if args.base_url and urlparse(args.base_url).scheme not in {"https", "http"}:
        raise ValueError("base URL must use HTTP(S)")
    args.output.mkdir(parents=True, exist_ok=True)
    seen = set()
    for record in mapping["files"]:
        name = record["original"]["path"]
        if name in seen:
            raise ValueError(f"duplicate target: {name}")
        seen.add(name)
        dest = checked_path(args.output, name)
        download = record["download"]
        relative = download["notebook_href"]
        # Validate even for HTTP: links must stay under the notebook directory.
        checked_path(Path("."), relative)
        if args.downloads:
            data = checked_path(args.downloads, relative).read_bytes()
        else:
            url = urljoin(args.base_url.rstrip("/") + "/", relative)
            with urlopen(url, timeout=60) as response:
                data = response.read(download["bytes"] + 1)
        verify(data, download, relative)
        if record["encoding"] == "gzip":
            data = gzip.decompress(data)
        elif record["encoding"] != "identity":
            raise ValueError(f"unsupported encoding for {name}")
        verify(data, record["original"], name)
        if dest.exists():
            if dest.read_bytes() != data:
                raise ValueError(f"refusing to overwrite different existing bytes: {dest}")
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open("xb") as stream:
                stream.write(data)
    manifest_path = args.output / "manifest.json"
    verify(manifest_path.read_bytes(), mapping["frozen_manifest"], "manifest.json")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for name, expected in manifest["files"].items():
        verify(checked_path(args.output, name).read_bytes(), expected, name)
    print(f"Restored and verified {len(manifest['files'])} frozen files plus their unchanged manifest. No scientific audit run.")


if __name__ == "__main__":
    main()
