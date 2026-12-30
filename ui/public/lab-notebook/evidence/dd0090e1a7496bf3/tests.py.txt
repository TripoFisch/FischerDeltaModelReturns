"""Test receiving direction, support, thermal balance and attribution arithmetic."""

import unittest
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import origin
from check_cases import level_errors
from intervals import split
from review_origins import difference, heat_match
from scaling import classify, terms


class Origins(unittest.TestCase):
    def test_positive_parts(self):
        q = np.array([10.0, -5.0, 0.0, -5.0, 3.0, -1.0])
        z = origin.restrict(np.array([0.25, -1.0]), q)
        np.testing.assert_array_equal(z, [0.25, 0.0, 0.0, 0.0, -1.0, 0.0])
        self.assertAlmostEqual(z @ q, -0.5)
        with self.assertRaises(AssertionError):
            origin.restrict([1], q)

    def test_daily_energy(self):
        v = np.arange(96, dtype=float) + 1.0
        z = np.concatenate((np.full(48, 18.0), np.full(48, 20.0)))
        z[:15] = np.nan
        rows, daily, fine = origin.measured(v, z, np.full(96, 19.0))
        self.assertEqual(rows[0]["receiving"], 81)
        self.assertEqual(fine[-1], 1.0)
        self.assertEqual(fine[15], -1.0)
        np.testing.assert_array_equal(fine[:15], daily[:15])
        self.assertAlmostEqual(v @ daily, v @ fine, places=9)
        self.assertGreater(v @ abs(fine), v @ abs(daily))

    def test_no_support(self):
        v = np.ones(96)
        z = np.full(96, 18.0)
        for wet, readings in ((v, np.where(np.arange(96) < 70, 18.0, np.nan)), (v * 0, z), (v[:47], z[:47])):
            rows, daily, fine = origin.measured(wet, readings, np.full_like(wet, 15.0))
            self.assertIsNone(rows[0]["delta"])
            np.testing.assert_array_equal(daily, 0.0)
            np.testing.assert_array_equal(fine, 0.0)

    def test_signed_balance(self):
        a = {"signed_J": [1.0e3, 0.0], "gross_J": [1.0e3, 1.0e6]}
        b = {"signed_J": [1.0e3, 1.0e-4], "gross_J": [2.0e3, 9.0e5]}
        self.assertAlmostEqual(heat_match(a, b), 1.0e-10, places=15)
        b["signed_J"][0] = -1.0e3
        self.assertAlmostEqual(heat_match(a, b), 1.0)

    def test_reverse_effect(self):
        y = np.array([1.0, 2.0, np.nan])
        responses = {"daily": np.array([[1.0], [2.0], [3.0]])}
        responses["opposite"] = -responses["daily"]
        data = dict.fromkeys(("base", "pair"), np.zeros((3, 1)))
        x = level_errors(data, y, np.isfinite(y), 0, responses)
        self.assertEqual(x["n"], 2)
        self.assertEqual(x["base"]["daily"], 0.0)
        self.assertEqual(x["base"]["opposite"], 2 * x["base"]["original"])

    def test_omissions(self):
        r = difference([2.0, 2.0, 2.0], [3.0, 2.0, 0.5])
        self.assertEqual(r["wins"], 1)
        self.assertAlmostEqual(r["minimum"], -0.5)
        self.assertGreater(r["gain"], 0.0)

    def test_error_components(self):
        valid = np.ones(201, dtype=bool)
        valid[:20] = False
        valid[100:121] = False
        raw = np.array([1.0, 3.0] * 100 + [8.0]).reshape(-1, 1)
        n, used, result = split(raw, valid, 100)
        self.assertEqual((n, used), (80, 1))
        np.testing.assert_allclose(result, [[5.0, 4.0, 1.0]])

    def test_response_shapes(self):
        for key, x, want in (
            ("help", -0.5, "helpful direction"),
            ("large", -3.0, "excess amplitude"),
            ("away", 0.5, "adverse direction"),
        ):
            with self.subTest(key=key):
                r = terms({"original": 1.0, "daily": abs(1.0 + x), "opposite": abs(1.0 - x)})
                decision = classify([r, r])
                self.assertEqual(decision["label"], want)
                self.assertAlmostEqual(decision["half"], (1.0 + x / 2) ** 2 - 1.0)
                self.assertAlmostEqual(decision["quarter"], (1.0 + x / 4) ** 2 - 1.0)

    def test_future_block(self):
        # Refuse an observation erroneously supplied beyond issue.
        with (
            patch.object(
                origin, "load", side_effect=[{"starts": {"d": {"issue": 1, "cycle": 0}}}, {"d": {}}]
            ),
            patch.object(origin, "connect", return_value=SimpleNamespace(close=lambda: None)),
            patch.object(origin, "readings", return_value={2: (18.0, None)}),
            self.assertRaises(AssertionError),
        ):
            origin.earlier(None, 1, "d", 18.0)


if __name__ == "__main__":
    unittest.main()
