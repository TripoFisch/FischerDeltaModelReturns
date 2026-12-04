"""Extend the frozen April dataset without fetching or modifying its sources.

The retained filtered-Freeport database predates its CSV quality export. Rebuild
that export from hash-verified archived USGS bytes, never from current readings.
"""
from __future__ import annotations

import argparse
import csv
from datetime import datetime
import hashlib
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
import shutil


FILES = ("observations.sqlite", "discharge.csv", "cdec_observations.sqlite",
         "bear/observations.sqlite", "bear/discharge.csv", "freeport_net/observations.sqlite",
         "river_geometry.json", "input_gaps.json")


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def regular(path):
    if not path.is_file() or path.is_symlink():
        raise ValueError(f"Expected a frozen regular file: {path}")
    if path.suffix == ".sqlite" and any(Path(str(path) + s).exists() for s in ("-wal", "-shm", "-journal")):
        raise ValueError("Use a standalone frozen database, not an active store")


def filtered_quality(source, destination):
    manifest = source / "freeport_net/raw_manifest.json"
    regular(manifest)
    records = json.loads(manifest.read_text())
    rows, receipts, seen = [], [], set()
    start = datetime.fromisoformat("2026-04-01T07:00:00+00:00").timestamp()
    end = datetime.fromisoformat("2026-04-26T07:00:00+00:00").timestamp()
    for entry in records:
        if "/continuous/" not in entry["url"]:
            continue
        if "parameter_code=72137" not in entry["url"]:
            raise ValueError("Freeport raw response must be the native tidally filtered parameter")
        name = PurePosixPath(entry["path"])
        if (name.is_absolute() or ".." in name.parts or name.as_posix() != entry["path"]
                or "\\" in entry["path"] or PureWindowsPath(entry["path"]).drive):
            raise ValueError("Invalid archived response path")
        raw = source / "freeport_net" / name
        regular(raw)
        digest = sha(raw)
        if digest != entry["sha256"]:
            raise ValueError("Archived USGS response hash mismatch")
        receipts.append({**entry, "path": "freeport_net/" + name.as_posix()})
        for feature in json.loads(raw.read_bytes())["features"]:
            p = feature["properties"]
            t = datetime.fromisoformat(p["time"]).timestamp()
            if not start <= t < end:
                continue
            if p["monitoring_location_id"] != "USGS-11447650":
                raise ValueError("Unexpected station in filtered Freeport archive")
            key = (p["time"], p.get("time_series_id"))
            if key in seen:
                raise ValueError("Duplicate observation in archived Freeport pages")
            seen.add(key)
            rows.append({"site": p["monitoring_location_id"], "time_utc": p["time"],
                         "discharge_cfs": p["value"], "approval_status": p.get("approval_status"),
                         "qualifier": p.get("qualifier"), "time_series_id": p.get("time_series_id"),
                         "raw_sha256": digest})
    if not rows:
        raise ValueError("No archived filtered-Freeport observations")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(sorted(rows, key=lambda row: (row["time_utc"], row["time_series_id"] or "")))
    return {"method": "offline USGS raw response export", "raw_manifest_sha256": sha(manifest),
            "raw_responses": receipts, "rows": len(rows), "sha256": sha(destination)}


def prepare(source, measurements, destination):
    source, measurements, destination = map(Path, (source, measurements, destination))
    if destination.exists():
        raise FileExistsError(destination)
    originals = [(name, source / name) for name in FILES] + [("tributary_measurements.json", measurements)]
    for _, path in originals:
        regular(path)
    hashes = {name: sha(path) for name, path in originals}
    destination.mkdir(parents=True)
    provenance = {}
    for name, path in originals:
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
        if sha(path) != hashes[name] or sha(target) != hashes[name]:
            raise ValueError("Frozen source changed during copying")
        provenance[name] = {"method": "byte-copy", "sha256": hashes[name], "bytes": target.stat().st_size}
    provenance["freeport_net/discharge.csv"] = filtered_quality(source, destination / "freeport_net/discharge.csv")
    report = {"schema": 1, "network_fetches": False, "source_files_modified": False, "files": provenance}
    (destination / "preparation.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("measurements", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    print(json.dumps(prepare(args.source, args.measurements, args.destination), indent=2))
