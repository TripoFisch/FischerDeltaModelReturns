"""Check the public study independently of the optional source cache."""

import importlib.metadata
import json
import os
import platform
import re
import sys
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LEDGER = HERE / "receipts.json"


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def file_set():
    hashes = {}
    for p in sorted(HERE.iterdir()):
        if p == LEDGER or p.name in ("__pycache__", ".ruff_cache"):
            continue
        assert p.is_file() and not p.is_symlink()
        assert (
            re.fullmatch(r"[a-zA-Z0-9][-a-zA-Z0-9_.]+", p.name) and ".." not in p.name
        )
        assert p.suffix in {".md", ".py", ".json", ".txt"}
        hashes[p.name] = digest(p)
        assert b"\r" not in p.read_bytes()
        assert all(b.rstrip() == b for b in p.read_bytes().splitlines()), p.name
    return hashes


def dependencies():
    deps = json.loads((HERE / "pre.json").read_bytes())["dependencies"]
    for key in deps:
        assert ".." not in key and (ROOT / key).resolve().is_relative_to(ROOT.resolve())
    return {key: digest(ROOT / key) for key in deps}


def inputs():
    expected = {}
    for tag in ("pre", "evaluated"):
        expected.update(json.loads((HERE / (tag + ".json")).read_bytes())["inputs"])
    roots = {
        "branch": Path(os.environ["SCR"]),
        "thermal": HERE.parent / "bay_thermal_source_20261229",
        "spawn": Path(os.environ["BIOCACHE"]),
        "gridley": Path(os.environ["GRCACHE"]),
    }
    actual = {}
    for key in expected:
        bank, filename = key.split("/")
        assert bank in roots
        assert re.fullmatch(
            r"(?:(?:search|bbox|sensor-(?:25|20|85)|station-[a-z0-9]{3}|branch-202[346]-[0-9]{2}-[0-9]{2}-[eh])\.(?:bin|receipt)|(?:water|paths)-202[12346]\.npz|fra-202[346]-H\.bin|202[46]-cnrfc-202[46]\d{6}-ensemble\.bin)",
            filename,
        ), key
        actual[key] = digest(roots[bank] / filename)
    assert actual == expected
    return actual


def links():
    for name in ("pre", "chosen", "evaluated"):
        row = json.loads((HERE / (name + ".json")).read_bytes())
        for key, h in row["files"].items():
            assert Path(key).name == key and digest(HERE / key) == h, key


def versions():
    packages = {
        name: importlib.metadata.version(name)
        for name in ("numpy", "scipy", "requests")
    }
    return {"python": platform.python_version(), "packages": packages}


def main(mode):
    if mode == "stamp":
        from of_lock import complete

        complete()
        links()
        assert HERE.name.endswith("_scratch")
        assert not LEDGER.exists()
        result = {
            "date": "2026-12-29",
            "files": file_set(),
            "separate": inputs(),
            "dependencies": dependencies(),
            "software": versions(),
        }
        LEDGER.write_text(json.dumps(result, indent=1) + "\n")
        return
    assert mode in ("public", "input", "all")
    record = json.loads(LEDGER.read_bytes())
    links()
    found = file_set()
    failures = sorted(
        k
        for k in set(found) | set(record["files"])
        if found.get(k) != record["files"].get(k)
    )
    assert not failures, failures
    if mode != "public":
        assert inputs() == record["separate"]
        assert dependencies() == record["dependencies"]
    if mode == "all":
        assert versions() == record["software"]
    print(mode, "verified", len(found), "public files")


if __name__ == "__main__":
    main(sys.argv[1])
