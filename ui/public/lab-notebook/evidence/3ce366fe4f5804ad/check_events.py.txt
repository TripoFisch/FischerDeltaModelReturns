import numpy as np
from event_check import identity, local, moved, related
from frontier import STEP, Panel


def sample(x, site="demo"):
    return Panel("toy", site, "site", 0, 0, x, np.arange(len(x)) * STEP)


def test_equal_blocks_do_not_cross_gaps():
    x = np.array([1.0, 2.0, 2.0, np.nan, 2.0, 2.0])
    assert identity(x, 1, 1) == 2
    assert identity(x, 5, -1) == 2


def test_shift_and_unsupported_window():
    q = np.r_[np.full(120, 10.0), np.full(120, 30.0)]
    p = sample(q)
    assert moved(p, 120, 24)["shift"] == 20.0
    assert moved(p, 180, 24)["shift"] is None
    assert related(p, 108, 10800.0, 18.0)["1.0"]["three"]["0"]["similar"]
    q[120:124] = np.nan
    assert moved(p, 120, 3)["shift"] is None


def test_hourly_release_and_signed():
    q = np.r_[np.full(120, 12.0), np.full(120, 35.0)]
    q[np.arange(len(q)) % 4 != 0] = np.nan
    assert moved(sample(q, "THA"), 120, 24)["shift"] == 23.0
    water = np.sin(2 * np.pi * (np.arange(240) + 0.2) / 48)
    out = local(sample(water, "11447650"), 120, 119)
    assert out["reversals"] and out["positive"] and out["negative"]
