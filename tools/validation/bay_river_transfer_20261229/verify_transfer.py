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
    cache = Path(os.environ["SCR"])
    expected = json.loads((HERE / "pre.json").read_bytes())["inputs"]
    assert len(expected) == 160
    new = {}
    for name in ("chosen", "evaluated"):
        new.update(json.loads((HERE / (name + ".json")).read_bytes())["images"])
    assert len(new) == 60 and all(
        re.fullmatch(r"ind-[a-z0-9-]+\.(?:bin|receipt)", n) for n in new
    )
    assert all(
        re.fullmatch(
            r"(?:public-[0-9]{8}-[12]|naip-[a-z0-9-]+-1|flight-[a-z]+)\.(?:bin|receipt)",
            n,
        )
        for n in expected
    )
    expected.update(new)
    actual = {n: digest(cache / n) for n in expected}
    assert actual == expected
    return actual


def links():
    for name in ("pre", "chosen", "evaluated"):
        row = json.loads((HERE / (name + ".json")).read_bytes())
        for key, h in row["files"].items():
            assert Path(key).name == key and digest(HERE / key) == h, key


def versions():
    import fdmr_py

    packages = {
        name: importlib.metadata.version(name)
        for name in (
            "numpy",
            "scipy",
            "pyproj",
            "rasterio",
            "affine",
            "requests",
            "pillow",
        )
    }
    return {
        "python": platform.python_version(),
        "packages": packages,
        "fdmr_py_sha256": digest(Path(fdmr_py.__file__)),
    }


def main(mode):
    if mode == "stamp":
        from gp_lock import complete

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
