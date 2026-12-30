"""Small counterexamples for one-way flow, withholding and temperature clocks."""

import unittest

import numpy as np
from anchor import update
from flow_map import influence, transfer
from imports import measure, quarters
from scipy.sparse import csr_matrix


class Cases(unittest.TestCase):
    def test_no_backflow(self):
        flow = csr_matrix(([5.0, 4.0], ([0, 1], [1, 2])), shape=(4, 4))
        zero = np.zeros(4)

        def solve(mode, donor):
            h = influence(flow, zero, zero, [], mode)
            return transfer(h, [donor, 3], [1.0, 0.0])[0]

        np.testing.assert_array_equal(solve("F", 1), [0.0, 1.0, 1.0, 0.0])
        np.testing.assert_array_equal(solve("M", 1), [0.0, 1.0, 0.0, 0.0])
        np.testing.assert_array_equal(solve("U", 1), [1.0, 1.0, 0.0, 0.0])

    def test_mixed_boundaries(self):
        flow = csr_matrix(([3.0, 5.0, 2.0], ([0, 2, 1], [1, 1, 0])), shape=(3, 3))
        # Ten units enter. Two of three are reversible at the first edge.
        inn = np.array([0.0, 2.0, 0.0])
        for mode, y in (("F", 0.3), ("M", 0.2)):
            op = influence(flow, inn, np.zeros(3), [], mode)
            self.assertAlmostEqual(transfer(op, [0, 2], [1.0, 0.0])[0][1], y)
        blocked = influence(flow, inn, np.zeros(3), [1], "F")
        self.assertEqual(transfer(blocked, [0, 2], [1.0, 0.0])[0][1], 0.0)

    def test_unlinked_cycle_is_unadjusted(self):
        flow = csr_matrix(([2.0, 1.0], ([0, 1], [1, 0])), shape=(4, 4))
        op = influence(flow, np.zeros(4), np.zeros(4), [], "F")
        np.testing.assert_array_equal(transfer(op, [2, 3], [-1.0, 2.0])[0], [0.0, 0.0, -1.0, 2.0])

    def test_separate_flows(self):
        q = np.array([[3.0, -4.0], [-3.0, 2.0], [0.0, 0.0]])
        self.assertEqual(quarters(q)[0], 1500.0)
        y = measure(np.array([1.0, 3.0]), np.array([-2.0, 2.0]))
        self.assertEqual(y, {"rmse": 2.0, "bias": 1.0})

    def test_phase_anchor(self):
        t = np.arange(-671, 97) * 900
        y = 19.0 + np.sin(2 * np.pi * t / 86400) + 0.4 * np.cos(2 * np.pi * t / 44700)
        observed = {s: (v, 0) for s, v in zip(t, y, strict=True) if s <= 0}
        flags = {"solar": True, "both": True}
        out, applied = update(t, observed, 10.0, flags)
        self.assertTrue(all(applied.values()))
        for mode in ("latest", "robust"):
            np.testing.assert_allclose(out[mode], y[-96:], atol=1.0e-10, rtol=0.0)
        observed[900] = (19.0, 0)
        with self.assertRaises(AssertionError):
            update(t, observed, 10.0, flags)
        stale = {s: v for s, v in observed.items() if s <= -18000}
        out, applied = update(t, stale, 10.0, flags)
        self.assertFalse(any(applied.values()))
        np.testing.assert_array_equal(out["robust"], np.full(96, 10.0))


if __name__ == "__main__":
    unittest.main()
