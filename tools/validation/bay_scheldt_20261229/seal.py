"""Source guards for an independent survey transfer. No reserved data parsing."""

import json
import os
import sys
from contextlib import chdir
from hashlib import sha256
from importlib import import_module
from pathlib import Path

import fdmr_py
from fdmr_adapters import rws
from fdmr_plugins import open_network

from reserve import TESTS

SOURCE = Path(os.environ["ROOT"])
HERE = Path.cwd()
BASE = Path(os.environ["ST"])
DONOR = Path(os.environ["ZEELAND"])
GEOM = Path(os.environ["CORRIDOR"])
DUTCH = Path(os.environ["DUTCH"])
MANIFEST = Path("freeze.sha256")
HASHES = Path("sources.json")

assert HERE.name == "bay_scheldt_20261229" and BASE.name == "scheldt"
assert GEOM.name == "zeeland" and DONOR.name == "bay_zeeland_20261229"


def receipt(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def imports():
    # Only the 2019 channel, model definitions and comparative routines.
    # Runs, reports, transfers and time series remain in this study.
    with chdir(DONOR):
        sources = {
            mod: import_module(mod)
            for mod in (
                "corridors",
                "branches",
                "footprints",
                "validation",
                "zeenetwork",
                "zeedata",
                "barrier",
                "effective",
                "harness",
                "collect",
                "trials",
                "profiled",
            )
        }
    sources["corridors"].ROOT = GEOM
    assert sources["validation"].LAB == BASE / "lab"
    assert sources["trials"].ROOT == BASE
    sources["validation"].WINDOWS = TESTS
    return sources


def identification():
    mods = imports()
    recorded = json.loads((DUTCH / "replay-inputs.json").read_bytes())
    old = recorded["input_ids"]["code_and_geometry"]
    for key, v in old.items():
        assert receipt(SOURCE / key) == v, key
    # Hash the imported research source and the observed geometry, without
    # opening either donor validation or this study's reserved stages.
    files = {DUTCH / "replay-inputs.json"}
    for mod in list(sys.modules.values()):
        name = getattr(mod, "__file__", None)
        if name is None:
            continue
        path = Path(name)
        if path.parent in (DUTCH, DONOR):
            files.add(path)
    for filename in (
        "anchors.json",
        "partitions.json",
        "footprint-inputs.json",
        "terrain.sha256",
        "survey.sha256",
        "footprint-checks.json",
        "routes.md",
        "mapping.md",
    ):
        files.add(DONOR / filename)
    native_files = {Path(open_network.__file__), Path(rws.__file__)}
    native_files.update(f for f in Path(open_network.__file__).parent.glob("*.py"))
    files.update(native_files)
    for f in files:
        assert f.is_file() and f.is_relative_to(SOURCE), f
    cells = mods["corridors"].read("braid")
    sig = json.loads((DONOR / "partitions.json").read_bytes())["braid"]
    assert (
        sha256(cells["route"].tobytes() + cells["along"].tobytes()).hexdigest()
        == sig["sha256"]
    )
    atlas = mods["branches"].scenario("braid", 0, 1500)
    more = mods["footprints"].scene("bisect", 0, 750)
    volume = mods["profiled"].volume
    base = volume(*atlas, 0.0)
    split = volume(*more, 0.0)
    for v in (base, split):
        assert abs(v["total_area_m2"] - 313794400) < 0.001
        assert abs(v["total_m3"] - 2769778168) < 1.0

    def fingerprint(data):
        return sha256(
            json.dumps(
                data, sort_keys=True, allow_nan=False, default=lambda x: x.item()
            ).encode()
        ).hexdigest()

    return {
        "source_hashes": {
            str(f.relative_to(SOURCE)): receipt(f) for f in sorted(files)
        },
        "component_source_hashes": old,
        "binding_sha256": receipt(fdmr_py.__file__),
        "braid_cell_cache_sha256": receipt(GEOM / "cells-braid.npz"),
        "assignment_array_sha256": sig["sha256"],
        "input_field_receipts": "reserved.json",
        "calendar": TESTS,
        "opening_geometry": vars(mods["barrier"].PRIMARY),
        "opening_diagnostic": vars(mods["effective"].EFFECTIVE),
        "atlas": {
            k: {
                "signature": fingerprint(obj),
                "section_count": sum(len(c["sections"]) for c in obj[0]),
                "at_zero": volume(*obj, 0.0),
            }
            for k, obj in (("unchanged", atlas), ("bisected", more))
        },
    }


def manifest():
    return "".join(
        receipt(p) + "  " + p.name + "\n"
        for p in sorted(
            [
                *Path().glob("*.py"),
                *Path().glob("scheldt-*-plan.md"),
                Path("reserved.json"),
                HASHES,
            ]
        )
    )


def check():
    assert MANIFEST.read_text() == manifest()
    assert json.loads(HASHES.read_bytes()) == json.loads(
        json.dumps(identification(), allow_nan=False)
    )
    return receipt(MANIFEST)


def main():
    mode = sys.argv[1]
    assert mode in ("check", "freeze", "preview")
    if mode == "preview":
        print(identification()["atlas"])
        return
    if mode == "freeze":
        assert not MANIFEST.exists() and not HASHES.exists()
        HASHES.write_text(
            json.dumps(identification(), allow_nan=False, sort_keys=True, indent=2)
            + "\n"
        )
        MANIFEST.write_text(manifest())
    print("Frozen", check())


if __name__ == "__main__":
    main()
