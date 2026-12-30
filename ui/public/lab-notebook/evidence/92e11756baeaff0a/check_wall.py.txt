"""Analytic and physical checks on the current profile and wall response."""

import numpy as np
import pytest
import wall
from response import MODES, Response, exact, expansion, moments, transfer


def test_constant_layer_steady_and_positive_resistance():
    for B in wall.VISC.values():
        s, w = expansion(B, 8)
        assert min(w) > 0 and min(s) > 0
        np.testing.assert_allclose(((w / s).sum(), (w / s**2).sum()), moments(B))
        np.testing.assert_allclose(wall.lower(B, 8, 0.5, 1.0e14), 1 - 1 / (8 * B))
        for y in (0.1, 1.0, 10.0, 50.0):
            x = 1j * y
            np.testing.assert_allclose(transfer(B, 8, x), exact(B, x), rtol=0.0004)


def test_phase_reconstruction_with_gaps():
    t = np.arange(1344) * 15
    a = np.exp(2j * np.pi * t / 745)
    example = np.array([0.9 + 0.2j, 1.1 - 0.2j])
    pair = (a[:, None] * example).real
    pair[::10] = np.nan
    np.testing.assert_allclose(wall.harmonics(pair)[0], example)
    pair[::2] = np.nan
    with pytest.raises(ValueError):
        wall.harmonics(pair)


def test_signed_symmetric_response_and_reset():
    u = np.array([0.3, -0.3, 0.0])
    stress = np.array([0.4, 0.4, 0.0])
    h = np.array([10.0, 10.0, 0.0])
    for mode in MODES:
        trial = Response(mode, u, stress)
        np.testing.assert_allclose(trial.stress(u, stress, h, 300.0), stress)
        high = trial.stress(2 * u, stress * 4, h, 300.0)
        assert high[0] == high[1] > 1.6
        for scale in (0.2, -0.6, 0.0, 0.0, 0.2):
            out = trial.stress(scale * u, stress * scale**2, h, 300.0)
            assert out[0] == out[1] and out[2] == 0.0
        trial.stress(0 * u, stress * 0, h * 0, 300.0)
        assert not trial.state.any()
