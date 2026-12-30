import numpy as np
from peak_clock import crest


def rise(t):
    return np.repeat(500.0 - 0.5 * (np.array([-21, -15, -9, -3]) - t) ** 2, 24)


def test_time_and_weight():
    w, t = crest(rise(4.0), 16.0)
    assert np.isclose(t, 4.0) and np.isclose(w, 0.75)
    assert crest(rise(-1.0), 16.0)[0] == 1.0


def test_missing_and_not_approaching():
    assert crest(rise(10.0), 5.0)[0] == 0.0
    q = rise(4.0)
    q[5:15] = np.nan
    assert crest(q, 16.0)[0] == 0.0
    assert crest(-rise(4.0), 16.0)[0] == 0.0
    assert crest(np.ones(96), 12.0)[0] == 0.0


def test_linear_and_small_rises():
    assert crest(np.arange(96.0), 16.0)[0] == 0.0
    assert crest(10000.0 + rise(0.0), 16.0)[0] == 0.0
