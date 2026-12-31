import numpy as np
import pytest
from flow_memory import H, estimate, means, predict, train


def test_integrals_and_spacing():
    t = np.array([0, 6, 12, 18, 24, 25])
    np.testing.assert_allclose(means(t, t - 12.5), 0, atol=1.0e-12)
    np.testing.assert_allclose(means(t, t - 12.5, True), 6.25)
    with pytest.raises(ValueError):
        means(np.array([0, 2, 25]), np.array([1, 2, 3]))


def test_known_delay():
    x = np.arange(1.0, 22.0)
    records = {i: (x[i], 30 - 3 * np.log(x[i + 1])) for i in range(20)}
    assert estimate(records, 1) == pytest.approx(-3)
    assert estimate({i: (1.0, float(i)) for i in range(20)}, 0) is None


def test_unsupported_flow_and_direction():
    t = np.arange(-600, 1) * H
    q = 2.0 + (t / H + 600) / 100
    c = 40.0 - 10.0 * np.log(q)
    assert train(t, np.zeros(len(q)), t, c, 0) == ({}, 0)
    assert train(t, (-1.0) ** np.arange(len(t)), t, c, 0) == ({}, 0)
    with pytest.raises(ValueError):
        train(t, q, t + 1, c, 0)
    h = np.arange(0, 115, 3)
    b = np.ones(len(h)) * 35
    for direction in [-1, 1]:
        r, d = predict(
            t, q * direction, t, c, 0, 2 * H, h * H, (4.0 + h / 50) * direction, b
        )
        assert d["direction"] == direction
        assert np.array_equal(r["load"][h <= 26], b[h <= 26])
        assert r["response"][-1] < 35 and r["load"][-1] < 35
        r, d = predict(
            t, q * direction, t, c, 0, 2 * H, h * H, -(4.0 + h / 50) * direction, b
        )
        assert not d["support"] and np.array_equal(r["load"], b)
