"""Conservative plume steering, terrain support and exact reference replay."""

import json
import unittest
from itertools import combinations

import numpy as np
from momentum216 import CASES, ROOT, apply_pool, parameters, steering
from profile216 import section, unit
from score216 import OLDER, audit, score


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profile = json.loads((ROOT / "sections.json").read_bytes())["mapped"]

    def test_no_pair(self):
        a, b = parameters("hydraulic", self.profile)
        for q in ([0] * 4, [2, -1, -1, 0], [2, -1, -2, 0], [1, 2, 3, -6]):
            self.assertIsNone(steering(q, sum(np.maximum(0, q)), a, b))

    def test_all_directions(self):
        rng = np.random.default_rng(216)
        for i, k in combinations(range(4), 2):
            j, l = sorted({0, 1, 2, 3} - {i, k})
            for _ in range(24):
                q = np.zeros(4)
                f, g = rng.random(2)
                q[[i, k, j, l]] = [f, 1 - f, -g, g - 1]
                c = rng.uniform(0, 50, 4)
                for mode in ("angle", "hydraulic", "nearest", "deep", "inner", "outer"):
                    cosine, areas = parameters(mode, self.profile)
                    src, dst = q[[i, k]], -q[[j, l]]
                    a, b, h, r, z = steering(q, 1.0, cosine, areas, mode == "angle")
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

    def test_alignment_is_portable(self):
        # Donor 1 points along receiver 0. Donor 2 turns 90 degrees.
        axes = np.array([[1.0, 0.0], [-1.0, 0.0], [0.0, 1.0], [0.0, 0.0]])
        q = [-2.0, 2.0, 2.0, -2.0]
        area = [1.0, 1.0, 1.0]
        z = steering(q, 4.0, -(axes @ axes.T), area)[-1]
        self.assertEqual(z, 0.5)
        turn = np.array([[0.0, -1.0], [1.0, 0.0]])
        rotated = axes @ turn
        self.assertEqual(z, steering(q, 4.0, -(rotated @ rotated.T), area)[-1])
        exchanged = axes[[0, 2, 1, 3]]
        self.assertEqual(-z, steering(q, 4.0, -(exchanged @ exchanged.T), area)[-1])

    def test_section_influence(self):
        # The two donors align equally. Equal discharges leave area to decide.
        cosine = np.zeros((4, 4))
        cosine[[1, 2], 0] = 1.0
        q = [-2.0, 2.0, 2.0, -2.0]
        self.assertEqual(steering(q, 4.0, cosine, [2.0, 1.0, 3.0], True)[-1], 0.0)
        self.assertAlmostEqual(steering(q, 4.0, cosine, [2.0, 1.0, 3.0])[-1], 0.5)
        self.assertAlmostEqual(steering(q, 4.0, cosine, [2.0, 3.0, 1.0])[-1], -0.5)

    def test_pool_concentration(self):
        c = 5.0
        mass = 50.0
        for v, g in ((12.0, -4.0), (9.0, 3.0), (2.0, 6.0)):
            c, fraction, residue = apply_pool(v, mass / v, g)
            self.assertAlmostEqual(fraction, abs(g) / mass)
            self.assertLess(residue, 1.0e-11)
            mass += g
            self.assertAlmostEqual(v * c, mass)
        with self.assertRaises(ValueError):
            apply_pool(5.0, 1.0, -6.0)

    def test_section_does_not_cross_bank(self):
        depth = np.ones((9, 9))
        depth[[2, 6], :] = 0.0
        x = np.arange(9) * 10.0
        r = section(x, -x, depth, (4, 4), [1.0, 0.0], 30.0)
        self.assertFalse(r["edge_limited"])
        self.assertEqual(r["samples"], 3)
        self.assertEqual(r["wet_width_m"], r["area_m2"])
        self.assertLess(r["wet_width_m"], 35.0)

    def test_coincident_probes(self):
        self.assertIsNone(unit(np.zeros(2)))
        self.assertFalse(self.profile["deep"]["265"]["usable_bearing"])
        cs, area = parameters("deep", self.profile)
        self.assertTrue(np.isfinite(cs).all())
        self.assertTrue(np.all(area > 0.0))

    def test_gauge_and_balance_guards(self):
        data = json.loads((ROOT / "results.json").read_text())
        metrics = json.loads((ROOT / "summary.json").read_text())
        checks = json.loads((ROOT / "routing.json").read_text())
        self.assertEqual(metrics, score(data))
        self.assertEqual(checks, audit(data, json.loads(OLDER.read_bytes())))
        count = sum(
            v["observations"]["measured"]
            for r in data.values()
            for v in r["sites"].values()
        )
        self.assertEqual(count, 17745)
        self.assertEqual(set(data), {"10-18", "11-02", "11-19"})
        for item in data.values():
            self.assertEqual(set(item["ledger"]), {"original", *CASES})
            for mode in CASES:
                ledger = item["ledger"][mode]
                self.assertLess(ledger["closure"]["relative_error"], 1.0e-7)
                z = ledger["route"]
                self.assertLess(z["maximum_residual_g_s"], 1.0e-8)
                self.assertLess(z["max_balance_g"], 1.0e-5)
                self.assertAlmostEqual(sum(z["delta_kg_by_port"]), 0.0, places=7)
                self.assertEqual(z["substeps"], z["pool_updates"])
                if mode == "identity":
                    self.assertEqual(z["changed_pool_steps"], 0)
                else:
                    self.assertGreater(z["changed_pool_steps"], 0)
                    self.assertGreaterEqual(z["minimum_mg_l"], 0.0)
                    self.assertAlmostEqual(
                        z["favor265_s"] + z["favor268_s"], z["joint_supply_s"], places=5
                    )


if __name__ == "__main__":
    unittest.main()
