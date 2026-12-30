"""Verify analytical coefficients, direction invariance and dry reset."""

import numpy as np
from oscillatory import MODES, Column, harmonic, roots


def test_finite_transfer_and_residue():
    r = roots(17)
    np.testing.assert_allclose(r * np.cos(r), np.sin(r), atol=5e-13)
    for y in (0.1, 1.0, 10.0, 50.0):
        x = 1j * y
        q = np.sqrt(x)
        exact = x * np.tanh(q) / (q - np.tanh(q))
        if y == 50.0:
            # Preserve the high-frequency failure. The repair lives in residue.py.
            assert abs(harmonic(x, 16) / exact - 1) > 4.0e-4
        else:
            np.testing.assert_allclose(harmonic(x, 16), exact, rtol=4.0e-4)
        assert abs(harmonic(x, 16) - exact) < abs(harmonic(x, 8) - exact)


def test_reversal_constant_limits_and_opposite_sign():
    u = np.array([0.5, -0.5, 0.0])
    s = np.array([1.0, 1.0, 0.0])
    h = np.array([8.0, 8.0, 0.0])
    for mode in MODES:
        col = Column(mode, u, s)
        np.testing.assert_allclose(col.stress(u, s, h, 300.0), s)
        for k in (0.4, -0.2, -1.0, 0.0, 0.0, 0.1):
            out = col.stress(u * k, s * k * k, h, 300.0)
            assert out[0] == out[1] and out[2] == 0.0
            assert min(out) >= 0.0
        np.testing.assert_array_equal(
            col.stress(u, np.zeros(3), h * 0.0, 300.0), np.zeros(3)
        )
        assert np.all(col.state == 0)


def test_slow_derivative_and_decay():
    u = np.array([0.3])
    s = np.array([0.65])
    h = np.array([10.0])
    for mode in ("mode", "slab8", "slab16", "eddy8", "eddy16"):
        col = Column(mode, u, s)
        x = u * 1.1
        high = col.stress(x, s * 1.21, h, 300.0)
        assert high[0] > s[0] * 1.21
        for _ in range(200):
            last = col.stress(x, s * 1.21, h, 300.0)
        np.testing.assert_allclose(last, s * 1.21, rtol=1e-10)
        long = Column(mode, u, s).stress(x, s * 1.21, h, 1.0e6)
        np.testing.assert_allclose(
            long, s * 1.21 + 1000 * h * (x - u) / 5e6, rtol=1e-10
        )
