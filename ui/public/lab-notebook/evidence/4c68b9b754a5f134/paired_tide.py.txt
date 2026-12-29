"""Rerun the retained initialization and isolate the concurrent bank contrast."""

import sys
from unittest.mock import patch

import numpy as np

import branch
from replay_tide import EMM, HERE, PRIOR, save
from research_start import initialize
from tidal_scores import get


def simulate(case):
    with patch("replay_tide.initialize", initialize):
        branch.run(case, "confirm")
        branch.run(case, "coupled")
    work = {}
    with (
        get(case, "confirm") as check,
        get(case, "margin") as restart,
        get(case, "coupled") as bank,
        get(case, "coupledbulk") as bulk,
    ):
        for p in [check, bank, bulk]:
            np.testing.assert_array_equal(p["t"], restart["t"])
        np.testing.assert_array_equal(check["y"], restart["y"])
        with np.load(PRIOR / (case + "-observed.npz")) as z:
            j = z["names"].tolist().index(EMM)
        diff = bank["y"] - bulk["y"]
        assert not np.delete(diff, j, axis=1).any()
        y = restart["y"] + diff
        assert np.isfinite(y).all() and (y >= 0).all()
        np.savez_compressed(HERE / (case + "-joint.npz"), y=y, t=restart["t"])
        work.update(
            maximum=float(abs(diff).max()),
            mean=float(abs(diff[:, j]).mean()),
            confirmation=0.0,
        )
    save(case + "-joint.json", work)


if __name__ == "__main__":
    simulate(sys.argv[1])
