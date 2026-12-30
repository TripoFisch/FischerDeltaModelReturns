import numpy as np
import pytest
from measure import capacity, marginal


def test_ordered_means():
    x = np.array([10, 11, 12, 13, 13, 14, 15, 16, 14.75, 15.25])
    out = marginal(x[:, None])
    for i, v in zip(
        ("home", "adjacent", "far", "nonadditivity", "up_port", "down_port"),
        (1, 2, 3, 0, 0.75, 1.25),
        strict=True,
    ):
        np.testing.assert_allclose(out[i], v)
    x[7] += 3
    out = marginal(x[:, None])
    np.testing.assert_allclose(out["home"], 2)
    np.testing.assert_allclose(out["nonadditivity"], 3)
    with pytest.raises(ValueError):
        marginal(x[:-1])


def test_finite_supply():
    trace = np.ones((4, 5))
    values = trace.copy()
    values[3, 0] = 3
    values[:3, 2] = 0
    values[0, 3:5] = -1.0
    out = capacity(trace, values, np.ones(4, dtype=bool))
    assert out["missed_fraction"] == 1 / 3 and out["limited_steps"] == 1
    assert out["up_m3"] == [900.0, 300.0]
    assert out["down_m3"] == [300.0, 900.0]
    assert capacity(trace, values, np.zeros(4, dtype=bool)) == {"steps": 0}
