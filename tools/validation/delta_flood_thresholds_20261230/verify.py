"""Offline repeatability and exclusion checks for the Woodland controls."""

import json
import platform
import sys
from pathlib import Path

import belt
import change
import contact
import corridor
import numpy as np
import pyproj
import rasterio
import reverse
import ridge
import scipy
import sill
from checksources import BOUND, DR, LIFT, SEC, D, save
from fetch import digest

FILES = [
    "paths.json",
    "belt.json",
    "thresholds.json",
    "expansion.json",
    "reverse.json",
    "ridge.json",
    "contacts.json",
]


def run(source, target, boundary, out):
    assert out.resolve() != D
    out.mkdir(exist_ok=True)
    for module in (corridor, belt, sill, change, reverse, ridge, contact):
        module.run(source, target, boundary, out)
    hashes = {}
    for path in (
        list(D.glob("*.py")) + list(D.glob("*.md")) + [out / name for name in FILES]
    ):
        hashes[path.name] = digest(path)
        if (D / path.name).exists():
            assert digest(D / path.name) == hashes[path.name]

    def read(name):
        return json.loads((out / name).read_bytes())

    paths = read("paths.json")
    assert len(paths["scores"]) == 8
    for k, v in paths["splits"].items():
        assert all(d[:4] != k for d in v["training"])
        assert not set(v["training"]) & set(paths["scores"])
        for name in ("free", "local"):
            assert np.max(abs(np.diff(v["paths"][name]["centers"]))) <= 1
    checks = read("reverse.json")
    for day, v in checks["records"].items():
        assert all(
            d[:4] != day[:4] and (d in paths["scores"]) != (day in paths["scores"])
            for d in v["training"]
        )
    events = read("belt.json")["events"]
    assert len(events) == 12
    for v in events.values():
        for sample in v["states"].values():
            for s in sample.values():
                assert s["width"][0] <= s["width"][1]
    change_data = read("expansion.json")
    for day, r in change_data["background"]["records"].items():
        assert all(d[:4] != day[:4] for d in r["reference"])
    for day, r in change_data["preceding"]["records"].items():
        assert all(d[:4] == day[:4] and d < day for d in r["reference"])
    levels = read("thresholds.json")
    limits = read("ridge.json")
    for name, length in [("long", 600), ("longest", 1200)]:
        for i, aperture in enumerate((30, 60)):
            control = limits[str(length) + "_1400"][str(aperture)]
            assert control["pass_cm"] == levels["cases"][name]["west"]["terrain"][i + 1]
            assert control["critical_cm"] <= control["pass_cm"]
    prior = [
        LIFT / "sources.json",
        DR / "sources.json",
        BOUND / "sources.json",
        SEC / "opening.json",
        SEC / "parallel.json",
        DR / "survey.json",
    ]
    save(
        out / "verified.json",
        {
            "hashes": hashes,
            "prior": {p.parent.name + "/" + p.name: digest(p) for p in prior},
            "environment": [
                platform.python_version(),
                np.__version__,
                scipy.__version__,
                rasterio.__version__,
                pyproj.__version__,
            ],
        },
    )
    if (D / "verified.json").is_file():
        assert digest(out / "verified.json") == digest(D / "verified.json")
    print("Verified", len(FILES), "reports", len(hashes), "hashes")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    run(*map(Path, sys.argv[1:]))
