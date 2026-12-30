"""Repeat site controls and verify season exclusion, geometry and conservation."""

import json
import platform
import sys
from pathlib import Path

import evidence
import gradient
import kinetic
import levee
import numpy as np
import pyproj
import rasterio
import scipy
import shapely
import speeds
import stress
import wide
from checksources import BOUND, DR, LIFT, SEC, save
from fetch import digest

D = Path(__file__).resolve().parent
FILES = [
    "bearing",
    "critical",
    "profiles",
    "shared",
    "shoulders",
    "gradient",
    "stress",
    "powers",
]


def run(source, target, boundary, cache, out):
    assert out.resolve() != D
    out.mkdir(exist_ok=True)
    for module in (evidence, wide, kinetic, levee, gradient, stress, speeds):
        module.run(source, target, boundary, cache, out)
    hashes = {}
    for path in [
        *D.glob("*.md"),
        *D.glob("*.py"),
        *[out / (f + ".json") for f in FILES],
    ]:
        hashes[path.name] = digest(path)
        if (D / path.name).exists():
            assert digest(D / path.name) == hashes[path.name], path

    def read(stem):
        return json.loads((out / (stem + ".json")).read_bytes())

    initial = read("profiles")["observations"]
    bounded = read("shoulders")["profiles"]
    transferred = read("stress")["records"]
    assert len(initial) == 13 and initial.keys() == bounded.keys() == transferred.keys()
    for k, r in bounded.items():
        for a, b in (("nominal", "wide"), ("cw", "cw"), ("ccw", "ccw")):
            x = transferred[k]["trials"][a]["measured_cut"]
            y = r["cases"][b]["trials"]["all_cut"]
            assert x["terrain"] == y["w"] and x["over"] == (y["status"] == "shoulder")
    cases = 0
    worst = 0.0
    for name in ["shared", "gradient", "powers"]:
        body = read(name)
        for i, r in body["trials"].items():
            if name != "powers":
                fold = body["folds" if name == "shared" else "parameters"][r["fold"]]
                assert i not in fold["training"]
            for p in r["pred"].values():
                assert p["main"] >= 0 and p["side"] >= 0 and np.isfinite(p["h"])
                worst = max(worst, abs(p["main"] + p["side"] - r["flow"]))
                cases += 1
    assert worst < 1.0e-7
    dep = [
        LIFT / "sources.json",
        DR / "survey.json",
        BOUND / "sources.json",
        BOUND / "sections.json",
        SEC / "parallel.json",
        SEC / "opening.json",
        SEC / "road.json",
        SEC / "parallel.py",
        D.parent / "delta_flood_onset_20261230" / "inputs.json",
    ]
    result = {
        "hashes": hashes,
        "prior": {p.parent.name + "/" + p.name: digest(p) for p in dep},
        "flow_checks": cases,
        "max_residual": worst,
        "environment": [
            platform.python_version(),
            np.__version__,
            pyproj.__version__,
            rasterio.__version__,
            scipy.__version__,
            shapely.__version__,
        ],
    }
    save(out / "verified.json", result)
    if (D / "verified.json").is_file():
        assert digest(out / "verified.json") == digest(D / "verified.json")
    print(
        "Verified",
        len(FILES),
        "reports,",
        cases,
        "flow checks,",
        worst,
        "maximum residual",
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    run(*map(Path, sys.argv[1:]))
