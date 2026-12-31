"""Small analytic columns and consistent pressure checks."""

import unittest
from types import SimpleNamespace

import numpy as np
from delivery import NAMES, layers, march
from penetration import (
    WATER_RHO_CP,
    deposit,
    derivative,
    feedback,
    profile,
    scales,
    thermal,
)


def simple(density=(1000.0, 1010.0), wind=0.0, depth=2.0):
    return scales(
        np.array(density)[:, None],
        np.ones(len(density)) / len(density),
        np.array([depth]),
        np.array([wind]),
    )


class Column(unittest.TestCase):
    def test_calm_stable_has_no_penetration(self):
        c = simple()
        for p in deposit(c, 43200.0):
            np.testing.assert_array_equal(p[:, 0], [1.0, 0.0])

    def test_equal_density_and_overturn(self):
        for pair in ((1000.0, 1000.0), (1020.0, 1000.0)):
            c = simple(pair)
            for p in deposit(c, 100.0):
                np.testing.assert_allclose(p[:, 0], [0.5, 0.5])

    def test_half_work(self):
        c = simple(wind=8.0)
        self.assertAlmostEqual(float(c.barrier[-1, 0]), 9.81 * 5.0)
        t = float(c.barrier[-1, 0] / (2 * c.power[0]))
        _, e = deposit(c, t)
        np.testing.assert_allclose(e[:, 0], [0.75, 0.25])
        _, e = deposit(c, t * 3.0)
        np.testing.assert_allclose(e[:, 0], [0.5, 0.5])

    def test_thicker_column_slows_penetration(self):
        c = simple(wind=4.0, depth=1.0)
        d = simple(wind=4.0, depth=10.0)
        for left, right in zip(deposit(c, 1800.0), deposit(d, 1800.0)):
            self.assertLess(float(left[0, 0]), float(right[0, 0]))

    def test_partial_columns_ordered(self):
        rho = np.array([[1000.0, 1010.0], [1001.0, 1008.0], [1009.0, 1012.0], [1010.0, 1010.0]])
        sigma = np.array([0.15, 0.25, 0.35, 0.25])
        depth = np.array([4.0, 8.0])
        c = scales(rho, sigma, depth, np.array([7.0, 3.0]))
        for a in deposit(c, 3600.0):
            np.testing.assert_allclose(a.sum(0), 1.0)
            self.assertTrue(np.all(a >= 0.0))
            self.assertTrue(np.all(np.diff(a / sigma[:, None], axis=0) <= 1e-12))

    def test_contract_errors(self):
        with self.assertRaisesRegex(ValueError, "negative wind work"):
            deposit(simple(), -1.0)
        with self.assertRaisesRegex(ValueError, "invalid profile"):
            simple(wind=-2.0)
        with self.assertRaisesRegex(ValueError, "negative conductance"):
            feedback(np.array([10.0]), 10.0, np.array([-1.0]), 100.0, 1.0, 1.0, 1.0, 1.0)

    def test_heat_derivative(self):
        for temp, wind in ((8.0, 0.0), (13.0, 4.0), (25.0, 10.0)):
            beta = derivative(np.array([temp]), np.array([wind]))

            def original(t, wind=wind):
                return thermal.net_surface_heat_flux_kpa(t, 10.0, 0.8, wind, 55.0)

            observed = (original(temp - 0.0001) - original(temp + 0.0001)) / 0.0002
            self.assertAlmostEqual(float(beta[0]), float(observed), places=5)

    def test_implicit_response(self):
        beta = np.array([10.0, 20.0])
        anchor = np.array([11.0, 10.0])
        old = np.array([9.0, 12.0])
        net = np.array([-80.0, -100.0])
        rate = feedback(old, anchor, beta, net, 1.0, 4.0, 1800.0, np.array([1.0, 10.0]))
        new = old + rate * 4.0 * 1800.0 / (WATER_RHO_CP * np.array([1.0, 10.0]))
        np.testing.assert_allclose(rate, net - beta * (new - anchor))
        self.assertTrue(rate[0] > net[0] and rate[1] < net[1])

    def test_closed_thermal_budget(self):
        h = SimpleNamespace(
            L=np.array([0]),
            R=np.array([1]),
            V=np.ones((2, 2)),
            Q=np.zeros((2, 2, 1)),
            counts=np.array([2]),
            block=1800.0,
        )
        initial = np.array([[10.0, 30.0], [12.0, 9.0]])
        c = profile(initial, np.array([0.5, 0.5]), np.array([2.0]), np.array([0.0]))
        r = march(
            h,
            initial,
            c,
            np.array([12.0]),
            np.array([20.0]),
            np.ones(1),
            np.array([-100.0]),
            np.full((2, 1), 20.0),
        )
        np.testing.assert_array_equal(r.state[:2], initial)
        for i, name in enumerate(NAMES):
            q = r.ledger[name]
            self.assertAlmostEqual(q["external"], 0.0)
            self.assertAlmostEqual(float(r.state[i].sum()) - q["initial"], q["source"])
            if name.startswith("response"):
                continue
            if i >= 2:
                rate = -80.0 if name.endswith("_solar") else -100.0
                self.assertAlmostEqual(q["source"], rate * 1800.0 / WATER_RHO_CP)
        self.assertAlmostEqual(float(r.state[NAMES.index("surface"), 1]), 9.0)
        self.assertLess(float(r.state[NAMES.index("mixed"), 1]), 9.0)

    def test_moving_water_column(self):
        p = SimpleNamespace(
            L=np.array([0]),
            R=np.array([1]),
            V=np.array([[1.0, 1.0], [0.9, 0.9]]),
            Q=np.array([[[0.04], [0.0]], [[0.04], [0.0]]]) / 1800.0,
            counts=np.array([2]),
            block=1800.0,
        )
        initial = np.array([[12.0, 28.0], [13.0, 9.0]])
        r = march(
            p,
            initial,
            simple(wind=7.0),
            np.array([13.0]),
            np.array([0.0]),
            np.array([1.0]),
            np.array([15.0]),
            np.zeros((2, 1)),
        )
        np.testing.assert_allclose(
            r.state[NAMES.index("response")], r.state[NAMES.index("entrain")]
        )
        self.assertGreater(abs(r.ledger["mixed"]["external"]), 1.0)
        self.assertLess(r.bound, 1e-10)

    def test_same_mean_different_layers(self):
        sample = layers(
            np.array([0.5, 0.5]),
            {"v": np.array([1.0, -1.0])},
            np.zeros(2),
            np.ones(1),
            np.array([True]),
        )
        for key in ("top", "bottom", "profile"):
            self.assertEqual(sample["v"][key], 1.0)


if __name__ == "__main__":
    unittest.main()
