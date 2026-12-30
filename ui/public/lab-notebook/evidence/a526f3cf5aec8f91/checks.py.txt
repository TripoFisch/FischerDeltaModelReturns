"""Synthetic time, error and signal checks. No private source inputs required."""

import json
from pathlib import Path
import unittest

import numpy as np
from aligned import trajectory
from clock_scores import DT, HOUR
from delay import past_only
from instrument import estimates, prepare, scan
from interval import measure, classify
from need import scale

ROOT = Path(__file__).resolve().parent


def load(key):
    return json.loads((ROOT / (key + ".json")).read_bytes())


class Stress(unittest.TestCase):
    def test_age(self):
        x = {-DT * i: (16.0, 0) for i in range(101)}
        x[0] = (17.0, 0)
        x[DT] = (99.0, 0)
        self.assertEqual(past_only(x, 0)[0], 17.0)
        self.assertEqual(past_only(x, -DT)[0], 16.0)
        self.assertEqual(past_only(x, 0, robust=True)[0], 16.0)
        self.assertIsNone(past_only({s: r for s, r in x.items() if s < -2 * HOUR}, 0))
        self.assertIsNone(past_only({0: (16.0, 0)}, 0))

    def test_raw_archive_unchanged(self):
        x = {-DT * i: (16.0, 0) for i in range(100)}
        before = x.copy()
        self.assertEqual(past_only(x, 0, offset=1.0)[0], 17.0)
        self.assertEqual(past_only(x, 0, offset=-1.0, robust=True)[0], 16.0)
        self.assertEqual(x, before)

    def test_steps(self):
        a = np.full((2, 100), 15.0)
        a[1, ::2] += 0.05
        centre, spread = prepare(a)
        pred, flag = estimates(a, np.array([16.0, 16.0]), centre, spread)
        self.assertEqual(flag.tolist(), [False, True])
        self.assertAlmostEqual(pred["screen"][0], 16.0)
        self.assertLess(pred["cap"][1], 16.0)
        with self.assertRaises(AssertionError):
            prepare(a[:, :95])

    def test_coherent_step(self):
        warm = np.tile([15.05, 15.0], 50)
        series = np.r_[warm, 15.0, 15.0, 15.0]
        results, total = scan(series)
        self.assertEqual(total, 1)
        self.assertAlmostEqual(results["1.0"]["front"]["hold"]["rmse"], 0.0)
        self.assertAlmostEqual(results["1.0"]["two"]["hold"]["rmse"], 1.0)
        self.assertGreater(results["1.0"]["front"]["screen"]["rmse"], 0.8)
        series[-1] = np.nan
        self.assertFalse(scan(series)[0])

    def test_variance(self):
        np.testing.assert_allclose(
            scale(1.0, np.array([0.0, 1.0, 3.0])), [1.0, 0.5, 0.25]
        )
        self.assertEqual(float(scale(0.0, 0.0)), 0.0)
        with self.assertRaises(AssertionError):
            scale(1.0, np.array([0.0, -1.0]))

    def test_interval_metric(self):
        rows = measure(np.array([0.0, 1.0, 2.0]), 1.0)
        np.testing.assert_allclose(rows, [[1, 2, 2], [1, 2, 2], [0, 2, 12]])

    def test_prior_windows(self):
        def row(k):
            return dict(
                key=k,
                origin=k * 10,
                end=k * 10 + 1,
                site="a",
                band="first",
                time=np.array([k * 10 + 1]),
                previous=np.array([0.1]),
                hold=np.array([0.3]),
                base=np.array([0.4]),
                scale=np.array([2.0]),
            )

        train = [row(i) for i in range(3)]
        test = row(3)
        test["previous"] = np.array([1.0])
        test["scale"] = np.array([100.0])
        result = classify(test, train)
        self.assertEqual(result["scores"]["scale"][0, 0], 1)
        self.assertEqual(result["scores"]["local"][0, 0], 0)
        with self.assertRaises(AssertionError):
            classify(test, train + [row(4)])
        with self.assertRaises(AssertionError):
            classify(test, train[:2])

    def test_forecast_clock(self):
        for first in (1, 3):
            stamps = HOUR * np.arange(first, 34, 3)
            raw = 10.0 + np.zeros(len(stamps))
            at = DT * np.arange(0, 110)
            y = trajectory(at, stamps, raw, 14.0, 17.0)
            self.assertAlmostEqual(y[0], 17.0)
            self.assertAlmostEqual(y[4 * first], 10.0 + 3.0 * (1 - first / 24))
            self.assertGreater(y[1], y[4 * first])
            np.testing.assert_allclose(y[96:], 10.0)
            step = trajectory(at, stamps, raw, 14.0, 17.0, False)
            np.testing.assert_allclose(step[4 * first :], y[4 * first :])

    def test_receipts(self):
        combo = load("combined")
        delay = load("delay")
        self.assertEqual(combo["summary"]["all"]["n"], 50345)
        self.assertAlmostEqual(
            delay["0"]["summary"]["all"]["equal"]["forecast"],
            combo["summary"]["all"]["equal"]["adjusted_P"],
        )
        self.assertTrue(delay["0"]["influence"]["passed"])
        self.assertEqual(
            load("need")["summary"]["all"]["equal"]["previous"],
            combo["summary"]["all"]["equal"]["previous"],
        )
        out = load("interval")
        for method, data in out["overall"].items():
            for split in ("sites", "leads", "dates"):
                for n in ("n", "covered"):
                    self.assertEqual(
                        data[n], sum(v[method][n] for v in out[split].values())
                    )
            self.assertAlmostEqual(data["coverage"], data["covered"] / data["n"])


if __name__ == "__main__":
    unittest.main()
