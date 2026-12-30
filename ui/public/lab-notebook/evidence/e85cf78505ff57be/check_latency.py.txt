"""Issue-time, missingness and tide checks."""

import numpy as np
import pytest
from latency import timed
from predict import signals


def trial():
    clock = np.arange(200) * 2 * np.pi / 49.7
    x = np.column_stack((np.sin(clock), np.cos(clock)))
    y = 20 + 3 * x[:, 0] - 2 * x[:, 1]
    return x, y


def test_delay_disables_the_fixed_split_only():
    x, y = trial()
    assert timed(y[:100], x, 24, "fixed", "hold")[1] == "history"
    for early in ("clock", "count"):
        for baseline in ("hold", "median"):
            z, reason = timed(y[:100], x, 24, early, baseline)
            assert reason == "active"
            np.testing.assert_allclose(z, y[100:])
            altered = y[:100].copy()
            altered[76:] = np.nan
            np.testing.assert_array_equal(timed(altered, x, 24, early, baseline)[0], z)


def test_sparse_and_constant_input():
    x, y = trial()
    y[:10] = np.nan
    assert timed(y[:100], x, 24, "clock", "median")[1] == "history"
    assert timed(y[:100], x, 24, "count", "median")[1] == "active"
    for m in ("fixed", "clock", "count"):
        assert timed(np.ones(100), x, 8, m, "hold")[1] != "active"
        with pytest.raises(ValueError):
            timed(np.full(100, np.nan), x, 0, m, "hold")
        y[:30] = np.nan
        assert timed(y[:100], x, 24, m, "hold")[1] == "history"


def test_coordinate_history_has_no_future_dependency():
    u = np.sin(np.arange(250) * 0.04)
    h = np.full(len(u), 6.0)
    ref = signals(u, h)
    u[100:] += 17.0
    h[100:] -= 4.0
    for k, x in signals(u, h).items():
        np.testing.assert_array_equal(x[:100], ref[k][:100])
    with pytest.raises(ValueError):
        signals(u, h * 0)
