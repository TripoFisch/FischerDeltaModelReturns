"""Run a full regional control or branch treatment at one historical start."""

import json
import sys
import time
from pathlib import Path

import numpy as np
from parallel import ARMS, Parallel
from rebuild import BASE, qd, receipt, restored, water_check
from replay import setup, stations


def perform(case, area, arm, prefix=""):
    started = time.monotonic()
    assert arm in ARMS and area == "river"
    state = restored(case)
    water, src, grid, issue, last, tr, clock, given, held, *_ = state
    setup(case, area, state, False)
    obs = stations(area, case, grid, given, held)
    lanes = None
    if arm != "control":
        lanes = Parallel(tr, grid, arm)
    minimum = float("inf")

    def tally(r, block, *_):
        nonlocal minimum
        assert np.isfinite(block.c).all()
        minimum = min(minimum, float(block.c.min()))

    rr, y, _, check = qd.run(
        water, src, grid, issue, last, obs, every=3, start=tr, tally=tally
    )
    assert np.isfinite(y).all() and minimum >= 0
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
        stats.update(max_node_error=lanes.worst)
        sides = np.array(lanes.samples)
        assert sides.shape == (len(y), 3) and np.array_equal(sides[:, 1], y[:, 1])
        np.save(prefix + case + "-sides-" + arm + ".npy", sides)
    path = prefix + case + "-" + area + "-" + arm
    np.save(path + ".npy", y)
    Path(path + ".json").write_text(json.dumps(stats, allow_nan=False))
    print(path, round(stats["seconds"], 2), stats.get("max_node_error"), error)


if __name__ == "__main__":
    for arm in sys.argv[3:]:
        perform(sys.argv[1], sys.argv[2], arm)
