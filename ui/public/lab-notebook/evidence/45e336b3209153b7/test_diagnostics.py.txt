import numpy as np
import pytest
from contributions import partition, timing
from diagnose import audit, single


def test_partition_weighting_and_partial_last_block():
    y = np.zeros(110)
    z = np.r_[np.tile([2.0, 4.0], 50), np.full(10, -1.0)]
    y[0:2] = np.nan
    s = partition(y, z)
    assert s["n"] == 108 and s["background"] == 892
    assert s["swing"] == 98 and s["sse"] == 990
    assert s["drop_low"] == 1.0 and s["drop_high"] == pytest.approx(10**0.5)


def test_timing_recovers_three_quarters_but_not_level():
    t = np.arange(200)
    y = np.sin(t / 8.0)
    x = 9 + np.sin((t - 3) / 8.0)
    y[9] = np.nan
    r = timing(y, x)
    assert r["lag_min"] == 45 and r["oracle"] < 1.0e-20
    assert r["interior"] == 167 and r["blocks"] == 2
    assert partition(y, x)["background"] > 10000


def test_missing_block_and_constant_prediction():
    y = np.arange(217, dtype=float)
    y[20:88] = np.nan
    r = timing(y, np.ones(217))
    assert r["blocks"] == 1 and r["lag_min"] == 0
    assert r["oracle"] == r["centered"]


def test_spike_cannot_cross_a_gap_or_an_edge():
    y = np.ones(300)
    y[[0, 4, 57, 90, 99, 100, 299]] = 100
    y[3] = np.nan
    y[70:86] = np.nan
    assert np.array_equal(np.flatnonzero(single(y)), [57, 90])
    assert audit(y)["longest"] == 16


def test_isolated_threshold_changes_no_scores():
    y = np.ones(100)
    y[16] = 6.0
    assert audit(y)["isolated4"] == 1
    assert audit(y)["isolated6"] == 0
    assert partition(y, np.ones(100))["sse"] == 25.0
