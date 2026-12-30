import numpy as np
from context_flow import local
from frontier import STEP, Panel
from phase_at_issue import classify, episode
from warning_clock import choose


def test_majority_and_missing():
    assert not classify(np.array([10.0, 12.0, 1.0, -20.0]), 10.0)["repeat"]
    assert classify(np.array([10.0, 12.0, 1.0, np.nan]), 10.0)["repeat"]
    assert not classify(np.array([10.0, np.nan, np.nan, np.nan]), 10.0)["repeat"]
    assert not classify(np.array([-12.0, -12.0, -10.0, -10.0]), 10.0)["last"]


def sequence(x):
    p = Panel("demo", "flow", "source", 0, 0, x, np.arange(len(x)) * STEP)
    d = local(p, choose(p), "three_hours")[0]
    return p, d


def test_positive_recurring_swing_and_no_leakage():
    x = np.sin(np.arange(760) * 2 * np.pi / 96) * 30 + 300
    p, d = sequence(x)
    flags, f, adj, target, _ = episode(p, d, 479, 96.0)
    assert flags["repeat"] and adj.all()
    assert np.allclose(x[target], f)
    y = x.copy()
    y[481:] += 1.0e5
    g = episode(*sequence(y), 479, 96.0)[1]
    assert np.array_equal(g, f)


def test_cold_start():
    p, d = sequence(np.arange(128.0))
    flags, f, adj, _, _ = episode(p, d, 48, 96.0)
    assert not flags["usable"] and not adj.any()
    assert np.all(f == 49.0)


def test_history_older_than_one_hour_is_not_used():
    x = np.arange(550.0)
    p = Panel("demo", "flow", "source", 0, 0, x, np.arange(len(x)) * STEP)
    p.fetched[:400] = 10**7
    d = local(p, choose(p), "three_hours")[0]
    flags, _, _, _, _ = episode(p, d, 80, 96.0)
    assert flags["usable"] == 0
