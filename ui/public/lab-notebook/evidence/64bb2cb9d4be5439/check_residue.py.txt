"""Test arbitrary frequency transfer and preserve the earlier sixteen-mode failure."""

import numpy as np
import oscillatory as orig
import residue as fixed


def test_original_shortfall_preserved_and_corrected():
    x = 50j
    t = np.sqrt(x)
    exact = x * np.tanh(t) / (t - np.tanh(t))
    original = abs(orig.harmonic(x, 16) / exact - 1)
    assert original > 4.0e-4
    for y in (0.1, 1.0, 10.0, 50.0):
        x = 1j * y
        q = np.sqrt(x)
        exact = x * np.tanh(q) / (q - np.tanh(q))
        err = []
        for n in (4, 8, 16):
            rates, w = fixed.remainder(n)
            assert w > 0 and rates[-1] > orig.roots(n + 1)[-1] ** 2
            err.append(abs(fixed.harmonic(x, n) / exact - 1))
        assert err[-1] <= 4.0e-4
        assert err[-1] < err[1] < err[0]


def test_sign_and_dry_reset():
    u = np.array([0.4, -0.4, 0.0])
    h = np.array([2.0, 2.0, 0.0])
    stress = np.array([0.4, 0.4, 0.0])
    for mode in fixed.MODES:
        col = fixed.Bounded(mode, u, stress)
        np.testing.assert_allclose(col.stress(u, stress, h, 300.0), stress)
        for scale in (0.8, -0.3, -0.7, 0.0, 0.0, 0.05):
            value = col.stress(u * scale, stress * scale**2, h, 300.0)
            assert value[0] == value[1] and value[2] == 0
        col.stress(u * 0, stress * 0, h * 0, 300.0)
        assert np.max(abs(col.state)) == 0.0


def test_slow_limit_and_memory():
    u = np.array([0.4])
    h = np.array([12.0])
    stress = np.array([1.0])
    for mode in fixed.MODES:
        final = stress * 1.21
        col = fixed.Bounded(mode, u, stress)
        out = col.stress(u * 1.1, final, h, 1.0e6)
        np.testing.assert_allclose(
            out, final + 1000 * h * (0.1 * u) / (5.0e6), rtol=1.0e-10
        )
        still = col.stress(u * 1.1, final, h, 300.0)
        assert still[0] >= final[0]
