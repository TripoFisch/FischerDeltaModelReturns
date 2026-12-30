"""Check influence limits on a graph independent of measured Delta data."""

import unittest

import numpy as np
from restart import coherent, combine
from scipy.sparse import csr_matrix


class TestInfluence(unittest.TestCase):
    def setUp(self):
        # A supplies B, B supplies C. An additional upstream connection to D
        # tests a branch with no local reading on C's side.
        self.op = csr_matrix(([0.6, 0.4, 1.0], ([0, 0, 1], [1, 3, 2])), shape=(4, 4))
        self.ix = np.array([1, 2, 3])
        self.d = np.array([0.9, -0.4, 1.2])
        self.ones = np.ones(3)

    def test_consistency(self):
        self.assertEqual(coherent([-2.0, -2.0]), 1.0)
        self.assertEqual(coherent([-2.0, 2.0]), 0.0)
        self.assertEqual(coherent([0.0, 0.0]), 0.0)
        self.assertAlmostEqual(coherent([0.0, 1.0]), 0.5)
        self.assertAlmostEqual(coherent([-1.0, -3.0]), coherent([10.0, 30.0]))

    def test_no_renewal(self):
        U = combine(self.op, self.ix, self.d, self.ones, self.ones, "U")[0]
        C = combine(self.op, self.ix, self.d, self.ones, self.ones, "C")[0]
        np.testing.assert_array_equal(U, C)
        self.assertAlmostEqual(C[0], 0.6 * 0.9 + 0.4 * 1.2)

    def test_completely_replaced(self):
        field, _, stats = combine(self.op, self.ix, self.d, self.ones, 1 - self.ones, "C")
        self.assertEqual(stats[0]["independent"], self.d[1])
        self.assertEqual(field[1], self.d[1])
        self.assertEqual(field[2], 0.0)
        self.assertEqual(field[3], 0.0)

    def test_leave_one_out(self):
        for k in range(len(self.d)):
            d = self.d.copy()
            d[k] = -d[k]
            first = combine(self.op, self.ix, self.d, self.ones, self.ones, "C")[2][k]
            other = combine(self.op, self.ix, d, self.ones, self.ones, "C")[2][k]
            self.assertEqual(first["independent"], other["independent"])

    def test_small_donor_set(self):
        field, _, stats = combine(self.op, self.ix[:2], self.d[:2], self.ones[:2], 0.25 * self.ones[:2], "C")
        self.assertEqual(stats[0]["independent"], 0.0)
        self.assertEqual(field[1], 0.25 * self.d[0])

    def test_weights_bounded(self):
        field, _, stats = combine(self.op, self.ix, self.d, 0.2 * self.ones, 0.1 * self.ones, "C")
        self.assertTrue(field.max() <= max(self.d) and field.min() >= min(self.d))
        self.assertAlmostEqual(stats[0]["direct"], 0.02)
        field, _, stats = combine(self.op, self.ix, self.d, 0.2 * self.ones, 0.1 * self.ones, "Q")
        self.assertEqual(stats[0]["direct"], 0.2)
        self.assertAlmostEqual(field[1], 0.2 * self.d[0])


if __name__ == "__main__":
    unittest.main()
