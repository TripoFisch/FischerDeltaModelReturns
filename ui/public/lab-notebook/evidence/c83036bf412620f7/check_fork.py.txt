"""Exact and adversarial mechanics tests, with no field tuning."""

from unittest import TestCase, main

import numpy as np
from circuit import Response, alternatives, impedance, parallel
from components import OMEGA
from extract import finite_drag
from feasible import inverse_response
from paths import route
from ports import drive, ports


def network():
    """A synthetic branch and receiving river with one fixed-stage outlet."""
    return Response(
        {
            "codes": np.array([172, 173, 25, 26, 27, 30]),
            "q0": np.asarray(24 - 17j),
            "start": np.array([1, 0, 3, 2, 5, 2]),
            "end": np.array([2, 1, 2, 4, 2, 6]),
            "length": np.full(6, 1000.0),
            "area": np.full(6, 300.0),
            "width": np.full(6, 80.0),
            "perimeter": np.full(6, 88.0),
            "n": np.full(6, 0.035),
            "abs_flow": np.full(6, 35.0),
            "boundary": np.array([False] * 6 + [True]),
        }
    )


def geometry():
    return {
        "approach": {"length_m": 400, "width_m": 80, "area_m2": 300},
        "east": {"length_m": 600, "width_m": 30, "area_m2": 100},
        "west": {"length_m": 700, "width_m": 50, "area_m2": 200},
    }


class Diagnostics(TestCase):
    def test_equal_radius_split(self):
        z = impedance(1000, 320.0, 3.2, 0.035, 75.0)
        east = impedance(1000, 160.0, 3.2, 0.035, 37.5)
        self.assertAlmostEqual(parallel(east, east), z)
        self.assertGreater(impedance(1000, 320.0, 3.2, 0.035, 75.0, 1).real, z.real)

    def test_null_response(self):
        model = network()
        q, h = model.apply(model.z0, "network")
        np.testing.assert_array_equal(q, 0)
        np.testing.assert_array_equal(h, 0)
        self.assertGreater(model.load.real, 0)
        self.assertLess(model.residual, 1e-10)

    def test_scaled_volume_and_surface(self):
        m = network()
        data = geometry()
        z, info = alternatives(m.site, data, 0.035, 0, "fork")
        self.assertGreater(z.real, 0)
        for what in ("active_volume_fraction", "active_area_fraction"):
            self.assertAlmostEqual(info[what], 1)
        self.assertAlmostEqual(
            complex(*info["east_fraction"]) + complex(*info["west_fraction"]), 1
        )
        with self.assertRaises(ValueError):
            alternatives(m.site, data, 0.035, 0, "immobile")

    def test_head_and_junction(self):
        m = network()
        new = 1.4 * m.z0
        q, h = m.apply(new, "network")
        self.assertAlmostEqual((m.q0 + q[0]) * new, m.z0 * m.q0 + h[1] - h[2])
        free = (m.B @ q + 1j * OMEGA * m.c * h)[m.free]
        np.testing.assert_allclose(free, 0, atol=1e-10)

    def test_spread_outlets(self):
        m = network()
        new, details = alternatives(m.site, geometry(), 0.035, 0, "fork")
        expected = m.apply(new, "network")
        actual, _ = drive(m, details, ports(m, 5, 0.32, True), 0.0)
        np.testing.assert_allclose(actual[0], expected[0], atol=1e-10)
        np.testing.assert_allclose(actual[1], expected[1], atol=1e-10)
        _, result = drive(m, details, ports(m, 5, 0.32), 0.001 + 0.002j)
        self.assertLess(result["max_balance_m3s"], 1e-10)

    def test_quadratic_force(self):
        # The fundamental of cos(t)*|cos(t)| has amplitude 8/(3*pi).
        q = 2 * np.cos(OMEGA * 900 * np.arange(745))
        drag, fallback = finite_drag(np.column_stack((q, np.ones(len(q)) * 3)))
        self.assertAlmostEqual(2 * drag[0], 2 * 8 / (3 * np.pi), places=5)
        self.assertFalse(fallback[0])
        self.assertTrue(fallback[1])

    def test_inverse_known_impedance_and_gaps(self):
        m = network()
        base = np.arange(1000)
        wave = np.exp(1j * OMEGA * 900 * base)
        original = np.real(m.q0 * wave)
        q, h = m.apply(1.7 * m.z0, "network")
        dq, _ = m.station(q, h, 0, 0.3)
        test = original + np.real(dq * wave)
        test[::7] = np.nan
        bound = inverse_response(m, original, test, 0.3)
        self.assertAlmostEqual(bound["resistance_ratio"], 1.7)
        self.assertAlmostEqual(bound["reactance_ratio"], 1.7)

    def test_no_dry_corner(self):
        wet = np.eye(4, dtype=bool)
        with self.assertRaises(ValueError):
            route(wet, np.ones_like(wet, float), (0, 0), (3, 3))


if __name__ == "__main__":
    main()
