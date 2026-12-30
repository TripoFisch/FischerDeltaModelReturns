"""Analytical limits and closure checks across all four Franks 268 experiments."""

import json
import unittest

import numpy as np
from cell219 import column
from ground219 import ROOT, connected, sill
from response219 import DATES, assemble, compare, interpolate, levels, quasi, unsteady


def read(name):
    return json.loads((ROOT / (name + ".json")).read_bytes())


class Checks(unittest.TestCase):
    def test_corners(self):
        self.assertFalse(connected(np.eye(3), (0, 0), (2, 2)))
        self.assertIsNone(sill(np.eye(3), (0, 0), (2, 2)))

    def test_saddle(self):
        grid = np.array([[3.0, 1.0, 3.0], [3.0, 2.0, 3.0], [2.0, 0.0, 2.0]])
        self.assertAlmostEqual(sill(grid, (0, 0), (0, 2)), 2.0, places=5)

    def test_uniform_mode(self):
        d = np.ones((1, 3)) * 2
        record = column(
            d,
            d > 0,
            np.array([[1.0, 0.5, 0.0]]),
            np.array([[0, 1], [1, 2]]),
            np.array([4.0, 4.0]),
            4.0,
        )
        self.assertAlmostEqual(record["inertia"], 20 / (9.81 * 20))
        self.assertAlmostEqual(record["pressure_share"], 0.5)

    def test_equilibrium(self):
        dz = np.array([0.04] * 10)
        c = np.full(10, 75.0)
        q, err = unsteady(dz, c, np.ones(10), 15.0)
        np.testing.assert_allclose(q, quasi(dz, c))
        self.assertLess(err, 1.0e-12)
        back, _ = unsteady(-dz, c, np.ones(10), -15.0)
        np.testing.assert_allclose(q, -back)

    def test_pressure_clock(self):
        d, h, m = levels(np.array([[1.0, 0.0], [2.0, 1.0], [0.0, 1.0]]))
        np.testing.assert_allclose(d, [1.0, 0.0])
        np.testing.assert_allclose(h, [0.5, 1.5, 0.5])
        np.testing.assert_allclose(m, [1.0, 1.0])

    def test_no_extrapolation(self):
        rows = {"0.0": {"valid": True, "x": 0}, "1.0": {"valid": True, "x": 3}}
        with self.assertRaises(ValueError):
            interpolate(rows, np.array([1.01]), "x")
        self.assertEqual(interpolate(rows, np.array([0.5]), "x")[0], 1.5)

    def test_equal_mass_at_reversal(self):
        v = np.array([20.0, 10.0, 20.0, 50.0, 80.0])
        q = assemble(np.array([1.0, -1.0, 0.0, 2.0]), v, np.array([0.5, 0.7, 0.0, 1.0]))
        np.testing.assert_allclose((q[:, 0] - q[:, 1]) * 300, np.diff(v))

    def test_direction_screen(self):
        x = np.ones(10)
        self.assertTrue(compare(x, x)["passed"])
        self.assertFalse(compare(x, -x)["passed"])
        self.assertFalse(compare(x, 0.7 * x)["passed"])

    def test_clocks_and_receipts(self):
        a = read("archive")
        self.assertEqual(set(a), set(DATES))
        for d, v in a.items():
            self.assertEqual(v["stop_utc"] - v["start_utc"], v["intervals"] * 300)
            self.assertEqual(v["above_f32_bound"], 0)
            self.assertEqual(v["intervals"], 3984 if d == "11-19" else 4032)

    def test_pressure_bounds(self):
        for cap in read("grid").values():
            for cases in cap.values():
                for r in cases.values():
                    self.assertTrue(r["valid"])
                    self.assertLess(
                        max(
                            r[k]
                            for k in ("end_relative", "power_relative", "mass_relative")
                        ),
                        1e-6,
                    )
                    self.assertGreaterEqual(r["lowest"], -1.0e-9)
                    self.assertLessEqual(r["highest"], 1.0 + 1.0e-9)

    def test_storage(self):
        for cases in read("response").values():
            for d in cases.values():
                self.assertLess(d["pressure_error_m"], 1e-9)
                for mode in ("friction", "inertia", "equal", "potential"):
                    self.assertLess(d[mode]["relative_error"], 1.0e-7)

    def test_exclusions(self):
        for cap, vals in read("survey").items():
            self.assertEqual(vals["survey"]["paired"], vals["survey"]["bin_count"])
            for d, k in vals["full"]["cases"].items():
                self.assertEqual(
                    k["hydraulics"], read("response")["mapped-" + cap][d]["potential"]
                )
            self.assertEqual(vals["exclude"]["levels"]["1.5"]["pool_volume_m3"], 0.0)

    def test_partition(self):
        for cap, x in read("joint").items():
            for stage, z in x["sections"].items():
                self.assertAlmostEqual(
                    z["channel"] + z["margin"],
                    read("grid")[cap]["mapped"][stage]["volume_m3"],
                    places=6,
                )
            for d in x["cases"].values():
                self.assertLess(d["max_budget_change_m3"], 1e-6)
                self.assertGreater(d["minimum_remaining_pool_m3"], 0.0)
                self.assertLess(d["relative_coupled_residual"], 1e-7)


if __name__ == "__main__":
    unittest.main()
