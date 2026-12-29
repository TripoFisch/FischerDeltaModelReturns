"""Pin the two additional training campaigns and the prior comparison code."""

import json
import os
import sys
from pathlib import Path

from ri_source import digest
from ri_source import protocol as parent

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RI = HERE.parent / "bay_heat_traces_20261229"
BIO = HERE.parent / "bay_spawn_exposure_20261229"
TS = HERE.parent / "bay_thermal_source_20261229"
PLANS = {
    "decay-plan.md": "2191b51624a698ebfb7e04b5bf2bc87e6fe78af839921b261220b6e68e733bc7",
    "departure-plan.md": "7b45cd29429f767fd6da471042f6dbf425b0e1b272f1acfdbee0a63545655b99",
    "ensemble-plan.md": "b650f8749ad995590c3abbddb402cd4b6df163bba2f503d81072f9c3b8d05b58",
    "fish-plan.md": "de399ad7f6c54d1ac6ec8b3dda3b56f8fe12d521c01057af9a1cdfb3b396a41d",
    "freeze-plan.md": "abec8ad94ff9d17e41bc734ad8549fc6d358dc6d21d36ce79d4cb0beae736a88",
    "inversion-plan.md": "8e7c14d70c0fe92afd89823ef8a11518767ed75634e64c82dc450553e593b8e8",
    "pulse-plan.md": "8c7e86a1df53cba3fb2313231ed3a62e6d85e6c42d91cf231ecec98843f8d708",
    "resilience-plan.md": "2e67bb9e4b798e8ee460c5046a04d27e9c3fa6fda4d25500a0993fff3ed33abb",
}
FIT = (2021, 2022)


def read(k, folder=HERE):
    return json.loads((folder / (k + ".json")).read_bytes())


def save(k, obj):
    p = HERE / (k + ".json")
    raw = (
        json.dumps(obj, allow_nan=False, indent=1, default=lambda a: a.tolist()) + "\n"
    )
    if p.exists():
        assert raw == p.read_text(), k
    else:
        p.write_text(raw)


def protocol():
    p = parent()
    files = p["dependencies"]
    paths = p["inputs"]
    for name in (
        "ri_model.py",
        "ri_source.py",
        "ri_methods.py",
        "ri_alert.py",
        "evaluated.json",
    ):
        path = RI / name
        files[path.relative_to(ROOT).as_posix()] = digest(path)
    for y in FIT:
        ref = BIO / f"riffle-{y}.json"
        files[ref.relative_to(ROOT).as_posix()] = digest(ref)
        raw = read(f"riffle-{y}", BIO)["H"]
        name = f"water-{y}.npz"
        paths["TS/" + name] = read("receipts", TS)["separate"][name]
        paths["BIOCACHE/" + raw["cache"]] = raw["sha256"]
    for key, h in paths.items():
        folder, name = key.split("/")
        assert digest(Path(os.environ[folder]) / name) == h
    return {"dependencies": files, "inputs": paths, "host_plans": PLANS}


def check(k):
    d = read(k)
    assert d == d | protocol()
    for name, h in d["files"].items():
        assert digest(HERE / name) == h, name


def seal(k):
    assert not (HERE / (k + ".json")).exists()
    save(
        k,
        {
            "files": {p.name: digest(p) for p in sorted(HERE.iterdir()) if p.is_file()},
            **protocol(),
        },
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["pre"]:
        seal("pre")
    elif sys.argv[1:] == ["choose"]:
        check("pre")
        seal("chosen")
    elif sys.argv[1:] == ["end"]:
        check("chosen")
        seal("evaluated")
    elif sys.argv[1:] == ["check"]:
        check("chosen")
    else:
        raise RuntimeError("unexpected action")
