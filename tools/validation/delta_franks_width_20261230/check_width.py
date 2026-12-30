"""Limits of wet-width measurements, path selection and conservative bed assignment."""

import json
import unittest
from pathlib import Path

import numpy as np
from replay import digest
from routes import ROUTES, trace
from support import account
from width import MODES, grow, span

HERE = Path(__file__).resolve().parent


class Tests(unittest.TestCase):
    def test_span(self):
        wet = np.array([False, False, True, True, True, False, True])
        r = span(wet, np.ones(7), wet)
        self.assertEqual(r["span_m"], 30.0)
        self.assertFalse(r["censored"] or r["axis_dry"])
        q = span(~wet, np.ones(7), wet)
        self.assertTrue(q["censored"] and q["axis_dry"])
        self.assertEqual(q["offset_m"], -20)
        self.assertTrue(span(wet & ~wet, np.ones(7), wet)["dry"])

    def test_grow(self):
        ix = np.array([1, 2, 4, 5, 6, 7])
        iy = np.zeros_like(ix)
        dist = np.arange(6)
        take = grow(iy, ix, dist, ix > 0, 9)
        np.testing.assert_array_equal(ix[take], [4, 5, 6, 7])
        self.assertEqual(len(grow(iy, ix, dist, ix < 0, 7)), 0)
        self.assertEqual(len(grow(iy, ix, dist, ix > 0, 2)), 2)

    def test_barrier(self):
        v = np.eye(3, dtype=float)
        for mode in ROUTES:
            with self.assertRaises(ValueError):
                trace(v, (0, 0), (2, 2), mode)
            with self.assertRaises(ValueError):
                trace(v, (1, 0), (1, 1), mode)

    def test_resistance(self):
        v = np.ones((7, 11))
        v[1, :] = 8.0
        a, b = trace(v, (2, 0), (2, 10), "deep")
        self.assertIn(1, a)
        c, d = trace(v, (2, 0), (2, 10), "short")
        self.assertTrue(np.all(c == 2))
        self.assertGreater(v[a, b].mean(), v[c, d].mean())

    def test_surveys(self):
        results = json.loads((HERE / "support.json").read_bytes())
        for tag in ("geometry", *ROUTES):
            source = json.loads((HERE / (tag + ".json")).read_bytes())
            self.assertEqual(account(source), results[tag])
            for entry in source["allocation"].values():
                self.assertFalse(entry["touches_frame"])
                self.assertLessEqual(
                    abs(entry["area_m2"] - source["receipt"]["pool_m2"]), 50.0
                )
                for ch in entry["channels"].values():
                    for cell in ch:
                        self.assertLessEqual(cell["taken_m2"], cell["target_m2"] + 50.0)
        root = json.loads((HERE / "geometry.json").read_bytes())["profiles"]
        for b, r in root["agree"].items():
            for j, t in enumerate(r):
                for m in ("channel", "pool"):
                    self.assertLessEqual(t["samples"], root[m][b][j]["samples"])
                self.assertLessEqual(root["unheard"][b][j]["samples"], t["samples"])

    def test_evidence(self):
        values = json.loads((HERE / "results.json").read_bytes())
        n = sum(
            r["observations"]["measured"]
            for d in values.values()
            for r in d["sites"].values()
        )
        self.assertEqual(n, 17745)
        for v in values.values():
            for mode in MODES + ROUTES:
                r = v["ledger"][mode]
                self.assertEqual(r["issue"], v["ledger"]["original"]["issue"])
                self.assertLess(r["closure"]["relative_error"], 1.0e-7)
                s = r["closure"]["shelf"]
                path = HERE / ((mode if mode in ROUTES else "geometry") + ".json")
                self.assertEqual(digest(path), s["profile_sha256"])
                self.assertLessEqual(s["max_overrun_m2"], 1.0e-6)
                self.assertGreaterEqual(s["min_concentration"], 0.0)
                for b in s["areas"].values():
                    for k in ("area", "flow_share", "volume_share"):
                        self.assertAlmostEqual(1.0, sum(b[k]))
                    np.testing.assert_allclose(
                        np.subtract(b["deposited_kg"], b["eroded_kg"]),
                        b["gain_kg"],
                        atol=1.0e-6,
                        rtol=0.0,
                    )


if __name__ == "__main__":
    unittest.main()
