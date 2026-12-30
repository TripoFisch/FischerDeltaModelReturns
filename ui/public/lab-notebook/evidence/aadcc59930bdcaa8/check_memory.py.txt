"""Array checks need no private replays."""

import numpy as np
from memory import MODES, advance


def test_equilibrium_dry_and_slack():
    h = np.array([0.0, 1.0, 2.0, 3.0, 4.0])
    for mode in MODES[1:]:
        x = np.array([1.0, 0.0, 1e-12, 1e-4, 1e6])
        np.testing.assert_allclose(advance(mode, x, x, h, 300), np.where(h > 0, x, 0))
        relaxed = advance(mode, x, np.zeros_like(h), h, 300)
        assert np.all((relaxed >= 0) & (relaxed <= x))
        assert 0 < relaxed[3] < x[3] and relaxed[0] == 0


def test_reversal_cancels_signed_velocity_only():
    h = np.array([5.0])
    v = np.array([0.01])
    speed = advance("signed", v, -v, h, 300)
    assert 0 < speed[0] < v[0]
    for mode in ("stress", "cascade"):
        np.testing.assert_allclose(advance(mode, v**2, v**2, h, 300), v**2)


def test_refinement_during_slack():
    # dE/dt = -0.4 E^(3/2)/H has a closed solution at zero forcing.
    h, u = np.array([4.0]), np.array([0.02])
    exact = (u / (1 + 0.2 * u * 300 / h)) ** 2
    errors = []
    for count in (1, 2, 4, 8, 16, 32, 64):
        y = u**2
        for _ in range(count):
            y = advance("cascade", y, np.zeros_like(y), h, 300 / count)
        errors.append(float(abs(y / exact - 1)[0]))
    assert errors[-2] >= 0.001  # Original 32-step check failed.
    assert np.all(np.diff(errors) < 0) and errors[-1] < 0.001


def test_monotonic_forcing():
    rng = np.random.default_rng(1226)
    h = rng.uniform(1e-6, 50, 100)
    for mode in MODES[1:]:
        a, b = rng.uniform(-0.1 if mode == "signed" else 0, 0.1, (2, len(h)))
        y = advance(mode, a, b, h, 300.0)
        assert np.all(y >= np.minimum(a, b)) and np.all(y <= np.maximum(a, b))


def test_midpoint_slack():
    from refine import slack

    errors = slack()
    assert abs(errors["mid8"]) < abs(errors["mid4"]) < 0.001 < abs(errors["mid1"])


def test_midpoint_constant_and_shallows():
    from refine import REFINE, midpoint

    x = np.array([0.0, 1.0e-4, 1.0e-4])
    h = np.array([4.0, 0.0, 2.0])
    for mode in REFINE:
        np.testing.assert_allclose(midpoint(mode, x, x, h, 300), [0.0, 0.0, 1.0e-4])
