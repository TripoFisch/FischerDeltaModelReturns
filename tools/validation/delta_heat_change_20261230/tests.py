"""Synthetic controls for clocks, stability, heating and the budget projection."""

import unittest
from types import SimpleNamespace

import numpy as np
from air_trial import speed, tendency, wrap
from projection import combine, factor
from warming import signal, weights


class HeatCases(unittest.TestCase):
    def test_neutral(self):
        b = np.zeros(3)
        for v in (0.0, 3.0):
            for mode in ("both", "lift", "stable"):
                np.testing.assert_array_equal(speed(v, b, mode), np.full_like(b, v))

    def test_correct_signs(self):
        b = np.array([-2.0, 0.0, 2.0])
        v = speed(2.0, b, "both")
        self.assertTrue(0.0 < v[0] < v[1] < v[2])
        np.testing.assert_array_equal(speed(2.0, b, "lift"), np.maximum(v, 2.0))
        np.testing.assert_array_equal(speed(2.0, b, "stable"), np.minimum(v, 2.0))
        self.assertEqual(speed(0.0, b, "both")[0], 0.0)
        self.assertLess(tendency(np.array([24.0]), 10.0, 10.0, 0.0, 101325.0, "both")[0], 0.0)

    def test_decomposition(self):
        tw = np.linspace(0.0, 28.0, 10)

        def adj(name):
            return tendency(tw, 15.0, 8.0, 2.0, 101325.0, name)

        np.testing.assert_allclose(adj("both"), adj("stable") + adj("lift"))

    def test_no_early_adjustment(self):
        base = SimpleNamespace(future=[False], flux=lambda i, w: w.copy())
        z = np.array([12.0, 14.0])
        np.testing.assert_array_equal(wrap(base, "both").flux(0, z), z)

    def test_reject_future(self):
        with self.assertRaises(AssertionError):
            signal(None, np.arange(672), {672: (10.0, 700)})

    def test_coverage_and_signs(self):
        for n in (0, 4, 5, 7):
            w, _ = weights(list(range(n)), np.arange(n), np.full(n, -1.0))
            self.assertEqual(w["flux"], 0.5 if n < 5 else 1.0)
            self.assertEqual(w["coherence"], w["flux"])
            self.assertEqual(w["thermometer"], 1.0 - w["flux"])
        self.assertEqual(factor(np.array([-2.0, 2.0])), 0.5)
        self.assertEqual(factor(np.zeros(4)), 0.5)

    def test_projection(self):
        stats = {"days": 7, "slope_C_day": 0.0, "mean_W_m2": -18.0, "weights": {"coherence": 1.0}}
        p, m = combine(stats, 2.0, np.full(7, -18.0))
        self.assertEqual(m["residual_W_m2"], 18.0)
        self.assertEqual(p, {"sky": 1.0, "joint": 1.0, "residual": 0.5})
        with self.assertRaises(ValueError):
            combine(stats, 0.0, np.zeros(7))
        with self.assertRaises(ValueError):
            combine(stats, 2.0, np.zeros(6))

    def test_uniform_flux(self):
        from water_column import evolve

        for flux, expected in ((-20.0, 1.0), (0.0, 0.5), (20.0, 0.0)):
            air = SimpleNamespace(flux=lambda _i, _t, q=flux: q)
            a, b = evolve(air, 15.0, 2.0, np.zeros(4 * 332))
            np.testing.assert_array_equal(a, np.full(4 * 332, expected))
            self.assertLess(b["closure"], 1e-8)
            self.assertEqual(len(b["weights"]), 14)


if __name__ == "__main__":
    unittest.main()
