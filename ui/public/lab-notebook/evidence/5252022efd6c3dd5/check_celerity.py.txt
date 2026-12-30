import numpy as np
import pytest
from distance_clock import Missing, advance, speeds
from ledger_cases import transit


def test_unit_clock_recreates_fixed_route():
    x = 10.0 + np.sin(np.arange(230) * 0.11)
    for lag in (4.0, 7.2, 61.5):
        q, s = advance(x, np.ones(len(x)), lag)
        h, z = transit(x, lag)
        assert np.allclose(q, h, equal_nan=True) and np.allclose(s, z, equal_nan=True)


def test_variable_clock_positive_and_conservative():
    x = 10.0 + 9 * np.sin(np.arange(350) * 0.04)
    v = speeds(x, x[:100], "variable")
    q, s = advance(x, v, 23.7)
    known = np.isfinite(q)
    assert np.allclose((x - q)[known], np.diff(s)[known])
    assert np.nanmin(s) >= 0 and np.nanmin(q) >= 0


def test_equal_depth_and_sign_checks():
    q = np.ones(120)
    assert np.all(speeds(q, q, "variable") == 1.0)
    with pytest.raises(Missing):
        advance(-q, q, 8.0)
    with pytest.raises(ValueError):
        advance(q, -q, 8.0)
