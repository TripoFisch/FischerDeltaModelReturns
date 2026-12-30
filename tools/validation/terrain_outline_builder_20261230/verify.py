"""Recheck source identities, the tested candidate and survey-bin fallback in memory."""

import hashlib
import json
import tomllib
from pathlib import Path

import numpy as np
from candidate import terrain_outline
from fdmr_runner import pool_water as pw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HASHES = json.loads((HERE / "inputs.json").read_bytes())
REGION = ROOT / "regions" / "sf-bay-delta"


def confirm():
    for f, digest in HASHES.items():
        assert hashlib.sha256((ROOT / f).read_bytes()).hexdigest() == digest


confirm()
cfg = tomllib.loads((REGION / "dsm2.toml").read_text())["pool_water"]
report = {}
for name, src in cfg.items():
    if "cells" not in src:
        continue
    exact = terrain_outline(REGION, src)
    assert pw.terrain_outline(REGION, src) == exact
    points, dx, close, _ = pw.cells_of(REGION, src)
    lines = pw.cells_outline(points, dx, close=close) if exact is None else exact
    locations, estimated = pw.points(lines)
    out = pw.build(REGION, only=[name])["pools"][name]
    assert np.array_equal(locations, out["points"])
    assert out["polygons"] == pw.polygons(lines)
    assert out["area_m2"] == round(estimated if exact is None else len(points) * dx**2)
    report[name] = {
        "points": len(locations),
        "area_m2": out["area_m2"],
        "survey_grid": exact is not None,
    }
confirm()
print(json.dumps({"tested_sources": len(HASHES), "builds": report}, indent=2))
