import numpy as np
from frontier import STEP, Panel
from update_budget import evaluate, revised
from warning_clock import choose, measures


def test_new_report_exactly_at_target():
    x = np.array([100.0])
    period = STEP * np.arange(1, 5)[None, :]
    up, fresh = revised(
        x, np.array([5.0]), period, np.array([STEP]), np.array([True]), 15
    )
    assert up.tolist() == [[100.0, 5.0, 5.0, 5.0]] and not fresh[0, 0]


def test_late_missing_or_unflagged():
    x = np.ones(3)
    period = np.tile(STEP * np.arange(1, 5), (3, 1))
    up, fresh = revised(
        x,
        100 * x,
        period,
        np.array([STEP + 1, 0, 30]),
        np.array([True, True, False]),
        15,
    )
    assert not fresh.any() and np.all(up == 1)


def test_preserve_expired_targets():
    x = np.full(300, 10.0)
    x[120] = 200.0
    x[121] = np.nan
    p = Panel("toy", "synthetic", "demo", 0, 0, x, np.arange(len(x)) * STEP)
    d = choose(p, STEP)
    r = evaluate(p, d, np.array([119]), 1.0, 1, measures(p, d, 1))
    assert r["flags"] == 1 and r["15"]["targets"] == 0
    assert r["30"]["targets"] == 2 and r["30"]["ss"] == 2 * 190**2
    assert r["30"]["lead_seconds_lost"] == 2 * 1800
    assert r["initial"]["ss"] == 4 * 190**2


def test_missed_alarm_unconditional():
    x = np.arange(300.0) + 50
    p = Panel("toy", "synthetic", "demo", 0, 0, x, np.arange(len(x)) * STEP)
    d = choose(p, None)
    r = evaluate(p, d, np.array([119]), 1.0, 1, measures(p, d, 1))
    assert not r["flags"] and r["120"]["targets"] == 0
    assert r["unconditional"]["targets"] == 3
