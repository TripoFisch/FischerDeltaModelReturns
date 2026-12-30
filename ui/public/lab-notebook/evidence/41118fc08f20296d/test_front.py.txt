import numpy as np
from front import curves, changes, ranked


def test_tied_quantiles_and_plateaus():
    a = np.arange(10.0)
    z = ranked(a, 2 * a, np.array([1, 1, 5, 5, 7.0]))
    assert z[0] == z[1] < z[2] == z[3] < z[4]
    assert abs(z.mean()) < 1.0e-8
    np.testing.assert_allclose(ranked(a, 2 * a, np.ones(5)), 0.0)


def test_short_block_and_constant_curve():
    y = np.full((100, 2), 20.0)
    flow = np.full((201, 2), 10.0)
    y[:26, 1] = np.nan
    out, clipping, drift = curves(y, flow)
    assert drift < 1.0e-10 and not any(clipping.values())
    for name in ["amount", "slope", "rank"]:
        np.testing.assert_allclose(out[name], out["uniform"])
        np.testing.assert_allclose(out[name][:, 1], 10.0)
    assert out["uniform"][0, 0] > 19.9


def test_weighted_increments_precede_relaxation_and_clipping():
    raw = np.arange(150.0)[:, None]
    history = np.zeros((100, 1))
    d, _ = changes(history, raw)
    for offset in d.values():
        assert abs(offset[:100].mean() + 49.5) < 1.0e-10
        assert abs(offset[100:].mean() + 49.5) < 1.0e-10
    result, clip, _ = curves(history, raw)
    assert clip["amount"] > 0 and all(x.min() >= 0 for x in result.values())
