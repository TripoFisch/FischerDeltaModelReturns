"""Conservation, no-op cases, geometry sensitivity and replay guards."""

import json
import unittest
from itertools import combinations
from pathlib import Path

import numpy as np
from compare216 import grade
from detours import journey
from limits import envelope
from transfer216 import CASES, PARTIAL, SECOND, swap

ROOT = Path(__file__).resolve().parent


class Checks(unittest.TestCase):
    def test_all_directions(self):
        rng = np.random.default_rng(216)
        for i, k in combinations(range(4), 2):
            j, l = sorted({0, 1, 2, 3} - {i, k})
            for _ in range(32):
                q = np.zeros(4)
                f, g = rng.random(2)
                q[[i, k, j, l]] = [f, 1 - f, -g, g - 1]
                c = rng.uniform(0, 50, 4)
                for mode in CASES:
                    src, dst = q[[i, k]], -q[[j, l]]
                    a, b, h, r, z = swap(q, c, 1.0, mode)
                    self.assertEqual((a, b, h, r), (i, k, j, l))
                    table = np.outer(src, dst) + z * np.array([[1, -1], [-1, 1]])
                    self.assertGreaterEqual(table.min(), -1.0e-14)
                    np.testing.assert_allclose(table.sum(axis=0), dst)
                    np.testing.assert_allclose(table.sum(axis=1), src)
                    load = c[[i, k]] @ table
                    self.assertAlmostEqual(load.sum(), q[[i, k]] @ c[[i, k]])
                    self.assertAlmostEqual(
                        load[0] - dst[0] * (src @ c[[i, k]]), z * (c[i] - c[k])
                    )
                    if j == 0 and mode in ("clear", "muddy"):
                        sign = 1 if mode == "muddy" else -1
                        self.assertGreaterEqual(sign * z * (c[i] - c[k]), 0.0)

    def test_no_exchange(self):
        for q in ([0] * 4, [2, -1, -1, 0], [2, -1, -2, 0], [1, 2, 3, -6]):
            self.assertIsNone(swap(q, [1, 1, 2, 4], sum(np.maximum(q, 0)), "partial"))

    def test_extremes(self):
        q = [-2, 2, -2, 2]
        c = [0, 2, 0, 6]
        # 265 continues toward 268 so the pool feeds 264.
        self.assertEqual(swap(q, c, 4, "through")[-1], -1)
        self.assertEqual(swap(q, c, 4, "opposite")[-1], 1)
        self.assertEqual(swap(q, c, 4, "partial")[-1], -PARTIAL)
        self.assertEqual(swap(q, [5] * 4, 4, "clear")[-1], 0)
        self.assertEqual(swap([-2, 2, 2, -2], c, 4, "through")[-1], 0)

    def test_two_neighbors(self):
        q = [-2, 2, 2, -2]
        c = [0.0, 1.0, 7.0, 0.0]
        self.assertEqual(swap(q, c, 4, "short")[-1], -1.0)
        self.assertEqual(swap(q, c, 4, "long")[-1], 1.0)
        r = [2, -2, -2, 2]
        self.assertEqual(swap(r, c, 4, "short")[-1], -1.0)
        self.assertEqual(swap(r, c, 4, "long")[-1], 1.0)

    def test_exports(self):
        a = np.zeros((1, 5, 8))
        a[0, :, 0] = [0, 2, 2, 0, 1]
        a[0, :, 1] = [2, 0, 0, 2, 1]
        a[0, :, 2] = [0, 6, 2, 0, 2]
        self.assertEqual(envelope(a, False)["delta_kg"]["muddy"], 0.0)
        self.assertAlmostEqual(envelope(a, True)["delta_kg"]["muddy"], 1.6)

    def test_wet_corners(self):
        x = np.eye(4)
        self.assertIn("problem", journey(x, (0, 0), (3, 3)))
        self.assertIn("problem", journey(x, (0, 1), (3, 3)))
        self.assertAlmostEqual(journey(x + 1, (0, 0), (3, 3))["directness"], 1.0)

    def test_both_masks_agree(self):
        a = json.loads((ROOT / "detours.json").read_text())
        self.assertEqual(len(a), 24)
        for r in a:
            if r["probe"] == "deep" and r["distance_m"] == 100 and r["minimum_m"] == 1:
                self.assertAlmostEqual(r["contrast"], PARTIAL)

    def test_five_station_evidence(self):
        a = json.loads((ROOT / "results.json").read_text())
        summary = json.loads((ROOT / "summary.json").read_text())
        self.assertEqual(summary, grade(a))
        count = sum(
            v["observations"]["measured"]
            for r in a.values()
            for v in r["sites"].values()
        )
        self.assertEqual(count, 17745)
        limits = json.loads((ROOT / "limits.json").read_text())
        self.assertEqual(set(a), {"10-18", "11-02", "11-19"})
        for d, v in a.items():
            for m, r in v["ledger"].items():
                self.assertLess(r["closure"]["relative_error"], 1.0e-7)
                if m == "original":
                    continue
                z = r["route"]
                self.assertLess(z["maximum_residual_g_s"], 1.0e-8)
                self.assertAlmostEqual(sum(z["delta_kg_by_port"]), 0.0, places=7)
                if z["swapped_s"]:
                    self.assertGreaterEqual(z["minimum_mg_l"], 0.0)
                expected = limits[d][
                    "with_external_export" if m in SECOND else "replay_rule"
                ]
                np.testing.assert_allclose(
                    z["water_m3_to264"], expected["volume_to264_m3"]
                )
                np.testing.assert_allclose(
                    z["eligible_to264_m3"], expected["eligible_m3"]
                )
                if m == "clear":
                    self.assertLessEqual(z["delta_kg_by_port"][0], 0.0)
                if m == "muddy":
                    self.assertGreaterEqual(z["delta_kg_by_port"][0], 0.0)


if __name__ == "__main__":
    unittest.main()
