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
DEPS = [
    "python/fdmr_plugins/river_routing/" + key + ".py"
    for key in ("channel", "model", "fields")
] + [
    "python/fdmr_adapters/usgs.py",
    "python/fdmr_adapters/units.py",
    "python/fdmr_runner/region.py",
    "regions/sf-bay-delta/region.toml",
    "tools/validation/river_measurement_audit/source-evidence.tar.gz",
    "tools/validation/river_measurement_audit/source-audit.json",
    "tools/validation/river_budget/inputs/tributary_measurements.json",
]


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
    return {key: digest(ROOT / key) for key in DEPS}


def inputs():
    cache = Path(os.environ["SCR"])
    expected = json.loads((HERE / "source-wark.json").read_bytes())
    names = ("wark.bin", "wark.receipt")
    actual = {name: digest(cache / name) for name in names}
    assert actual["wark.bin"] == expected["sha256"]
    assert actual["wark.receipt"] == digest(HERE / "source-wark.json")
    return actual


def versions():
    import fdmr_py

    packages = {
        name: importlib.metadata.version(name)
        for name in ("numpy", "scipy", "pypdf", "requests")
    }
    return {
        "python": platform.python_version(),
        "packages": packages,
        "fdmr_py_sha256": digest(Path(fdmr_py.__file__)),
    }


def main(mode):
    if mode == "stamp":
        assert not LEDGER.exists()
        result = {
            "date": "2026-12-29",
            "files": file_set(),
            "separate": inputs(),
            "dependencies": dependencies(),
            "software": versions(),
            "drawing_check": {
                "name": "pypdfium2",
                "version": "5.16.1",
                "wheel_sha256": "d0267f03985910f8e43e7b59047a8e89a26c64d842c7f30e3328f560edcb2f98",
                "needed_for_replay": False,
            },
        }
        LEDGER.write_text(json.dumps(result, indent=1) + "\n")
        return
    assert mode in ("public", "input", "all")
    record = json.loads(LEDGER.read_bytes())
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
