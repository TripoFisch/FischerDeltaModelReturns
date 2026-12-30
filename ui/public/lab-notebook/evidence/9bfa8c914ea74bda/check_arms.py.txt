"""Verify the wet-path, pressure cancellation, mass and station comparisons."""

import json
import unittest
from pathlib import Path

import numpy as np
from assess import grade
from current import CASES, PROFILE, momentum
from passages import classify
from reach import radius
from replay import digest
from sill import bottleneck


class Test(unittest.TestCase):
    def setUp(self):
        a = np.array([0.2, 0.5, 0.8])
        self.f = np.array([a, 1.0 - a])
        self.k = np.array([[0.006, 0.003, 0.009], [0.002, 0.001, 0.002]])
        self.u = np.array([0.25, -0.42, 0.11])
        self.zero = np.zeros_like(a)

    def test_rest(self):
        u, delta = momentum(self.zero, self.f, self.k, 300.0, self.zero)
        np.testing.assert_array_equal(delta, self.zero)
        np.testing.assert_array_equal(u, np.zeros_like(self.f))

    def test_symmetry(self):
        u, delta = momentum(self.u, self.f, self.k, 300.0, self.zero)
        np.testing.assert_allclose(
            (self.f * u).sum(axis=0), self.u, rtol=0.0, atol=1.0e-12
        )
        v, d = momentum(-self.u, self.f, self.k, 300.0, self.zero)
        np.testing.assert_allclose(v, -u)
        np.testing.assert_allclose(d, -delta)
        a, q = momentum(self.u, self.f[::-1], self.k[::-1], 300.0, self.zero)
        np.testing.assert_allclose(a, u[::-1])
        np.testing.assert_allclose(q, -delta)

    def test_reversal(self):
        _, old = momentum(self.u, self.f, self.k, 300.0, self.zero)
        v, d = momentum(self.zero, self.f, self.k, 300.0, old)
        self.assertTrue(np.all(v[0] * v[1] < 0.0))
        self.assertTrue(np.all(abs(d) < abs(old)))
        np.testing.assert_allclose((self.f * v).sum(axis=0), self.zero, atol=1.0e-13)

    def test_equilibrium(self):
        r = np.sqrt(self.k[1] / self.k[0])
        v = self.u / (self.f[0] * r + self.f[1])
        d = (r - 1) * v
        answer, d2 = momentum(self.u, self.f, self.k, 300.0, d)
        np.testing.assert_allclose(d2, d)
        np.testing.assert_allclose(answer[1], v)

    def test_disjoint(self):
        z = np.ones((3, 5)) * 3.0
        z[:, 2] = 0.0
        at = [(1, 0), (1, 4)]
        self.assertEqual(bottleneck(z, at), 0.0)
        z[2, 2] = 0.7
        self.assertEqual(bottleneck(z, at), 0.7)
        z[0, 2] = 1.2
        self.assertEqual(bottleneck(z, at), 1.2)
        with self.assertRaises(ValueError):
            bottleneck(z, [at[0], at[0]])

    def test_detour(self):
        wet = np.ones((7, 9), bool)
        wet[:-1, 4] = False
        y, x = np.indices(wet.shape)
        d = np.hypot(y - 3, x - 4)
        self.assertAlmostEqual(radius(wet, d, [(3, 3), (3, 5)]), np.sqrt(10))
        wet[-1, 4] = False
        self.assertIsNone(radius(wet, d, [(3, 3), (3, 5)]))

    def test_node216(self):
        folder = Path(__file__).parent
        evidence = json.loads((folder / "node216.json").read_bytes())
        scores = json.loads((folder / "results.json").read_bytes())
        self.assertEqual(set(evidence), set(scores))
        for rec in evidence.values():
            for mode in ("control", "inertia"):
                row = rec[mode]["port"]
                self.assertLess(max(rec[mode]["max_substep_errors"]), 1.0e-7)
                for unit in ("kg", "m3"):
                    np.testing.assert_allclose(
                        sum(v["to264_" + unit] for v in row.values()),
                        row["264"]["out_" + unit],
                        rtol=1.0e-10,
                    )
                for k, v in row.items():
                    self.assertEqual(v["in_m3"], rec["control"]["port"][k]["in_m3"])

    def test_profile(self):
        r = classify(np.array([0.2] * 12), np.array([2.0] * 15), 5000.0)
        self.assertAlmostEqual(r["area"][0], 0.24)
        self.assertAlmostEqual(np.dot(r["area"], r["relative_depth"]), 1.0)
        self.assertFalse(classify(np.ones(8), np.ones(50), 5000.0)["active"])
        study = json.loads(PROFILE.read_bytes())
        f = study["fork"]
        a, b = f["main"], f["outer"]
        self.assertEqual(a[0], b[0])
        self.assertEqual(a[-1], b[-1])
        self.assertFalse(set(map(tuple, a[1:-1])) & set(map(tuple, b[1:-1])))
        self.assertGreater(f["dry_m2"], 0)
        for v in study["profiles"].values():
            for cell in v["cells"]:
                self.assertLessEqual(sum(cell["areas_m2"]), cell["target_m2"] + 50.0)

    def test_evidence(self):
        folder = Path(__file__).parent
        data = json.loads((folder / "results.json").read_bytes())
        reference = json.loads((folder / "summary.json").read_bytes())
        self.assertEqual(grade(data), reference)
        self.assertEqual(
            sum(
                site["observations"]["measured"]
                for d in data.values()
                for site in d["sites"].values()
            ),
            17745,
        )
        for d in data.values():
            for k in CASES:
                v = d["ledger"][k]
                self.assertEqual(v["issue"], d["ledger"]["original"]["issue"])
                self.assertLess(v["closure"]["relative_error"], 1.0e-7)
                shelf = v["closure"]["shelf"]
                self.assertGreaterEqual(shelf["min_concentration"], 0.0)
                self.assertLess(shelf["route"]["peak_velocity_error"], 1.0e-10)
                self.assertLess(shelf["route"]["cap_error_m2"], 1.0e-6)
                self.assertEqual(shelf["route"]["source_sha"], digest(PROFILE))
                for rec in shelf["areas"].values():
                    self.assertAlmostEqual(sum(rec["area"]), 1.0)
                    self.assertAlmostEqual(sum(rec["volume_share"]), 1.0)
                    np.testing.assert_allclose(
                        np.subtract(rec["deposited_kg"], rec["eroded_kg"]),
                        rec["gain_kg"],
                        atol=1.0e-6,
                        rtol=0.0,
                    )


if __name__ == "__main__":
    unittest.main()
