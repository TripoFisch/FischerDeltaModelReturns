"""Verify the public records, host-only plan hashes and optional raw material."""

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


def read(key):
    return json.loads((HERE / (key + ".json")).read_bytes())


def valid(name):
    return (
        bool(re.fullmatch(r"[a-zA-Z0-9][-a-zA-Z0-9_.]+\.(?:json|py|md|txt)", name))
        and ".." not in name
    )


def public_files():
    result = {}
    for p in sorted(HERE.iterdir()):
        if p == LEDGER or p.name in ("__pycache__", ".ruff_cache"):
            continue
        assert p.is_file() and not p.is_symlink() and valid(p.name), p
        assert b"\r" not in p.read_bytes(), p
        assert all(b.rstrip() == b for b in p.read_bytes().splitlines()), p
        result[p.name] = digest(p)
    return result


def versions():
    import fdmr_py

    return {
        "python": platform.python_version(),
        "packages": {
            k: importlib.metadata.version(k)
            for k in ("numpy", "scipy", "requests", "rasterio")
        },
        "native": digest(Path(fdmr_py.__file__)),
    }


def inputs():
    folder = Path(os.environ["SCR"])
    known = read("evaluated")["inputs"]
    for name in known:
        assert re.fullmatch(
            r"(?:pool-202[46]-(?:10|11|12)-[0-9]{2}|csv-202[13]-08-02)\.(?:bin|receipt)",
            name,
        )
        assert known[name] == digest(folder / name)
    return known


def deps():
    expected = read("pre")["dependencies"]
    for name, h in expected.items():
        p = ROOT / name
        assert (
            not Path(name).is_absolute()
            and ".." not in name
            and p.resolve().is_relative_to(ROOT.resolve())
        )
        if name.startswith("tools/validation/bay_pool_waves_20261229/"):
            p = Path(os.environ["PW"]) / p.name
        assert digest(p) == h, name
    return expected


def verify(mode):
    assert mode in ("stamp", "public", "guest", "input", "all")
    known = {}
    for k in ("pre", "evaluated"):
        doc = read(k)
        for file, h in doc["files"].items():
            assert valid(file) and digest(HERE / file) == h, file
        known.update(doc.get("host_plans", {}))
    found = public_files()
    for name, h in known.items():
        assert valid(name) and name.endswith("-plan.md")
        if mode not in ("guest", "stamp") or name in found:
            assert found.pop(name) == h, name
    if mode == "stamp":
        assert HERE.name.endswith("_scratch") and not LEDGER.exists()
        signed = {
            "date": "2026-12-29",
            "files": found,
            "host_plans": known,
            "separate": inputs(),
            "dependencies": deps(),
            "software": versions(),
        }
        LEDGER.write_text(json.dumps(signed, indent=1) + "\n")
    signed = read("receipts")
    assert found == signed["files"] and known == signed["host_plans"]
    if mode != "public":
        assert deps() == signed["dependencies"]
        assert inputs() == signed["separate"]
    if mode in ("all", "guest"):
        assert versions() == signed["software"]
    print(
        mode, len(found), "artifacts and", len(known), "separate plan hashes verified"
    )


if __name__ == "__main__":
    verify(sys.argv[1])
