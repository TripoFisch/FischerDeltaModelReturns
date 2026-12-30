"""Independent direct stress calculations and clock checks."""

import numpy as np
import pytest
from ratio_bounds import assess, bound


def test_extrema_against_dense_grid():
    rng = np.random.default_rng(32)
    for _ in range(8):
        y = rng.uniform(0.5, 12.0, size=11)
        z = rng.uniform(0.0, 11.0, size=11)
        h = rng.uniform(0.1, 15.0)
        area = (0.25, 2.3)
        knots = np.linspace(*area, num=24001)[:, None]
        e = z - knots * y
        f = knots * (h - y)
        result = bound(z, y, h, area)
        for m, u in (("mae", abs(e) - abs(f)), ("mse", e**2 - f**2)):
            x = u.mean(axis=1)
            lo, hi = result[m]["range"]
            assert lo <= x.min() + 1.0e-10 and hi >= x.max() - 1.0e-10
            np.testing.assert_allclose([lo, hi], [x.min(), x.max()], atol=0.001)


def test_constant_breakpoints():
    y = np.ones(10)
    z = np.full(10, 1.5)
    assert bound(z, y, 1.5, (1.0, 2.0))["winner"] == "uncertain"
    assert bound(z, y, 1.0, (0.1, 1.4))["winner"] == "hold"
    assert bound(z, y, 3.0, (0.9, 1.1))["winner"] == "channel"
    assert bound(z, y, 1.0, (1.5, 1.5))["winner"] == "uncertain"
    with pytest.raises(ValueError):
        bound(z, y, 2.0, (1.0, 0.2))


def test_empty():
    assert assess(np.zeros(0), np.zeros(0), 1.0, {}) == {"count": 0}


def test_zero_optical_value():
    y = np.array([0.0, 3.0, 0.0])
    z = np.array([0.0, 0.0, 2.0])
    scores = assess(z, y, 1.0, {"central": (0.5, 2.0)})
    np.testing.assert_allclose(scores["nominal"]["channel"]["mae"], 5.0 / 3.0)
    np.testing.assert_allclose(scores["central"]["mae"]["range"], [0.0, 0.5])
