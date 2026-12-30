import numpy as np
import pytest
from actual_hold import (
    ORIGIN,
    SITES,
    START,
    STEP,
    Anchor,
    N,
    Sealed,
    apply,
    fallback,
    issues,
    sources,
    verifying,
)


def test_operating_clock_isolation():
    t = issues()["11-19"]
    pre = np.arange(ORIGIN - 3, dtype=float)
    a = fallback(sources()[SITES["vernalis"]], t, pre)
    assert a.time == ORIGIN - 4 and a.held == pre[-1]
    b = fallback(sources()[SITES["freeport"]], t, pre)
    assert b.time == ORIGIN - 4 - 49 and np.isclose(b.held, np.mean(pre[-100:]))
    store = Sealed(t, "example", pre)
    with pytest.raises(ValueError):
        store.values("usgs", "example", "discharge", t, store.end + 2, True)


def test_target_is_all_future():
    obs = np.arange(N, dtype=float)
    m = verifying(obs, 100)
    assert np.isfinite(m).sum() == N - START - 99
    assert np.isnan(m[:50]).all()
    assert np.isclose(m[50], np.mean(obs[START : START + 100]))
    obs[:START] = 1.0e6
    assert np.array_equal(m, verifying(obs, 100), equal_nan=True)
    obs[START + 150] = np.nan
    assert np.isnan(verifying(obs, 100)[150:250]).sum() >= 50


def test_mean_and_instantaneous_balance():
    for width in (1, 100):
        a = Anchor(106.0, ORIGIN - 50, width, "test")
        u = np.full(N, 75.0)
        q, b = apply(a, u, u, np.zeros(N + 1))
        assert np.allclose(q[np.isfinite(q)], 106.0)
        assert b["closure"] < 1.0e-10
        assert np.isclose(b["delivered"], 106.0 * STEP * b["quarters"] * 1.0e-6)
