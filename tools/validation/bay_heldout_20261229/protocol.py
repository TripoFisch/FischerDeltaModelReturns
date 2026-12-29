"""Freeze separate branch and moving-storage comparisons on two unseen gauge periods."""

import json
import os
import sys
from contextlib import chdir
from hashlib import sha256
from importlib import import_module
from pathlib import Path
from unittest.mock import patch

import fdmr_py
from fdmr_adapters import rws

from windows import FRESH, REPEAT

ROOT = Path(os.environ["ROOT"])
SHAPE = Path(os.environ["ZEELAND"])
CELLS = Path(os.environ["CORRIDOR"])
CHANNEL = Path(os.environ["SCHELDT"])
OTHER = Path(os.environ["BRAID"])
STORE = Path(os.environ["ST"])
DUTCH = Path(os.environ["DUTCH"])
HERE = Path.cwd()
LOCK = HERE / "freeze.sha256"
assert HERE.name == "bay_heldout_20261229" and STORE.name == "heldout"

# Import the donor comparison metrics unchanged. Its source guard expects a
# particular working directory and storage path. No donor run is invoked.
with chdir(CHANNEL), patch.dict(os.environ, {"ST": str(OTHER)}):
    import crossing

with chdir(SHAPE):
    MODULES = {
        n: import_module(n)
        for n in (
            "zeedata",
            "harness",
            "zeenetwork",
            "barrier",
            "branches",
            "effective",
            "footprints",
            "validation",
            "corridors",
            "profiled",
            "trials",
            "coastmesh",
            "accelerated",
        )
    }

DATA = MODULES["zeedata"]
H = MODULES["harness"]
TEST = MODULES["validation"]
MESH = MODULES["coastmesh"]
MODULES["corridors"].ROOT = CELLS
MESH.ROOT = CELLS
assert TEST.LAB == STORE / "lab" and MODULES["trials"].ROOT == STORE
TEST.WINDOWS = {**FRESH, **REPEAT}


def read(file):
    return json.loads(Path(file).read_bytes())


def digest(file):
    return sha256(Path(file).read_bytes()).hexdigest()


def check_script(path):
    for line in path.read_text().splitlines():
        h, k = line.split("  ", 1)
        assert Path(k).name == k and h == digest(path.parent / k), k


def available():
    # Verify both donor decisions, source and geometry, no stage access.
    a = SHAPE / "validation.sha256"
    b = CHANNEL / "freeze.sha256"
    assert (
        digest(a) == "fec7c3e3ece1c06128391b8fecb95615026e3a7b0b479cdfafbdcd649be4c603"
    )
    assert (
        digest(b) == "344b865bb262d862474cf382e765c82760fd02553d01db185adb5dc9b8bbe138"
    )
    for p in (a, b, HERE / "requests.sha256"):
        check_script(p)
    candidate = read(SHAPE / "selected.json")["choice"]
    assert candidate["name"] == "coast_geometry" and candidate["full_series_pass"]
    previous = read(CHANNEL / "sources.json")
    for k, h in read(DUTCH / "replay-inputs.json")["input_ids"][
        "code_and_geometry"
    ].items():
        assert digest(ROOT / k) == h
    geometry = MESH.load(200, 3)
    known = read(SHAPE / "coastal-grids.json")["200_3"]
    assert len(geometry.nominal) == known["mesh"]["n"]
    assert abs(geometry.nominal.sum() - 2769778168.0) < 1.0
    records = {}
    for k, desc in {
        "unchanged": MODULES["branches"].scenario("braid", 0, 1500),
        "bisected": MODULES["footprints"].scene("bisect", 0, 750),
    }.items():
        volume = MODULES["profiled"].volume(*desc, 0.0)
        assert abs(volume["total_m3"] - 2769778168.0) < 1.0
        assert abs(volume["total_area_m2"] - 313794400.0) < 0.001
        profile = sha256(
            json.dumps(
                desc, sort_keys=True, allow_nan=False, default=lambda x: x.item()
            ).encode()
        ).hexdigest()
        assert profile == previous["atlas"][k]["signature"]
        records[k] = profile
    assert digest(CELLS / "cells-braid.npz") == previous["braid_cell_cache_sha256"]
    files = [
        *DUTCH.glob("*.py"),
        a,
        b,
        SHAPE / "reserved.json",
        CHANNEL / "reserved.json",
        Path(rws.__file__),
    ]
    return {
        "sites": H.SITES,
        "bed_volume_m3": float(geometry.nominal.sum()),
        "frozen_inputs": {q.relative_to(ROOT).as_posix(): digest(q) for q in files},
        "native": digest(Path(fdmr_py.__file__)),
        "channel_profiles": records,
        "surface": digest(CELLS / "motion-200-3.npz"),
        "cell_signature": previous["braid_cell_cache_sha256"],
        "opening": candidate,
        "fresh": FRESH,
        "post_hoc_only": REPEAT,
        "requests": "reserved.json",
    }


def jobs():
    rows = crossing.models(MODULES)
    simple = {k: rows[k] for k in ("current", "span", "candidate", "bisected")}
    simple["surface"] = lambda *args: MODULES["accelerated"].run(
        *args, "geometry", (200, 3)
    )
    return simple


def manifest():
    files = sorted(
        [
            *HERE.glob("*.py"),
            *HERE.glob("heldout-*-plan.md"),
            HERE / "reserved.json",
            HERE / "sources.json",
            HERE / "requests.sha256",
        ]
    )
    return "".join(digest(p) + "  " + p.name + "\n" for p in files)


def verify():
    assert LOCK.read_text() == manifest()
    assert read("sources.json") == json.loads(json.dumps(available()))
    return digest(LOCK)


if __name__ == "__main__":
    mode = sys.argv[1]
    assert mode in ("preview", "freeze", "verify")
    if mode == "preview":
        print(available()["channel_profiles"])
    else:
        if mode == "freeze":
            assert not LOCK.exists() and not Path("sources.json").exists()
            assert len(read("reserved.json")) == 8
            H.save("sources", available())
            LOCK.write_text(manifest())
        print("Frozen", verify())
