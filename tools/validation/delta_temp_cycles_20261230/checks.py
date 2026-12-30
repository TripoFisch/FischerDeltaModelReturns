"""Standalone unit and report tests. No observation database required."""

import json
import unittest
import numpy as np
import agreement
import handoff
import inflow
import parcels
import rhythm
import waves
from clock_scores import DT, HOUR, HERE


def read(key):
    return json.loads((HERE / (key + ".json")).read_bytes())


class Checks(unittest.TestCase):
    def setUp(self):
        self.times = np.arange(1 - 672, 401) * DT
        self.met = np.zeros((len(self.times), 5))
        self.met[:, 0] = 18.0
        self.met[:, 1] = 12.0
        self.met[:, 2] = 2.0
        self.past = {
            int(t): float(v)
            for t, v in zip(
                self.times[:672],
                18.0 + waves.basis(self.times[:672])[:, 2:6] @ [0.5, 0.26, 0.15, -0.08],
            )
        }

    def test_fit(self):
        c, _ = waves.fit(self.past, 0)
        np.testing.assert_allclose(c, [18, 0, 0.5, 0.26, 0.15, -0.08], atol=1.0e-10)
        self.assertIsNone(waves.fit({0: 18.0}, 0)[0])
        with self.assertRaises(AssertionError):
            waves.fit({**self.past, DT: 18.0}, 0)

    def test_edges(self):
        t = self.times[672:]
        y = t / 3600.0
        levels = waves.smooth(t, y)
        self.assertAlmostEqual(levels[0], np.mean(y[:100]))
        self.assertAlmostEqual(levels[-1], np.mean(y[-100:]))
        self.assertAlmostEqual(levels[180], y[180])
        with self.assertRaises(AssertionError):
            waves.smooth(t[1:], y[1:])

    def test_handoff(self):
        t = self.times[672:]
        y = np.full(t.shape, 20.0)
        p = {int(s): 18.0 for s in self.times[572:672]}
        pred, d = handoff.apply(0, t, p, 18.0, y, 18.0, y)
        self.assertIsNone(d["coefficient"])
        self.assertAlmostEqual(pred["linear"][0], 18.02)
        self.assertAlmostEqual(pred["linear"][99], 20.0)
        np.testing.assert_array_equal(pred["linear"], pred["correlation"])
        with self.assertRaises(AssertionError):
            handoff.apply(0, t, {**p, DT: 17.0}, 18.0, y, 18.0, y)

    def test_bounds(self):
        w, r = parcels.bounded(np.array([1.0000001, 0.5, -0.0000001] + [1.0] * 800))
        self.assertEqual(r["clipped"], 2)
        np.testing.assert_array_equal(w[:3], [1.0, 0.5, 0.0])
        for bad in (1.02, -0.011, np.nan):
            with self.assertRaises(AssertionError):
                parcels.bounded(np.array([bad]))

    def test_disagreement(self):
        x = np.array([0.0, 2.0, 2.0, -2.0])
        y = np.array([0.0, 2.0, 0.0, 2.0])
        np.testing.assert_allclose(agreement.fraction(x, y), [0.0, 1.0, 0.5, 0.2])
        np.testing.assert_allclose(
            agreement.fraction(10 * x, 10 * y), [0.0, 1.0, 0.5, 0.2]
        )

    def test_boundary_cutoff(self):
        for method in (inflow.predict, rhythm.predict):
            out, _ = method(self.times, self.met, {0: (18.0, 0)}, 18.0)
            np.testing.assert_array_equal(out, np.full_like(out, 18.0))
            with self.assertRaises(AssertionError):
                method(self.times, self.met, {DT: (18.0, 0)}, 18.0)

    def test_boundary_waves(self):
        out, report = rhythm.predict(
            self.times, self.met, {s: (v, 0) for s, v in self.past.items()}, 18.0
        )
        self.assertTrue(report["both"])
        forecast = waves.basis(self.times[672:])[:, 2:] @ [0.5, 0.26, 0.15, -0.08]
        reference = np.mean([v for s, v in self.past.items() if -25 * HOUR < s])
        np.testing.assert_allclose(
            out[:, 2], 18.0 + forecast - (reference - 18.0), atol=1e-10
        )
        np.testing.assert_allclose(out[:96, 1], out[96:192, 1], atol=1e-10)

    def test_reports(self):
        p = read("parcels")
        for k in ("handoff", "waves", "agreement"):
            r = read(k)
            self.assertEqual(r["summary"]["all"]["n"], 50345)
            self.assertEqual(r["daily"]["all"]["days"], 514)
            for n in ("hold", "eligible", "change", "base"):
                self.assertEqual(
                    r["summary"]["all"]["equal"][n], p["summary"]["all"]["equal"][n]
                )
        for n, other in (("linear", "handoff"), ("initial", "agreement")):
            for key, v in read(other)["records"].items():
                for s, row in v["all"].items():
                    self.assertAlmostEqual(
                        row[n]["rmse"], p["records"][key]["all"][s][n]["rmse"]
                    )
        self.assertEqual(read("inflow")["summary"]["all"]["n"], 38581)
        self.assertEqual(
            read("rhythm")["summary"]["all"]["equal"]["constant"],
            read("inflow")["summary"]["all"]["equal"]["constant"],
        )
        self.assertEqual(len(read("source")["daily"]), 514)


if __name__ == "__main__":
    unittest.main()
