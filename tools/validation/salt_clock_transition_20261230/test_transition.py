import numpy as np
import pytest
from clock_transition import CYCLE, fractions, jump, ramp


def test_taper():
    a = ramp(301)
    assert 0 < a[0] < 0.001 and 0.49 < a[49] < 0.51
    assert a[98] < 1 and a[99] == 1 and np.all(np.diff(a) >= 0)


@pytest.mark.parametrize("v", [-2.0, 0.0, 0.4, 1.0, 2.0])
def test_estimate(v):
    t = np.arange(280.0)
    raw = 700 + 80 * np.cos(4 * np.pi * t / CYCLE)
    change = np.roll(raw, 4) - raw
    local = raw + 50 + v * change
    np.testing.assert_allclose(
        fractions(raw, local, change), np.clip(v, 0.0, 1.0), atol=1.0e-12
    )


def test_support():
    a = np.arange(220.0)
    b = a.copy()
    b[0] = np.nan
    f = fractions(0 * a, b, a)
    assert f[49] == 0 and f[50] == 1
    assert np.all(fractions(a, a + 1, np.ones_like(a)) == 0)


def test_issue():
    data = {
        k: np.array([[5.0, 7.0, 3.0]])
        for k in ("continuous", "midpoint", "half", "stationary", "taper", "moving")
    }
    data["station"] = np.array([[3.0, np.nan, 1.0]])
    r = jump(data, np.array([5.0, 4.0, np.nan]))
    assert r["continuous"] == [1.0]
