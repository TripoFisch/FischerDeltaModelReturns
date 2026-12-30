import numpy as np
import pytest
from throughflow import signs, steps, trace


def test_forward_and_reverse():
    x = np.zeros((3, 3))
    x[:, 2] = 1
    v = np.ones(3)
    for q, j in ((1.0, 0), (-1.0, 1)):
        z, m, err = steps(x, v, v, v * q, v * q, q, q, 0.5)
        assert z[:, j].sum() == 0.5 and m == 1 and err < 1e-12
        unknown = steps(x, v, v, v * q, v * q, 0, 0, 0.5)[0]
        np.testing.assert_array_equal(unknown, x)
    state = steps(x, v, v, v * 0, v * 0, 3.0, 4.0, 18.0)[0]
    np.testing.assert_array_equal(state, x)
    with pytest.raises(ValueError):
        steps(x, v, v * 0, v, v, 1, 1, 300.0)


def test_mixture_and_gap():
    q = np.ones((20, 5, 2))
    v = np.full((20, 3), 300.0)
    n = np.full(3, 2)
    out, report = trace(q, v, n, 0.5)
    assert report["most_substeps"] == 3 and out[-1, 0] > 0.999
    np.testing.assert_allclose(out.sum(axis=1), 1)
    labels = np.r_[4 * np.ones(12), np.zeros(12)]
    u = np.r_[-np.ones(12), np.ones(12)]
    u[0] = np.nan
    assert signs(labels, u, np.ones(24, dtype=bool))["all"]["negative"]["n"] == 11
