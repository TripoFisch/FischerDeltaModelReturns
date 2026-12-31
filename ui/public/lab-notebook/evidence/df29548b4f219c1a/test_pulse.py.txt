import numpy as np
from pulse import redistribute, widths


def test_limits():
    t = np.arange(9.)
    x = np.zeros(9)
    x[2] = 6.
    assert np.array_equal(redistribute(t, x, np.ones(9), x*2)[0], x)
    assert np.array_equal(redistribute(t, np.ones(9), x, x)[2], np.ones(9))
    for series in redistribute(t, x, x+10., x):
        np.testing.assert_allclose(series, x, atol=1.e-12)
    y = redistribute(t, x, np.roll(x, 4), x)[2]
    np.testing.assert_allclose(y, np.roll(x, 2))


def test_sparse():
    t = np.array([0., 1., 2., 3., 6., 12., 18., 24.])
    w = widths(t)
    r = np.random.default_rng(228)
    for _ in range(80):
        x, old, travel = r.exponential(size=(3, len(t)))
        for y in redistribute(t, x, old, travel):
            assert min(y) >= 0.
            np.testing.assert_allclose(w @ x, w @ y, rtol=1.e-12)
