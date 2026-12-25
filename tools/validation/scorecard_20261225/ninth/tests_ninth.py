"""Check budgets, score clocks, independent station evidence and the decisions."""

import unittest

import numpy as np
from gates import read

import compare
import gradient
import lateral
import recheck
import windows


class ReplayTests(unittest.TestCase):
    def test_tides(self):
        row = [[0, 72, 3, 5, 170, 161]]
        with self.assertRaises(AssertionError):
            compare.phase_pairs(row, [[0, 72, 2, 5, 170, 161]])
        m = compare.peak_metrics(list(zip(row, row)))
        self.assertEqual(m["time"], [20, 20])
        self.assertEqual(m["mae"], [9, 9])
        self.assertEqual(m["bias"], [-9, -9])

    def test_tide_outage(self):
        import bay_data
        import external

        with windows.source("bay", "may24bay"), external.inputs():
            t = bay_data.clock("may24bay")
            self.assertEqual(
                bay_data.gaps(bay_data.noaa("may24bay", "9414290"), t), 432
            )
            with self.assertRaises(AssertionError):
                bay_data.tide("may24bay", "9414290", t)

    def test_exchanges(self):
        a = np.array([[1.0, 2.0], [3.0, 2.0], [5.0, 1.0]])
        s = np.array([[20.0, 20.0], [0.0, 3.0], [5.0, 0.0]])
        initial = (a * s).sum(0)
        lateral.exchange(
            a, s, np.array([0, 0]), np.array([1, 2]), np.array([[2.0, 3.0], [1.0, 4.0]])
        )
        np.testing.assert_allclose(initial, (a * s).sum(0), atol=1e-11)
        self.assertGreaterEqual(s.min(), 0.0)
        self.assertLessEqual(s.max(), 20.0)

    def test_pressure_sign(self):
        pts = np.array([[0.0, 0.0], [10e3, 0.0], [0.0, 10e3], [10e3, 10e3]])
        hpa = np.array([1000.0, 1001.0, 998.0, 999.0])
        np.testing.assert_allclose(
            gradient.gradient(pts, hpa), np.array([-1.0, 2.0]) * 0.01 / 1025, rtol=1e-8
        )
        np.testing.assert_allclose(
            gradient.gradient(pts, hpa * 0 + 980.0), 0.0, atol=1e-12
        )

    def test_coast(self):
        d = read("decisions")["sandy"]
        self.assertTrue(
            all(not x["direction_ok"] for k, x in d.items() if "sandy" in k)
        )
        for mode in ("field-turn-pressure", "field-turn-pressure-advect"):
            for key in ("01407081", "01406710"):
                a, b = [
                    d[mode + m + "_sandy_8"]["sites"][key]["delta_m"]
                    for m in ("", "-half")
                ]
                self.assertLess(abs(a - b), 0.001)
        self.assertLess(read("figure18")["overlap_rmse_m"], 0.02)

    def test_decisions(self):
        r = recheck.evaluate()
        self.assertEqual(read("decisions"), r)
        for region, wins in (("benicia", 48), ("rotterdam", 60)):
            self.assertEqual(r[region]["beats_original"], wins)
            self.assertTrue(r[region]["qualified"])
        self.assertEqual(r["rotterdam"]["overall"]["n"], 196)
        self.assertEqual(r["preferred"]["sandy"], "unchanged")
