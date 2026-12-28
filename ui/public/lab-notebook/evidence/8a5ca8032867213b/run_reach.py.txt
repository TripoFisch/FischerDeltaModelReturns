"""Run a full regional control or branch treatment at one historical start."""

import json
import sys
import time
from pathlib import Path

import numpy as np
from fdmr_plugins.salinity import from_conductance
from lanes import Lanes
from rebuild import BASE, qd, receipt, restored, water_check
from replay import setup, stations

ARMS = (
    "control",
    "partition",
    "depth",
    "instant",
    "memory",
    "depth0",
    "instant0",
    "memory0",
)


def perform(case, area, arm, prefix=""):
    started = time.monotonic()
    assert arm in ARMS
    state = restored(case)
    water, src, grid, issue, last, tr, clock, given, held, *_ = state
    setup(case, area, state, False)
    obs = stations(area, case, grid, given, held)
    lanes = None
    if arm != "control":
        lanes = Lanes(tr, grid, area, arm.rstrip("0"), int(not arm.endswith("0")))
    minimum = float("inf")

    def tally(r, block, *_):
        nonlocal minimum
        assert np.isfinite(block.c).all()
        minimum = min(minimum, float(block.c.min()))

    rr, y, _, check = qd.run(
        water, src, grid, issue, last, obs, every=3, start=tr, tally=tally
    )
    assert np.isfinite(y).all() and minimum >= 0
    if area == "marsh":
        for j in (0, 1):
            y[:, j] = from_conductance(y[:, j])
    assert np.array_equal(clock[rr], np.load(BASE / (case + "-" + area + ".npz"))["t"])
    if arm == "control":
        np.testing.assert_array_equal(y, np.load(BASE / (case + "-adaptive.npz"))[area])
    water_check(water, receipt(case))
    error = float(abs(check["unaccounted"]) / check["mass_start"])
    assert error < 1.0e-6
    stats = {
        "case": case,
        "area": area,
        "arm": arm,
        "minimum": minimum,
        "residual": error,
        "substeps": int(check["substeps_most"]),
        "seconds": time.monotonic() - started,
    }
    if lanes:
        assert lanes.active
        stats.update(max_surface_m_s=lanes.peak, max_exchange_error=lanes.worst)
    path = prefix + case + "-" + area + "-" + arm
    np.save(path + ".npy", y)
    Path(path + ".json").write_text(json.dumps(stats, allow_nan=False))
    print(path, round(stats["seconds"], 2), stats.get("max_surface_m_s"), error)


if __name__ == "__main__":
    for arm in sys.argv[3:]:
        perform(sys.argv[1], sys.argv[2], arm)
