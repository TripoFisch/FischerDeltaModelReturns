import numpy as np
from challenge_point import scheduled
from frontier import STEP, Panel
from offclock_cases import crossings, evaluate, sample
from warning_clock import choose


def panel(x):
    p = Panel("open", "test", "synthetic", 0, 0, x, np.arange(len(x)) * STEP)
    return p, choose(p)


def test_partition():
    p, d = panel(np.full(1200, 10.0))
    a = sample(p, d)
    b = scheduled(p, d.front)
    assert not set(a).intersection(b)
    assert np.array_equal(np.sort(np.r_[a, b]), np.arange(len(d.value)))


def test_gaps_do_not_create_crossings():
    x = np.r_[np.ones(18), np.nan, np.full(32, -1.0)]
    assert not crossings(x, np.arange(len(x))).any()
    x[18] = -1.0
    assert np.flatnonzero(crossings(x, np.arange(len(x)))).tolist() == list(
        range(10, 26)
    )


def test_unsupported_in_denominator():
    p, d = panel(np.full(150, 30.0))
    q = evaluate(p, d)
    row = q["zero"]["five"]
    assert row["n"] > row["supported"] and row["both"] == row["supported"]
    assert q["zero_split"]["large"]["n"] == row["n"]


def test_an_existing_alarm_gets_no_new_credit():
    x = np.ones(200) * 20.0
    x[110] = 200.0
    r = evaluate(*panel(x))
    assert r["tenfold"]["five"]["both_new"] < r["tenfold"]["five"]["both"]
