"""Independent tests of energy, sequence, sign and isolation."""

import datetime as dt
import unittest
from types import SimpleNamespace

import numpy as np
from heat_kernel import alternatives, compare, distribute, fit, rate, solve, sources
from surface import WATER_RHO_CP, solar
from transport_steps import evolve


def plan():
    return SimpleNamespace(
        L=np.array([0]),
        R=np.array([1]),
        V=np.array([[1.0, 1.0], [1.0, 1.0]]),
        Q=np.zeros((2, 2, 1)),
        counts=np.array([2]),
        block=1800.0,
    )


class Heat(unittest.TestCase):
    def test_unit_impulse(self):
        h = plan()
        w = np.array([2.0, 1.0])
        initial = np.array([[20.0, 30.0], [8.0, 12.0]])
        power = distribute(w, np.full(2, 200.0), np.ones(1), "mixed")
        result = solve(h, initial, power[None, None, :])
        np.testing.assert_allclose(result.values[:2], initial)
        np.testing.assert_allclose(result.values[2], 200.0 * 1800.0 * w / WATER_RHO_CP)
        self.assertEqual(result.budget[2]["external"], 0.0)

    def test_vertical_partition(self):
        sigma = np.array([0.25, 0.75])
        first = distribute(np.ones(1), np.ones(1), sigma, "surface")
        both = distribute(np.ones(1), np.ones(1), sigma, "mixed")
        np.testing.assert_allclose(first * WATER_RHO_CP, [1.0, 0.0])
        np.testing.assert_allclose(both * WATER_RHO_CP, sigma)
        self.assertAlmostEqual(first.sum(), both.sum())
        with self.assertRaisesRegex(ValueError, "unknown"):
            distribute(np.ones(1), np.ones(1), sigma, "deep")

    def test_same_energy_different_layers(self):
        h = plan()
        h.V[:] = [1.0, 3.0]
        a = np.array([2.0])
        s = np.array([0.25, 0.75])
        surface = distribute(a, np.ones(1), s, "surface")
        mixed = distribute(a, np.ones(1), s, "mixed")
        results = solve(h, np.zeros((2, 2)), np.array([[surface, mixed]]))
        amounts = results.values[2:] @ h.V[-1]
        np.testing.assert_allclose(amounts, [3600.0 / WATER_RHO_CP] * 2)
        self.assertGreater(results.values[2, 0], results.values[3, 0])

    def test_linearity_with_boundary(self):
        h = plan()
        h.V[1] = [1.1, 0.85]
        h.Q[:, 0, :] = 0.08 / 1800.0
        h.Q[:, 1, :] = 0.01 / 1800.0
        initial = np.array([[25.0, 12.0], [10.0, 8.0]])
        f = np.array([1.0, -0.25]) * 1.0e-5
        g = np.array([0.25, 0.47]) * 1.0e-5
        r = solve(h, initial, np.array([[f, g, 2 * f - 3 * g]]))
        np.testing.assert_allclose(2 * r.values[2] - 3 * r.values[3], r.values[4], atol=1e-14)
        np.testing.assert_array_equal(r.values[:2], evolve(h, initial, "net").final)
        for q in r.budget:
            self.assertAlmostEqual(
                q["initial"] + q["external"] + q["source"], q["final"], places=12
            )

    def test_half_hour_solar(self):
        a = np.array([1.0, 2.0])
        series = np.array([[0.0, 0.0], [4.0, 6.0], [10.0, 20.0]])
        r = sources(a, np.array([-100.0, -80.0]), series, np.ones(1), "surface") * WATER_RHO_CP
        np.testing.assert_allclose(r[0, 2], [2.0, 6.0])
        np.testing.assert_allclose(r[1, 2], [7.0, 26.0])
        np.testing.assert_allclose(r[:, 1], [[-100.0, -160.0]] * 2)

    def test_solar_clock(self):
        t = dt.datetime(2026, 12, 31, 8, tzinfo=dt.UTC).timestamp()
        a, b = np.array([38.0]), np.array([-122.0])
        self.assertEqual(float(solar(t, a, b)[0]), 0.0)
        self.assertGreater(float(solar(t + 43200, a, b)[0]), 250.0)
        np.testing.assert_allclose(solar(t + 43200, a, b), solar(t + 43200, a, b + 360.0))

    def test_predict_previous_only(self):
        x = np.array([0.02, 0.04, 0.01])
        control = np.array([12.0, 11.0, 5.0])
        exposure = np.array([0.2, 0.4, 0.1])
        expected = control - 30 * x + exposure
        mask = np.array([True, True, False])
        expected[2] = 1000.0
        record = fit(mask, exposure, x, expected, control, np.ones(3), 3600)
        self.assertAlmostEqual(record["other"], -30.0)
        self.assertAlmostEqual(record["total"], -20.0)
        variants = alternatives(control, x, x, exposure, {"earlier": record}, 3600)
        np.testing.assert_allclose(variants["earlier_solar"], control - 30 * x + exposure)
        np.testing.assert_allclose(variants["inverted"], control - x)
        with self.assertRaisesRegex(ValueError, "nonconsecutive"):
            alternatives(control, x, x, exposure, {"earlier": record}, 3599)

    def test_no_current_offset_in_same_run(self):
        start = np.array([1.0, 2.0])
        first = alternatives(start, start, start, start, {}, 0)
        self.assertEqual(len(first), 5)
        self.assertTrue(all("bay" not in k for k in first))
        late = first["signed"].copy()
        compare(start, start + 1000.0, first, {"all": np.ones(2, bool)}, np.ones(2), np.ones(2))
        np.testing.assert_array_equal(late, first["signed"])

    def test_volume_weighting(self):
        x = np.array([1.0, 2.0])
        y = np.array([4.0, -2.0])
        w = np.array([2.0, 1.0])
        self.assertAlmostEqual(rate(x, y, w), 4.0 / 6.0)
        with self.assertRaisesRegex(ValueError, "weights"):
            rate(x, -y, -w)
        with self.assertRaisesRegex(ValueError, "insufficient"):
            rate(x[:0], y[:0], w[:0])

    def test_unavailable_heating(self):
        with self.assertRaisesRegex(ValueError, "invalid heating"):
            solve(plan(), np.zeros((2, 2)), np.full((1, 3, 2), np.nan))


if __name__ == "__main__":
    unittest.main()
