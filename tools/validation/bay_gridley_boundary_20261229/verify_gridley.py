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
    assert not PUBLIC.exists()
    from gridley_sources import CACHE
    from seal_gridley import check as verify

    verify()
    seal = json.loads((HERE / "before.json").read_bytes())
    begun = datetime.fromisoformat(seal["utc"]).timestamp()
    public = {p.name: digest(p) for p in relative_paths(HERE.iterdir()) if p != PUBLIC}
    assert all(k.endswith((".json", ".py", ".md")) for k in public)
    cache = {
        p.name: digest(p)
        for p in relative_paths(CACHE.iterdir())
        if p.suffix in (".bin", ".receipt")
    }
    assert all(k.endswith((".bin", ".receipt")) for k in cache)
    timeline = []
    for receipt in sorted(CACHE.glob("*.receipt")):
        rec = json.loads(receipt.read_bytes())
        name = receipt.stem + ".bin"
        assert cache[name] == rec["sha256"]
        if name.startswith(("winter-", "202602", "202603")):
            timeline.append(rec["retrieved"])
    assert len(timeline) == 18 and min(timeline) > begun
    versions = {
        name: importlib.metadata.version(name)
        for name in ("numpy", "scipy", "requests")
    }
    record = {
        "date": "2026-12-29",
        "python": platform.python_version(),
        "dependencies": versions,
        "thermal_receipt": digest(
            HERE.parent / "bay_thermal_source_20261229" / "receipts.json"
        ),
        "first_transfer_utc_s": min(timeline),
        "files": public,
        "separate": cache,
    }
    PUBLIC.write_text(json.dumps(record, indent=1) + "\n")


def check(root, files):
    for p in relative_paths(root / key for key in files):
        assert digest(p) == files[p.name], p.name


def main():
    assert sys.argv[1:] in (["public"], ["all"], ["stamp"], ["inputs"])
    if sys.argv[1:] == ["stamp"]:
        stamp()
    ledger = json.loads(PUBLIC.read_bytes())
    check(HERE, ledger["files"])
    counter = {p.name for p in HERE.iterdir() if p.is_file() and p != PUBLIC}
    assert counter == set(ledger["files"])
    print("Study files", len(ledger["files"]))
    if sys.argv[1:] in (["inputs"], ["all"]):
        from gridley_sources import CACHE

        assert (
            digest(HERE.parent / "bay_thermal_source_20261229" / "receipts.json")
            == ledger["thermal_receipt"]
        )
        from seal_gridley import check as verify

        verify()
        check(CACHE, ledger["separate"])
        print("Input cache", len(ledger["separate"]))
        if sys.argv[1:] == ["all"]:
            assert platform.python_version() == ledger["python"]
            for name, version in ledger["dependencies"].items():
                assert importlib.metadata.version(name) == version


if __name__ == "__main__":
    main()
