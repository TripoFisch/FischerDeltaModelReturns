"""Synthetic budgets and integration checks for the paired replays."""

import unittest
from types import SimpleNamespace

import numpy as np

import loss
import recovery
import verify11


class Columns:
    def __init__(self, a, s):
        self.a = np.array(a, dtype=float)
        self.s = np.array(s, dtype=float)

    def areas(self):
        return self.a.tolist()

    def salinities(self):
        return self.s.tolist()

    def set_cell(self, k, a, s):
        self.a[k] = a
        self.s[k] = s


class Transport(unittest.TestCase):
    def test_shoal(self):
        b = Columns([[3, 6, 1]] * 29, [[2, 8, 20]] * 29)
        b.a[15] = [3, 7, 0]
        b.a[16] = [3, 3, 4]
        before = (b.a * b.s).sum(1)
        ref = np.tile([7.0, 3.0], (29, 1))
        recovery.layer_grid({"span"})(b, ref, 900.0, region=slice(18, 29))
        np.testing.assert_allclose(b.a.sum(1), 10.0)
        np.testing.assert_allclose((b.a * b.s).sum(1), before)
        np.testing.assert_allclose(b.a[:9, 2], 1.0)
        self.assertEqual(b.a[15, 2], 3.0)
        self.assertEqual(b.s[15, 2], 8.0)
        self.assertEqual(b.a[16, 2], 4.0)
        self.assertEqual(b.s[16, 2], 20.0)
        np.testing.assert_array_equal(ref[:, 1], 3.0)

    def test_junction(self):
        # A narrow cell with two downstream branches must limit their combined request.
        grid = SimpleNamespace(
            l=np.array([0, 0]),
            r=np.array([1, 2]),
            length=np.array([[100.0], [130.0], [170.0]]),
            f=np.arange(2),
            width=np.array([[120.0], [150.0]]),
        )
        block = Columns([[1, 2, 1]] * 3, [[2, 5, 20], [2, 3, 9], [2, 4, 4]])
        block.levels = lambda: [[0, -1, -3, -4]] * 3
        block.flows = lambda: [[0.0, 0.0, 0.0]] * 2
        before = (block.s * block.a * grid.length).sum(0)
        loss.exchange(grid, block, 600, {"mixing_error": 0.0}, {"equal", "strat"})
        np.testing.assert_allclose((block.s * block.a * grid.length).sum(0), before)
        self.assertTrue(np.all(block.s[:, 0] == 2))
        self.assertTrue(np.all((block.s[:, 2] > 4) & (block.s[:, 2] < 20)))

    def test_independent_decisions(self):
        result = verify11.evaluate()
        self.assertEqual(result, verify11.read("decisions"))
        self.assertTrue(result["benicia"]["qualified"])
        self.assertFalse(result["rotterdam"]["qualified"])
        self.assertTrue(
            all(
                not r["direction_ok"]
                for k, r in result["sandy"].items()
                if "sandy" in k
            )
        )
        self.assertTrue(
            all(not row["qualified"] for row in result["nl_trials"].values())
        )
        self.assertLess(abs(result["benicia"]["rebound"]["index"][2] - 60), 2)


if __name__ == "__main__":
    unittest.main()
