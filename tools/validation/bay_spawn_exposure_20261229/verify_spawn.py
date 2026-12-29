"""Hash study outputs and optional private local cache separately."""

from __future__ import annotations

import importlib.metadata
import json
import platform
import re
import sys
from datetime import datetime
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
PUBLIC = HERE / "receipts.json"


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def relative_paths(files):
    for p in sorted(files):
        assert p.is_file() and not p.is_symlink()
        assert (
            re.fullmatch(r"[a-zA-Z0-9][-a-zA-Z0-9_.]*", p.name) and ".." not in p.name
        )
        yield p


def stamp():
    from freeze_spawn import verify
    from spawn_inputs import CACHE

    verify()
    seal = json.loads((HERE / "before.json").read_bytes())
    begun = datetime.fromisoformat(seal["utc"]).timestamp()
    public = {p.name: digest(p) for p in relative_paths(HERE.iterdir()) if p != PUBLIC}
    assert all(k.endswith((".json", ".py", ".md")) for k in public)
    cache = {
        p.name: digest(p)
        for p in relative_paths(CACHE.iterdir())
        if not p.name.startswith("paths-")
        and not p.name.startswith(("source.tar", "spawn-exposure-inputs"))
    }
    assert all(k.endswith((".bin", ".receipt", ".npz", ".jpg", ".json")) for k in cache)
    timeline = []
    for receipt in sorted(CACHE.glob("*.receipt")):
        rec = json.loads(receipt.read_bytes())
        name = receipt.stem + (".npz" if receipt.stem.startswith("S2") else ".bin")
        assert cache[name] == rec["sha256"]
        if name.startswith(("fra-2024", "fra-2026")):
            timeline.append(rec["retrieved"])
    assert len(timeline) == 4 and min(timeline) > begun
    versions = {
        name: importlib.metadata.version(name)
        for name in ("numpy", "scipy", "rasterio", "shapely", "pyproj", "requests")
    }
    record = {
        "date": "2026-12-29",
        "python": platform.python_version(),
        "dependencies": versions,
        "rain_receipt": digest(
            HERE.parent / "bay_tributary_rain_20261229" / "receipts.json"
        ),
        "first_transfer_utc_s": min(timeline),
        "files": public,
        "separate": cache,
        "forecasts": {p.name: digest(p) for p in sorted(CACHE.glob("paths-*.npz"))},
    }
    PUBLIC.write_text(json.dumps(record, indent=1) + "\n")


def check(root, files):
    for p in relative_paths(root / key for key in files):
        assert digest(p) == files[p.name], p.name


def main():
    if sys.argv[1:] == ["stamp"]:
        stamp()
    ledger = json.loads(PUBLIC.read_bytes())
    check(HERE, ledger["files"])
    print("Study files", len(ledger["files"]))
    if sys.argv[1:] in (["inputs"], ["all"]):
        from spawn_inputs import CACHE

        assert (
            digest(HERE.parent / "bay_tributary_rain_20261229" / "receipts.json")
            == ledger["rain_receipt"]
        )
        from freeze_spawn import verify

        verify()
        check(CACHE, ledger["separate"])
        print("Input cache", len(ledger["separate"]))
        if sys.argv[1:] == ["all"]:
            check(CACHE, ledger["forecasts"])
            print("Private derived files", len(ledger["forecasts"]))


if __name__ == "__main__":
    main()
