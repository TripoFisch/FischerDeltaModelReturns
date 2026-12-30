"""Independent support, time and physics checks for the seasonal fork comparison."""
import numpy as np

from attribution import decomposition, diagnostics
from fork_grade import observe, score
from fork_pool import combine
from profiles import physics


def test_time_and_receipt_are_separate():
    records = np.array([[0., 1., 10.], [900., 2., 2000.], [1800., 7., 1900.]])
    y, held, on_time, status = observe(records, np.array([1800, 2700]))
    assert held == 2. and on_time == 1. and not status["receipt_by_issue"]
    assert y[0] == 7. and np.isnan(y[1])
    _, _, got, _ = observe(records, np.array([900]))
    assert got is None


def test_missing_week_and_thin_support():
    y = np.arange(1344, dtype=float)
    a = y.copy()
    a[1010:] = np.nan
    b = y + 2
    r = score(y, {"a": a, "b": b}, False)
    assert r["covered"] and r["all"]["n"] == 1010
    a[672:] = np.nan
    assert not score(y, {"a": a, "b": b}, False)["covered"]
    assert combine([], "all") == {"n": 0}


def test_center_per_start_and_pool_same_samples():
    y = np.ones(1344)
    v = np.r_[np.ones(672), np.full(672, 3.)]
    full = score(y, {"a": v, "hold": v}, True)
    other = score(y, {"a": v}, True)
    assert full["all"]["models"]["a"]["sse"] == 1344
    assert full["week2"]["models"]["a"]["sse"] == 672
    pooled = combine([full, other], "all")
    assert set(pooled["methods"]) == {"a"} and pooled["methods"]["a"]["rmse"] == 1.



def test_gaps_split_repetitions_and_reversals():
    t = np.array([0, 900, 2700, 3600, 5400, 6300])
    v = np.array([1, 1, 1, -1, 1, 2])
    summary = diagnostics(t, v)
    assert summary["turns"] == 1 and summary["longest"] == 2
    assert summary["adjacent"] == 3 and summary["negative"] == 1


def test_tide_breakdown_conserves_error_across_gaps():
    h = np.delete(np.arange(1344) * .25, np.arange(50, 80))
    signal = np.sin(2 * np.pi * h / 12.4206012)
    parts = decomposition(h, np.zeros_like(h), signal)
    assert parts["twice"] > .99 * (signal @ signal)
    assert np.isclose(sum(parts.values()), signal @ signal)
    assert np.isclose(decomposition(h, signal, signal + 2.)["mean"], 4 * len(h))


def test_velocity_profile_and_full_and_zero_limits():
    shape = np.full(3, .06)
    modes, fraction = physics(shape, np.array([0., 1.e-6, .98]))
    assert fraction[0] == 0. and fraction[2] == 1.
    assert 0 < fraction[1] < 1
    assert np.isclose((8 / 7)**2 * 7 / 9 - 1, modes["power"][0][0])
    assert modes["penetration"][0][2] == shape[2]
    assert np.isclose(modes["penetration"][1][2], .98)
    assert modes["penetration"][1][0] == 0.
    assert modes["penetration"][1][1] > 1.e-6
