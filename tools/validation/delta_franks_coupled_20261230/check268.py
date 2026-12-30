"""Guard linear impedance, reversal, budget preservation and station scores."""

import json
import unittest

import numpy as np
from assess268 import PRIOR, score, summarize, water_table
from jointwater import DT, MODES, ROOT, balance, solve
from stress268 import refine


def read(key):
    return json.loads((ROOT / (key + ".json")).read_bytes())


class Tests(unittest.TestCase):
    def test_equilibrium(self):
        c = np.full(6, 130.0)
        dh = np.full(6, 0.01)
        q = np.full((6, 2), 13.0)
        x = np.ones(6)
        for factor in (0.0, 1.0 / 400.0, 12.0):
            a, r = solve(dh, c, x, 13.0, q, 0 * x, x / 2, x * factor)
            np.testing.assert_allclose(a, 13.0)
            self.assertLess(r, 1.0e-12)

    def test_bound(self):
        # At rest the symmetric positive target lies beyond the root for finite damping.
        c = np.full(3, 90.0)
        h = np.zeros(3)
        x = np.ones(3)
        q = np.full((3, 2), 55.0)
        low, _ = solve(h, c, x, 0.0, q, h, x, 0.001 * x)
        high, _ = solve(h, c, x, 0.0, q, h, x, 0.01 * x)
        self.assertTrue(np.all((0.0 < low) & (low < high) & (high < q[:, 0])))

    def test_signed_symmetry(self):
        rng = np.random.default_rng(216)
        stage = rng.normal(0, 0.02, 128)
        v = rng.normal(0, 2.0, 128)
        prior = rng.normal(0, 22.0, (128, 2))
        shape = np.ones(len(v))
        w = rng.uniform(0.0, 1.0, len(v))
        a = solve(stage, 330.0 * shape, shape, 3.0, prior, v, w, shape / 400.0)[0]
        b = solve(-stage, 330.0 * shape, shape, -3.0, -prior, -v, w, shape / 400.0)[0]
        np.testing.assert_array_equal(a, -b)

    def test_no_feedback(self):
        x = np.ones(4)
        q, _ = solve(x * 0.04, x * 100, x, 20.0, np.zeros((4, 2)), x, x, x * 0)
        np.testing.assert_allclose(q, 20.0)

    def test_interval_mean(self):
        z = np.array([[2.0, -4.0], [-1.0, 1.0], [0.0, 0.0]])
        for k in (1, 2, 4):
            sub = refine(z, k)
            np.testing.assert_array_equal(sub[::k], z)
            np.testing.assert_allclose(
                np.diff(sub, axis=0).reshape(2, k, 2).sum(axis=1), np.diff(z, axis=0)
            )
        with self.assertRaises(ValueError):
            refine(z, 0)

    def test_budget(self):
        v = np.array([10000.0, 11000.0, 10000.0])
        q = np.array([[1000.0 / DT, 0.0], [0.0, 1000.0 / DT]])
        old = np.zeros_like(q)
        oldv = np.ones(3) * 1.0e4
        pool = np.ones(3) * 1.0e6
        new_pool = pool - (v - oldv)
        o = q * [-1.0, 1.0]
        stats = balance(q, v, o, new_pool, old, oldv, old, pool)
        self.assertLess(max(stats.values()), 1.0e-9)
        for args in ((q, v, old, new_pool), (q, v, o, pool), (q, oldv, o, new_pool)):
            with self.assertRaises(ValueError):
                balance(*args, old, oldv, old, pool)

    def test_real_clocks(self):
        data = read("results")
        self.assertEqual(
            sum(
                x["observations"]["measured"]
                for r in data.values()
                for x in r["sites"].values()
            ),
            17745,
        )
        self.assertEqual(len(data), 3)
        for d in data.values():
            for mode in MODES:
                r = d["ledger"][mode]
                self.assertAlmostEqual(
                    r["closure"]["relative_error"], 0.0, delta=1.0e-7
                )
                self.assertEqual(r["issue"], d["ledger"]["original"]["issue"])
                self.assertGreater(r["route"]["min_pool_remainder_m3"], 0.0)
                self.assertLess(max(r["route"]["unrounded"].values()), 1.0e-7)

    def test_gates(self):
        data = read("results")
        base = score(data)
        old = score(data, PRIOR)
        water = water_table(data)
        self.assertEqual(base, read("summary"))
        self.assertEqual(old, read("previous"))
        self.assertEqual(water, read("water"))
        self.assertEqual(summarize(base, old, water), read("gates"))

    def test_pressure_sensitivity(self):
        data = read("stress")
        self.assertEqual(len(data), 3)
        count = 0
        for row in data.values():
            self.assertEqual(set(row), {"100", "200"})
            for events in row.values():
                self.assertEqual(len(events), 9)
                for key, item in events.items():
                    count += 1
                    self.assertGreaterEqual(item["pressure_work_J"], 0.0)
                    self.assertLess(item["peak_channel_reaggregation_error_m3"], 1.0e-7)
                    self.assertLess(max(item["closure"].values()), 1.0e-7)
                    if key == "Z1.0-1":
                        for face in item["versus_reference"].values():
                            self.assertEqual(face["rmse_m3_s"], 0.0)
        self.assertEqual(count, 54)


if __name__ == "__main__":
    unittest.main()
