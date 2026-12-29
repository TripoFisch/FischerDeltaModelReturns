"""Restrict replay to three archived summers and issue-dated GEFS weather."""

import json
import os
import sys
from pathlib import Path

from az_records import inventory
from az_source import YEARS, digest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
AZ = HERE.parent / "bay_afterbay_fall_20261229"
FEATHER = HERE.parent / "bay_feather_energy_20261229"
TS = HERE.parent / "bay_thermal_source_20261229"
HY = HERE.parent / "bay_hybrid_20261228"
PLANS = {
    "archive-plan.md": "793a06e0678f55662bc2388cad6644de10f487644b34b5424a1e4f2b9041fc35",
    "balance-plan.md": "f33ced5dc1db42367c4d39bd997f84520c2e501842f6f7e68e224346a30dce68",
    "calibration-plan.md": "fc2fafbdbaa861941f0760b0e23b9ee1eb48a26688b35daba81381429c365ab3",
    "hourly-plan.md": "e119902d97cad3f0eac482073e9f13498e1c86c0fc64433851493f2b41d26e05",
    "radiation-plan.md": "6ae9ff22c0307f195d087f8d87e5461195b37cf67e5643e7836e9f306ac65663",
    "source-plan.md": "6a51cfb1d119c635f5ef296188746717dfdf72cf4b1efeaa773db052c63afd78",
    "timing-plan.md": "50599cbcf779ec73a02ec47e3ad054bb47dd51a75bdd16d60f397a0cf3708eca",
    "transfer-plan.md": "57ed06b29787335cfd007f39de4710ae8b6e62ec134d4c6b5adb44fb6926ec62",
    "uncertainty-plan.md": "2831af1df0ae5df5d574e465157c720128d1b800e05041ffeb1130f2cffe5285",
}


def protocol():
    d = read("evaluated", AZ)
    deps = d["dependencies"].copy()
    for name, h in d["files"].items():
        if name.endswith(".py"):
            deps[str((AZ / name).relative_to(ROOT))] = h
    for p in (
        AZ / "evaluated.json",
        FEATHER / "overlap-2024.json",
        FEATHER / "overlap-2026.json",
    ):
        deps[str(p.relative_to(ROOT))] = digest(p)
    for year in YEARS:
        for kind in ("daily", "extra"):
            p = HY / f"air-{kind}-{year}.json"
            deps[str(p.relative_to(ROOT))] = digest(p)
    inputs = d["inputs"].copy()
    for year in YEARS:
        for name, _ in inventory(year):
            for ext in (".bin", ".receipt"):
                key = name + ext
                inputs["AZRAW/" + key] = d["records"][key]
    for name, h in deps.items():
        assert digest(ROOT / name) == h, name
    for name, h in inputs.items():
        k, f = name.split("/")
        assert digest(Path(os.environ[k]) / f) == h, f
    return {
        "dependencies": deps,
        "inputs": inputs,
        "host_plans": PLANS,
        "years": list(YEARS),
    }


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
    (mode,) = sys.argv[1:]
    if mode == "pre":
        seal("pre")
    elif mode == "choose":
        check("pre")
        seal("chosen")
    elif mode == "end":
        check("chosen")
        seal("evaluated")
    elif mode == "check":
        check("chosen")
    else:
        raise RuntimeError("unexpected action")
