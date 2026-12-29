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
    "python/fdmr_plugins/river_routing/" + key + ".py" for key in ("channel", "model")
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
    names = [
        "metadata.bin",
        "metadata.receipt",
        "measurements.bin",
        "measurements.receipt",
    ]
    expected = json.loads((HERE / "sources.json").read_bytes())
    actual = {n: digest(cache / n) for n in names}
    assert actual["metadata.bin"] == expected["metadata"]["sha256"]
    assert actual["measurements.bin"] == expected["input"]["sha256"]
    return actual


def versions():
    import fdmr_py

    packages = {
        name: importlib.metadata.version(name)
        for name in ("numpy", "scipy", "openpyxl", "requests")
    }
    return {
        "python": platform.python_version(),
        "packages": packages,
        "fdmr_py_sha256": digest(Path(fdmr_py.__file__)),
    }


def main(mode):
    if mode == "stamp":
        from rp_lock import check

        check()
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
