import numpy as np
from shifted_hours import WINDOWS, active


def test_turning_fit_all_clocks():
    for w in WINDOWS:
        x = np.arange(-3.5, 0.5) * w / 4.0
        y = np.repeat(1000.0 - 0.5 * (x - 2.0) ** 2, w)
        assert active(y, w, 8.0) and not active(y, w, 1.0)


def test_insufficient_observations():
    x = np.arange(-3.5, 0.5) * 6.0
    q = np.repeat(500.0 - (x - 1.0) ** 2, 24)
    q[:6] = np.nan
    assert active(q, 24, 6.0)
    q[6] = np.nan
    assert not active(q, 24, 6.0)


def test_no_rising_front():
    assert not active(np.ones(200), 48, 9.0)
    assert not active(np.arange(240.0)[::-1], 24, 10.0)
