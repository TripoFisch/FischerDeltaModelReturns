"""Analytical and topological checks for the raster diagnostic."""

import json
import unittest

import numpy as np
from aperture import ROOT, domain, solve


class ApertureTests(unittest.TestCase):
    def test_uniform_channel(self):
        # Five cells abreast, twelve intervals along a uniform rectangular reach.
        wet = np.full((5, 13), 2.0)
        active = wet > 0.0
        low = np.zeros_like(active)
        high = low.copy()
        high[:, 0] = True
        low[:, -1] = True
        row, z, _, q = solve(wet, active, high, low, 0.03)
        back, y, _, r = solve(wet, active, low, high, 0.03)
        self.assertTrue(row["valid"] and back["valid"])
        self.assertAlmostEqual(
            row["conductance"],
            50.0 * 2.0 ** (5.0 / 3.0) / (0.03 * np.sqrt(120.0)),
            places=5,
        )
        np.testing.assert_allclose(z + y, 1.0, atol=1.0e-10)
        np.testing.assert_allclose(r, -q, atol=1.0e-4)

    def test_series(self):
        wet = np.array([[1.0, 1.0, 2.0, 3.0, 3.0]])
        end = np.array([[True, False, False, False, False]])
        row, _, _, _ = solve(wet, wet > 0.0, end, end[:, ::-1], 0.0338)
        k = (
            (0.0338 / 10.0) ** 2
            * 10.0
            * (1.5 + 1.0 / 2.0 ** (10.0 / 3.0) + 1.5 / 3.0 ** (10.0 / 3.0))
        )
        self.assertTrue(row["valid"])
        self.assertAlmostEqual(row["conductance"], k**-0.5, places=5)

    def test_no_diagonal(self):
        self.assertIsNone(domain(np.eye(10), np.array([[0, 0], [9, 9]]), 200, 20))

    def test_banks(self):
        wet = np.ones((5, 20))
        wet[2] = 0.0
        region, a, b = domain(wet, np.array([[0, 1], [0, 18]]), 100, 20)
        self.assertEqual(region.sum(), 40)
        self.assertFalse(region[3:].any())
        self.assertEqual(a.sum(), 8)
        self.assertEqual(b.sum(), 8)

    def test_archive(self):
        records = json.loads((ROOT / "aperture.json").read_bytes())
        self.assertEqual(len(records), 8)
        for row in records.values():
            if not row.get("valid"):
                self.assertNotIn("exchange", row)
                continue
            self.assertLess(
                max(
                    row[k] for k in ("mass_relative", "end_relative", "power_relative")
                ),
                1e-6,
            )
            for v in row["exchange"].values():
                self.assertAlmostEqual(
                    v["cell_m3"], row["conductance"] * v["stage_integral"]
                )
                self.assertAlmostEqual(v["ratio"], v["cell_m3"] / v["parent_gross_m3"])


if __name__ == "__main__":
    unittest.main()
