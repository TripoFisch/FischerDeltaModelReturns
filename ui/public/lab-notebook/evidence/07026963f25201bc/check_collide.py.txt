"""Concentration, shear, and exposure checks independent of the archive."""

import numpy as np
from collide import HIGH, LOW, MODES, settling


def call(mode, c, shear=0.13, depth=3.0, speed=1.0):
    c = np.array(c, dtype=float)
    return settling(
        mode,
        c,
        np.full_like(c, shear),
        np.full_like(c, depth),
        0.13,
        0.00025,
        np.full_like(c, speed),
    )


def test_bounds_zero_and_dry():
    for name in MODES:
        values = call(name, [0, 1, 100, 1000, 10000])
        assert np.all(values >= LOW - 1e-16) and np.all(values <= HIGH + 1e-16)
        assert np.all(np.diff(values) >= 0)
    for name in MODES[2:]:
        for v in (
            call(name, [1], depth=0.0),
            call(name, [0]),
            call(name, [1], shear=0.0),
        ):
            np.testing.assert_array_equal(v, [LOW])


def test_breakup_and_direction():
    # At the erosion threshold half the additional speed survives.
    c = [1.0, 10.0, 50.0]
    np.testing.assert_allclose(
        call("breakup", c) - LOW, (call("encounter", c) - LOW) / 2
    )
    np.testing.assert_array_equal(
        call("straining", c, speed=-1.0), call("straining", c)
    )


def test_explicit_collision_kernel():
    rho, concentration, depth, ws, stress = 2650.0, 0.010, 3.0, 0.00025, 0.13
    gradient = np.sqrt((stress / 1000.0) ** 1.5 / (0.4 * depth * 1.3e-6))
    for r in (10e-6, 100e-6):
        count = concentration / (rho * 4 / 3 * np.pi * r**3)
        n = 4 / 3 * gradient * (2 * r) ** 3 * count * depth / ws
        expected = LOW + (HIGH - LOW) * (1 - np.exp(-n))
        np.testing.assert_allclose(call("encounter", [10]), [expected])
