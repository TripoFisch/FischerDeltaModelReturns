import numpy as np
from frontier import MISSING, STEP, Panel
from warning_clock import RULES, choose, followup, measures, percentile


def panel(x, fetched=None):
    if fetched is None:
        fetched = np.arange(len(x)) * STEP
    return Panel(
        "test",
        "ordinary",
        "demo",
        0,
        0,
        np.asarray(x, dtype=float),
        np.asarray(fetched),
    )


def test_prior_day_quantile():
    q = np.array([[1.0, 3.0, 8.0], [0.0, 2.0, 4.0]])
    good = np.array([[True, False, True], [False, False, False]])
    v, n = percentile(q, good)
    assert np.isclose(v[0], 7.3) and np.isnan(v[1]) and int(n[1]) == 0


def test_unknown_future_and_true_step():
    x = np.r_[np.ones(24) * 10.0, 100.0, 100.0, 100.0]
    p = panel(x)
    d = choose(p)
    y = x.copy()
    y[25:] = 10.0
    b = choose(panel(y))
    for k in RULES:
        assert d.flags[k][23] and b.flags[k][23]
        assert np.array_equal(d.flags[k][:24], b.flags[k][:24])
    assert followup(p, d)[0][23] == "sustained"
    assert followup(panel(y), b)[0][23] == "returned"


def test_tide_changes_without_persistent_steps():
    p = panel(np.sin(np.arange(192) * 2 * np.pi / 48) * 200.0)
    d = choose(p)
    assert d.flags["ratio"].any()
    assert not d.flags["envelope"].any()
    assert not d.flags["motion"].any()


def test_target_strictly_later():
    p = panel(np.arange(100))
    d = choose(p, STEP)
    z = measures(p, d, 1)
    assert z["raw"]["ss"][0] == 2**2 + 3**2 + 4**2 + 5**2
    assert not z["eligibility"][-1]


def test_empty_and_single():
    p = panel(np.array([np.nan, 45.0, np.nan]), [MISSING, 900, MISSING])
    d = choose(p)
    assert len(d.value) == 1 and not d.history[0]
    for k in RULES:
        assert not d.flags[k][0]
    e = choose(panel(np.array([np.nan] * 3), [MISSING] * 3))
    assert not len(e.value)
