"""Invariance checks for the return and routing models."""

import numpy as np

from of_fetch import save
from of_models import MODES, ROUTES, catalog, divide, evolve, invert, mix, model, route


def test():
    x = np.arange(4.0) + 10
    a = np.array([0.0, 1, 8, 0])
    b = np.array([3.0, 10, 2, 20.0])
    y = x + 5
    t = mix(x, y, a, b)
    recovered = invert(t, x, a, b)
    np.testing.assert_allclose(recovered, y)
    assert np.isnan(invert(t, x, b, a)[[0, 1, 3]]).all()
    q = np.array([1.0, 0.0, 18.0, 30.0])
    for key in MODES:
        low, ret = divide(q, a, b, key)
        idx = q > 0
        assert np.isnan(low[~idx]).all() and np.isnan(ret[~idx]).all()
        np.testing.assert_allclose((low + ret)[idx], q[idx])
        assert np.all(low[idx] >= 0) and np.all(ret[idx] >= 0)
    np.testing.assert_allclose(evolve(x, x, x, 1.0, 0.5), x)
    np.testing.assert_allclose(
        evolve(x, y, y, 1.0, 0.0), x + (1 - np.exp(-1)) * (y - x)
    )
    # Start at a steady heat balance and verify that all 30 methods preserve it.
    z = np.full(2, 12.0)
    f = {
        "ORF25": z,
        "TFB20": z,
        "ORF20": z,
        "TAB272": z,
        "TAB15": z * 1e6,
        "FRA": z,
        "FTA": z,
        "riffle": np.full((2, 14), 12.0),
        "air": np.full((2, 15), 12.0),
        "total": np.full((2, 14), 36.0),
        "branch": np.full((2, 3, 14), 12.0),
    }
    for _, args in catalog():
        delta, mask = model(f, *args)
        assert np.all(mask)
        np.testing.assert_allclose(delta, 0.0, atol=1e-12)
        for r in ROUTES:
            np.testing.assert_allclose(route(f, delta, r), 12.0)
        d, m = model(f | {"TAB272": np.zeros(2)}, *args)
        assert not np.any(m) and not np.any(d)
    save(
        "synthetic",
        {
            "inverse": "recovered",
            "zero_flow": "missing",
            "flow_closure": len(MODES),
            "equilibrium_and_no_return": len(list(catalog())),
            "routes": len(ROUTES),
            "heat_step": "exact",
        },
    )


if __name__ == "__main__":
    test()
