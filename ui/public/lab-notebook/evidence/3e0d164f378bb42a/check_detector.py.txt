import numpy as np
import pytest
from detector import compare, curve, inverse, monotone


def test_invert():
    q = np.array([0.0, 1.0, 5.0, 6.0])
    np.testing.assert_allclose(inverse((0.8, 0.3), np.power(q, 0.8) * 10**0.3), q)
    with pytest.raises(ValueError):
        inverse((-0.2, 0.3), q)


def test_pool_ties():
    a, b = monotone(
        np.array([1, 1, 3, 4, 2, 5]), np.array([4.0, 5.0, 1.0, 8.0, 3.0, 7.0])
    )
    np.testing.assert_array_equal(a, [1, 2, 3, 4, 5])
    np.testing.assert_allclose(b, [3.25, 3.25, 3.25, 7.5, 7.5])


def test_robust_and_bounded():
    x = np.arange(1, 13, dtype=float)
    y = 2 * x**0.6
    for name in ("isotonic", "slope"):
        assert np.isclose(curve(name, x, y, 7.0, (1.0, 0.0))[0], y[6])
        assert curve(name, x, y, 14.0, (1.0, 0.0))[1] == "outside"
        assert curve(name, x, -y + 10, 3.0, (1.0, 0.0))[1] != "used"
        assert curve(name, x[:6], y[:6], 4.0, (1.0, 0.0))[1] == "short"


def test_one_large_credit():
    b = np.array([1.0, 1.0, 100.0])
    x = np.array([2.0, 2.0, 1.0])
    z = compare(b, x)
    assert z["better"] and not z["stable"]
