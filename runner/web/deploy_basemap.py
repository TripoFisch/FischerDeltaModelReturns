"""Activate one verified staged basemap from source already merged into main.

The current archive is retained under previous/ before an atomic replacement.
No download, source update, model cycle, service restart or viewer rebuild occurs.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "runner"))
sys.path.insert(0, str(ROOT / "python"))
from require_main import verify_source
from fdmr_runner.basemap import SOURCE_FILES, archive_header, coverage, sha256
from fdmr_runner.region import load_region


class ActivationReceiptError(RuntimeError):
    """The asset swap succeeded but its completion receipt could not be saved."""


def activate(root, commit, staged, region, destination, geometry, pmtiles, check_only=False):
    root, staged, destination, geometry = map(Path, (root, staged, destination, geometry))
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", region):
        raise ValueError("safe region id required")
    provenance = verify_source(root, commit)
    config = root / "regions" / region / "region.toml"
    settings = load_region(config.parent)
    manifest_path = staged / f"{region}.basemap.json"
    archive = staged / f"{region}.pmtiles"
    if archive.is_symlink() or manifest_path.is_symlink():
        raise ValueError("staged basemap and manifest must be regular files")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    source_hashes = {name: sha256(root / "python/fdmr_runner" / name) for name in SOURCE_FILES}
    if (manifest.get("schema") != 1 or manifest.get("region") != region or settings.id != region
            or not re.fullmatch(r"[0-9a-f]{64}", str(manifest.get("config_sha256", "")))
            or manifest.get("generator_sha256") != source_hashes
            or manifest.get("bounds") != settings.basemap["bbox"]
            or manifest.get("maxzoom") != settings.basemap.get("maxzoom", 15)):
        raise ValueError("staged basemap recipe differs from verified main source")
    if archive.stat().st_size != manifest.get("archive_bytes") or sha256(archive) != manifest.get("archive_sha256"):
        raise ValueError("staged archive differs from its build manifest")
    proof = coverage(geometry, settings.basemap["bbox"], margin_km=5.0)
    if proof["status"] != "pass":
        raise ValueError("current published model does not fit the basemap with 5 km context")
    subprocess.run([pmtiles, "verify", str(archive)], check=True)
    header = archive_header(archive, settings.basemap["bbox"], settings.basemap.get("maxzoom", 15), pmtiles)
    receipt = {"schema": 1, "region": region, "main_verification": provenance,
               "build_config_sha256": manifest["config_sha256"], "active_config_sha256": sha256(config),
               "configuration_bytes_changed": manifest["config_sha256"] != sha256(config),
               "recipe_policy": "exact region, bounds, maxzoom and generator source; unrelated configuration may change",
               "build_manifest_sha256": sha256(manifest_path), "archive_sha256": manifest["archive_sha256"],
               "archive_bytes": manifest["archive_bytes"], "archive_header": header,
               "published_geometry": str(geometry.resolve()), "coverage": proof}
    if check_only:
        return {**receipt, "status": "checked", "activated": False}
    target = destination / archive.name
    if target.resolve() == archive.resolve() or target.is_symlink():
        raise ValueError("activation needs a separate regular destination archive")
    destination.mkdir(parents=True, exist_ok=True)
    lock = destination / f".{region}.basemap.lock"
    lock_fd = os.open(lock, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    temporary = None
    try:
        with os.fdopen(lock_fd, "w") as stream:
            stream.write(f"{os.getpid()}\n")
        if target.is_symlink():
            raise ValueError("destination archive became a symlink; existing map retained")
        with tempfile.NamedTemporaryFile(dir=destination, prefix=f".{region}.", suffix=".pmtiles", delete=False) as stream:
            temporary = Path(stream.name)
            with archive.open("rb") as source:
                shutil.copyfileobj(source, stream, length=1024 * 1024)
            stream.flush()
            os.fsync(stream.fileno())
        if sha256(temporary) != manifest["archive_sha256"]:
            raise ValueError("copied archive failed hash verification; existing map retained")
        temporary.chmod(0o644)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
        previous = None
        if target.exists():
            previous_dir = destination / "previous"
            previous_dir.mkdir(exist_ok=True)
            previous = previous_dir / f"{region}-{stamp}.pmtiles"
            os.link(target, previous)  # same filesystem; preserve old bytes without copying gigabytes
        receipt.update(status="prepared", activated=False, prepared_at=stamp,
                       previous_archive=str(previous) if previous else None)
        # A prepared receipt is never evidence that the live replacement succeeded.
        prepared_path = destination / f"{region}-{stamp}.prepared.json"
        prepared_path.write_text(json.dumps(receipt, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        receipt_path = destination / f"{region}-{stamp}.activation.json"
        temporary.replace(target)
        temporary = None
        receipt.update(status="activated", activated=True, activated_at=datetime.now(timezone.utc).isoformat())
        # If this write fails, the prepared record and current asset hash identify
        # the completed swap; do not misreport an unsuccessful swap as activated.
        try:
            receipt_path.write_text(json.dumps(receipt, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        except OSError as error:
            raise ActivationReceiptError(
                f"archive {target} was replaced with SHA256 {manifest['archive_sha256']}; "
                f"reconcile prepared record {prepared_path}: {error}"
            ) from error
        return receipt
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
        lock.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--staged", type=Path, required=True)
    parser.add_argument("--region", required=True)
    parser.add_argument("--geometry", type=Path, required=True)
    parser.add_argument("--destination", type=Path, default=Path("/srv/fdmr-data/basemap"))
    parser.add_argument("--pmtiles", default="/home/fdmr/bin/pmtiles")
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    if args.root.resolve() != ROOT:
        parser.error("run the activation command from the exact source root being verified")
    try:
        receipt = activate(args.root, args.commit, args.staged, args.region, args.destination,
                           args.geometry, args.pmtiles, args.check_only)
        print(json.dumps(receipt, sort_keys=True, allow_nan=False))
    except ActivationReceiptError as error:
        parser.exit(1, f"Basemap activated but completion receipt failed: {error}\n")
    except (ValueError, OSError, KeyError, TypeError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Basemap activation refused: {error}\n")


if __name__ == "__main__":
    main()
