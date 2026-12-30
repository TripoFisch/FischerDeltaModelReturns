"""Synthetic checks for study-side boundary and inland accounting."""

import numpy as np
import pytest
from benicia import support
from propagate import decompose
from weighted import LOWER_SHARE, pair_flux


def test_float32_flow_does_not_break_weighted_budgets():
    rng = np.random.default_rng(1219)
    q = rng.normal(0, 10, 814).astype("f4")
    q[300:600] = -1.0
    a = rng.uniform(1.0, 20.0, len(q))
    b = rng.uniform(2.0, 25.0, len(q))
    components = decompose(a, b, q)
    for start in range(0, len(q), 300):
        ix = slice(start, start + 300)
        w = np.maximum(q[ix], 0.0).astype(float)
        for k, x in components.items():
            if w.sum() > 0:
                np.testing.assert_allclose(
                    x[ix] @ w, (a if k == "timing" else b)[ix] @ w, rtol=1e-12
                )
            else:
                np.testing.assert_array_equal(x[ix], a[ix])


def test_clock_eligibility():
    t = np.arange(-7 * 86400, 1, 900)
    assert support(t[:-24], 0)["eligible"]
    assert not support(t[:-25], 0)["eligible"]
    assert not support(np.array([], dtype=int), 0)["eligible"]
    with pytest.raises(ValueError):
        support(np.r_[t, 900], 0)
    with pytest.raises(ValueError):
        support(np.r_[t, 0], 0)


def test_depth_profiles():
    a = np.full(4, 5.0)
    values = np.array([[1.0, 2.0], [10.0, 2.0], [3.0, 3.0], [5.0, 10.0]])
    out = pair_flux(a, values, np.array([1.0, 1.0, 1.0, -1.0]))
    for mode, x in out.items():
        w = LOWER_SHARE[mode]
        np.testing.assert_allclose(x, [1 + w, 10 - 8 * w, 3.0, 5.0])
    with pytest.raises(ValueError):
        pair_flux(a, -values, np.ones(4))
