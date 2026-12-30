"""Run small geometry tests and verify conserved paired experimental evidence."""

import json
import unittest
from pathlib import Path

import numpy as np
from edge import cap, reserve, section
from grade import summary
from margin import MODES, PROFILE
from replay import digest
from scipy.ndimage import label

HERE = Path(__file__).resolve().parent


class Geometry(unittest.TestCase):
    def setUp(self):
        y, x = np.indices((15, 31))
        self.wet = (x > 0) & (x < 30) & (y > 0) & (y < 14) & (x != 15)
        self.inside = (x == 7) & (y == 7)
        self.depth = np.where(x < 7, 5.0, 1.0)

    def test_barrier(self):
        mask, core = reserve(self.wet, self.inside, self.depth, 170, 10, 1.0, True)
        self.assertEqual(mask.sum(), 170)
        self.assertEqual(label(mask)[1], 1)
        self.assertTrue(np.all(mask[core]))
        self.assertFalse(mask[:, 15:].any())
        with self.assertRaises(ValueError):
            reserve(self.wet, self.inside, self.depth, 190, 10, 1.0, True)

    def test_direction(self):
        a, _ = reserve(self.wet, self.inside, self.depth, 42, 10, 1.0, True)
        b, _ = reserve(self.wet, self.inside, self.depth, 42, 10, 1.0, False)
        self.assertLess(self.depth[a].mean(), self.depth[b].mean())
        flat = np.ones_like(self.depth)
        x, _ = reserve(self.wet, self.inside, flat, 42, 10, 1.0, True)
        np.testing.assert_array_equal(x, b)

    def test_sparse(self):
        for d in ([1.0, 5.0], [], [2.0] * 15):
            profile = section(d, 2.0)
            self.assertFalse(profile["active"])
            self.assertEqual(profile, cap(profile, 10000.0))

    def test_area_limit(self):
        v = section([1.0, 3.0] * 12, 2.0)
        p = cap(v, 12000.0)
        self.assertEqual(0.1, p["area"][0])
        self.assertAlmostEqual(1.0, np.dot(p["area"], p["relative_depth"]))
        self.assertEqual(0.5, v["area"][0])

    def test_arithmetic(self):
        bounds = json.loads((HERE / "bounds.json").read_bytes())
        for rec in bounds.values():
            self.assertLessEqual(abs(rec["target_m2"] - rec["mapped_m2"]), 50.0)
            self.assertFalse(rec["touches_frame"])
            self.assertLess(abs(rec["volume_difference"]), 0.10)
            self.assertLess(min(rec["channel_coverage"].values()), 0.90)

    def test_archive(self):
        values = json.loads((HERE / "results.json").read_bytes())
        self.assertEqual(
            summary(values, MODES), json.loads((HERE / "summary.json").read_bytes())
        )
        n = sum(
            r["observations"]["measured"]
            for d in values.values()
            for r in d["sites"].values()
        )
        self.assertEqual(17745, n)
        for d in values.values():
            rows = d["ledger"]
            for mode in MODES:
                self.assertEqual(rows[mode]["issue"], rows["original"]["issue"])
                h = rows[mode]["closure"]
                self.assertLess(h["relative_error"], 1.0e-7)
                s = h["shelf"]
                path = PROFILE
                if mode.startswith("sound"):
                    path = HERE / "soundings.json"
                if mode == "strict":
                    path = HERE / "survey_edge.json"
                    self.assertLessEqual(s["max_overrun_m2"], 1.0e-6)
                self.assertEqual(digest(path), s["profile_sha256"])
                self.assertGreaterEqual(s["min_concentration"], 0.0)
                for branch in s["areas"].values():
                    for key in ("area", "flow_share", "volume_share"):
                        self.assertAlmostEqual(1.0, sum(branch[key]))
                    np.testing.assert_allclose(
                        np.subtract(branch["deposited_kg"], branch["eroded_kg"]),
                        branch["gain_kg"],
                        atol=1.0e-6,
                        rtol=0.0,
                    )


if __name__ == "__main__":
    unittest.main()
