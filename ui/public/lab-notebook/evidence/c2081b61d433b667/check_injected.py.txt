import numpy as np
from challenge_point import changed, clean_check, scheduled
from frontier import STEP, Panel
from injected_cases import assess
from warning_clock import choose


def panel(x, delay=0):
    return Panel("test", "synthetic", "demo", 0, 0, x, np.arange(len(x)) * STEP + delay)


def test_held_frame_does_not_mutate():
    x = np.full(1100, 4.0)
    p = panel(x, STEP)
    d = choose(p)
    a = x.copy()
    assert scheduled(p, d.front).tolist() == [95, 287, 671, 959]
    q = assess(p, d)
    assert q["ordinary"]["relative"]["warnings"] == 0
    assert q["injection"]["zero"]["nonzero"]["relative"]["caught"] == 4
    assert q["injection"]["zero"]["five"]["n"] == 0
    assert np.array_equal(a, p.x)


def test_zero_and_absent():
    x = np.zeros(1100)
    p = panel(x, 6 * 3600)
    assert not len(scheduled(p, choose(p).front))
    p = panel(x)
    q = assess(p, choose(p))
    assert q["available"] == 4 and q["zero"] == 4
    assert q["injection"]["tenfold"]["nonzero"]["n"] == 0


def test_context_required():
    x = np.full(1100, 20.0)
    x[:96] = np.nan
    p = panel(x)
    d = choose(p)
    assert not changed(d, 10 * d.value)["relative"][0]
    assert changed(d, 10 * d.value)["relative"][1:].sum() > 900


def test_existing_alert_overlap():
    x = np.full(1100, 20.0)
    x[96] = 200.0
    p = panel(x)
    d = choose(p)
    assert clean_check(d)["envelope"].sum() == 1
    row = assess(p, d)["injection"]["tenfold"]["five"]["envelope"]
    assert row["already"] == 1 and row["new"] == 3
