"""New calculations must be fixed before the earlier archive is opened."""

import json
import os
import sys
from pathlib import Path

from rs_source import digest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RS = HERE.parent / "bay_riffle_earlier_20261229"
SP = HERE.parent / "bay_riffle_warming_20261229"
TS = HERE.parent / "bay_thermal_source_20261229"
EARLY = Path(os.environ["RSRAW"])
YEARS = (2021, 2022, 2023, 2024, 2026)
PLANS = {
    "checks-plan.md": "5d1aefe774fd40fd4f00d72ea1d839008913a40afd6fcfba8d0e9bb1a8cd65d3",
    "heat-plan.md": "7f2e4ae22c564090449904ecbaa16813e33f6584e63d0d9f57a1b841ade96c8a",
    "restraint-plan.md": "29f8d2737d465acf82af3a8a932a7b00265f2993e41d18894d1ceff595d59ae7",
    "routing-plan.md": "69b826e658740b51c04a9d205273e9e0729632a6750a631dcdbac79d71adf261",
    "season-plan.md": "99045e0510a27e3315bb59afa3f950875f1cffc3434e3f88fcf1121cc844f17e",
    "storage-plan.md": "de6d0149e8ff93276e311850cc140a915e9dde24bab25fb3c19c84c04770d7bd",
    "targets-plan.md": "d2201f6d1b20b8abc980fc0a87d44b48f5e9d92d60bb84a0ffff1a9a23cc58dd",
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


def protocol():
    assert (
        digest(RS / "chosen.json")
        == "8b5d3001978ef4ef975fb781f224ad8c45b25b759117353295cfa19bb3944a19"
    )
    base = read("chosen", RS)
    deps = base["dependencies"].copy()
    for path, seal in ((RS, "chosen"), (SP, "evaluated")):
        for k, h in read(seal, path)["files"].items():
            if k.endswith(".py"):
                deps[str((path / k).relative_to(ROOT))] = h
        p = path / (seal + ".json")
        deps[str(p.relative_to(ROOT))] = digest(p)
    for y in YEARS:
        p = TS / f"water-{y}.npz"
        deps[str(p.relative_to(ROOT))] = digest(p)
    return {
        "inputs": base["inputs"],
        "dependencies": deps,
        "host_plans": PLANS,
        "spring": list(YEARS[2:]),
        "fall": list(YEARS),
        "prior_collection": base["urls"],
    }


def check(k):
    d = read(k)
    assert d == d | protocol()
    for name, h in d["files"].items():
        assert digest(HERE / name) == h, name
    for name, h in d["dependencies"].items():
        assert digest(ROOT / name) == h, name
    for name, h in d["inputs"].items():
        key, f = name.split("/")
        assert digest(Path(os.environ[key]) / f) == h, name


def register(mode):
    if mode == "check":
        return check("chosen")
    names = {"pre": "pre", "choose": "chosen", "end": "evaluated"}
    assert mode in names and not (HERE / (names[mode] + ".json")).exists()
    if mode == "choose":
        check("pre")
    if mode == "end":
        check("chosen")
    d = protocol()
    if mode == "end":
        earlier = read("evaluated", RS)
        for k, h in earlier["inputs"].items():
            if k.startswith("SCR/"):
                d["inputs"]["RSRAW/" + k.split("/")[1]] = h
        assert sum(k.startswith("RSRAW/") for k in d["inputs"]) == 40
        p = RS / "evaluated.json"
        d["dependencies"][str(p.relative_to(ROOT))] = digest(p)
    else:
        assert not list(EARLY.iterdir())
    save(
        names[mode],
        {
            "files": {p.name: digest(p) for p in sorted(HERE.iterdir()) if p.is_file()},
            **d,
        },
    )
    check(names[mode])


if __name__ == "__main__":
    register(sys.argv[1])
