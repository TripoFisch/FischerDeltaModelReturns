"""Regression checks for the historical replays."""

import unittest

import front
import numpy as np

import judge
import recheck
import retreat
import supply
from period10 import NEW, OLD


class Physics(unittest.TestCase):
    section = ([-19.0, -12.0, 0.0, 4.0], [90.0, 150.0, 200.0, 200.0])

    def test_boundary(self):
        trial = supply.Supply("bed-drag-wide")
        for salt in ([3, 4, 19], [3, 10, 10], [3, 10, 8], [2, 6, 9], [2, 3, 21]):
            start = front.profile(self.section, 0.2, salt, 21.0, False)
            end = trial(self.section, 0.2, salt, 21.0, False)
            self.assertEqual(start[:2], end[:2])
            if salt[-1] == 19:
                self.assertGreater(end[2], start[2])
                self.assertLessEqual(end[2], 21.0)
            else:
                self.assertEqual(start, end)

    def test_current(self):
        trial = supply.Supply("current")
        self.assertEqual(
            trial(self.section, 0.3, [2, 7, 17], 29, False),
            front.profile(self.section, 0.3, [2, 7, 17], 29, False),
        )

    def test_buoyancy(self):
        for key, scale in (
            ("scaled", 1200.0),
            ("quadratic", 1500.0),
            ("gradient", 1200.0),
        ):
            for u in (0.0, 0.5, 1.0, 2.0):
                q = u * scale * retreat.G
                cost = retreat.budget(0, [0], q, None, None, None, None, None, [key])
                self.assertAlmostEqual(
                    cost, q * (np.sqrt(u) if key == "gradient" else u)
                )

    def test_tide_filter(self):
        def check(q, k):
            return (
                retreat.budget(
                    k, q, 1800 * retreat.G, None, None, None, None, None, ["tides"]
                )
                / retreat.G
            )

        self.assertAlmostEqual(check([1800] * 500 + [3700], 499), 1800)
        self.assertAlmostEqual(check([1200] * 100 + [1800] * 100, 199), 2700)
        self.assertAlmostEqual(check([900] * 100 + [1800] * 500, 599), 1800)
        self.assertAlmostEqual(check([1500, 2100] * 250, 499), 1800)

    def test_lag(self):
        q = retreat.G * 300
        self.assertAlmostEqual(
            retreat.budget(
                100, [300] * 100 + [900], q, None, None, None, None, None, ["delay"]
            ),
            q,
        )

    def test_coverage(self):
        self.assertEqual(judge.read("nl_base_sep23nl")["scores"]["lower"]["n"], 974)
        for g in NEW:
            self.assertFalse(set(OLD[g]) & set(NEW[g]))

    def test_comparison(self):
        r = recheck.evaluate()
        self.assertEqual(r, judge.read("decisions"))
        self.assertFalse(any(v.get("direction_ok") for v in r["sandy"].values()))
        for name in ("rotterdam", "benicia"):
            row = r[name]
            if row["qualified"]:
                self.assertFalse(row["misses"])
                self.assertEqual(row["beats_original"], row["comparisons"])

    def test_inconsistent_samples_rejected(self):
        with self.assertRaises(AssertionError):
            judge.phase_pairs([[0, 4, 2, 2, 7, 6]], [[0, 4, 1, 2, 7, 8]])


if __name__ == "__main__":
    unittest.main()
