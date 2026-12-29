"""Read only archived Dutch terrain and development calendars, preserving their identity guards."""

import json
import os
from contextlib import chdir
from hashlib import sha256
from importlib import import_module
from pathlib import Path
from unittest.mock import patch

import numpy as np

HERE = Path.cwd()
BASE = Path(os.environ["ZEELAND"])
CELLS = Path(os.environ["CORRIDOR"])
WORK = Path(os.environ["ST"])
assert HERE.name == "bay_inlet_20261229" and WORK.name == "inlet"

with chdir(BASE), patch.dict(os.environ, {"ST": str(CELLS)}):
    H = import_module("harness")
    mesh = import_module("coastmesh")
    accelerated = import_module("accelerated")
    timed = import_module("timed")
    trials = import_module("trials")
    terrain = import_module("terrain")
    press = import_module("pressure")

assert H.ROOT == mesh.ROOT == CELLS
assert H.zeedata.LAB == Path(os.environ["NLD"]) / "lab"
PERIODS = ("continuous", "pia")
GRIDS = (200, 100)
MAIN = "geometry"
THRESHOLD = 3


def read(p):
    return json.loads(Path(p).read_bytes())


def digest(source):
    return sha256(source.read_bytes()).hexdigest()


def frozen(name):
    path = HERE / (name + ".sha256")
    for line in path.read_text().splitlines():
        h, f = line.split("  ", 1)
        assert Path(f).name == f and h == digest(HERE / f), f
    return digest(path)


def expected(period, dx, dt):
    assert period in PERIODS and dx in GRIDS
    label = "coast" if dx == 200 else "tightgeometry"
    return read(BASE / f"{label}-{period}-{dt}.json")["coast_geometry"]


def physical(dx):
    assert dx in GRIDS
    return mesh.load(dx, THRESHOLD)


def old_profile(dx):
    with np.load(mesh.pathname(dx, THRESHOLD), allow_pickle=False) as f:
        return f["core"]


def coords(g):
    i, j = np.nonzero(g.wet)
    assert len(i) == len(g.storage)
    return np.c_[terrain.X0 + (j + 0.5) * g.dx, terrain.Y0 + (i + 0.5) * g.dx]


def inputs():
    record = {"inherited": {}, "faces": {}}
    for name in (
        "harness.py",
        "coastmesh.py",
        "wavegrid.py",
        "pressure.py",
        "accelerated.py",
        "timed.py",
        "trials.py",
        "terrain.py",
        "corridors.py",
        "littoral.md",
        "elevations.json",
    ):
        record["inherited"][name] = digest(BASE / name)
    for period in PERIODS:
        series = H.development(period)
        assert set(series) == set(H.SITES)
        for dx in GRIDS:
            old = expected(period, dx, 300)
            assert old["decision"]["passes"]
    for dx in GRIDS:
        fields = physical(dx)
        grid = fields.grid
        core = old_profile(dx)
        width = grid.area / grid.depth
        assert np.max(abs(width / 20 - np.rint(width / 20))) < 1e-10
        assert min(core) > 0 and np.all(core <= grid.storage)
        record["faces"][dx] = {
            "motion_sha256": digest(mesh.pathname(dx, THRESHOLD)),
            "count": len(grid.a),
            "cells": len(grid.storage),
            "ports": len(grid.portals),
            "core_m2": int(core.sum()),
            "mean_waterline_m2": int(grid.storage.sum()),
            "width_quantiles_m": np.quantile(width, [0, 0.01, 0.5, 0.99, 1]).tolist(),
            "above_core_ratio_q99": np.quantile(grid.storage / core, 0.99),
        }
    record["readings"] = digest(H.DUTCH / "replay-inputs.json")
    H.save("fields", record)
    print(record["faces"])


if __name__ == "__main__":
    inputs()
