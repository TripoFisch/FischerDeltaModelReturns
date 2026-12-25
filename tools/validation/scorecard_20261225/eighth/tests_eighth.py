"""Focused physics, paired comparison and independent data guards."""

import unittest
from unittest.mock import patch

import gates
import numpy as np
import rhine
import strait
from tests_seventh import Pair

import basins
import coastal
import ebb
import intrusion
import periods
import ranking
import recheck


class Tests(unittest.TestCase):
    def test_survey(self):
        s = ebb.spaced(strait.LINE)
        np.testing.assert_allclose(s[6], strait.LINE[6])
        from support import DATA

        dem = strait.Built(DATA / "survey.pmtiles")
        self.addCleanup(dem.r._f.close)
        with (
            patch.object(strait, "LINE", s),
            patch.object(strait, "Built", return_value=dem),
        ):
            rows = strait.profiles()
        self.assertEqual(set(rows), set(range(18, 29)))
        self.assertTrue(all(r["section"][3] == 2000 for r in rows.values()))

    def test_port_area(self):
        for layout in ("city", "compact", "outer", "botlek"):
            cells, faces, _ = rhine.network(True)
            end = len(cells)
            area = basins.connect(cells, faces, layout)
            self.assertAlmostEqual(area, 10696359, places=5)
            self.assertAlmostEqual(
                sum(c[1][0] * c[3] for c in cells[end:]), area, places=5
            )
            self.assertTrue(
                all(a != b and a < len(cells) and b < len(cells) for a, b, *_ in faces)
            )

    def test_conservative(self):
        for mode in ("unequal", "bottom", "slip", "variance", "energy"):
            b = Pair()
            lengths = np.array([500.0, 1000.0])
            method = intrusion.Intrusion([(k,) for k in lengths], [(0, 1, 750)], mode)

            def mass(b=b, lengths=lengths):
                return (np.array(b.areas()) * b.s * lengths[:, None]).sum(0)

            before = mass()
            diag = {"mixing_error": 0.0}
            method.apply(b, 600, diag)
            np.testing.assert_allclose(mass(), before, rtol=1e-12)
            self.assertLess(diag["mixing_error"], 1e-10)
            self.assertTrue(np.all(np.asarray(b.s)[0] < np.asarray(b.s)[1]))

    def test_no_transport_for_uniform_salt(self):
        b = Pair()
        b.s = [[1.0, 1.0, 1.0], [1.0, 1.0, 1.0]]
        method = intrusion.Intrusion([(500.0,), (750.0,)], [(0, 1, 625)], "unequal")
        method.apply(b, 600, {"mixing_error": 0.0})
        np.testing.assert_allclose(b.s, 1.0)

    def test_reversal(self):
        def simulate(sign):
            b = Pair()
            b.velocities = lambda: [[sign] * 3]
            owners = np.array([0, 1]), np.array([0, 0]), np.ones(2)
            initial = (np.array(b.areas()) * b.s).sum(1)
            ebb.closure(
                b, 900, slice(0, 2), owners, "surface", {"mixing_error": 0.0}, None
            )
            np.testing.assert_allclose((np.array(b.areas()) * b.s).sum(1), initial)
            return b.s[0][0]

        self.assertAlmostEqual(simulate(-1.0), 1.0)
        self.assertGreater(simulate(1.0), 1.0)

    def test_clock(self):
        t = [[0, 72, 44, 36, 75, 76]]
        u = [[0, 72, 44, 45, 75, 94]]
        self.assertEqual(ranking.phase_pairs(t, u), ([80], [10]))
        with self.assertRaises(AssertionError):
            ranking.phase_pairs(t, [[0, 72, 45, 45, 75, 94]])

    def test_coast(self):
        r = coastal.assess()
        self.assertEqual(len(r), 13)
        self.assertEqual(set(r["faces_sandy_8"]["sites"]), {"01407081", "01406710"})
        for k in r["faces_sandy_8"]["sites"]:
            a, b = [r[m + "_sandy_8"]["sites"][k] for m in ("faces", "halfstep")]
            self.assertLess(abs(a["delta_m"] - b["delta_m"]), 0.001)

    def test_tide_gap(self):
        import bay_data
        import external

        with periods.source("bay", "mar24bay"), external.inputs():
            dates = bay_data.clock("mar24bay")
            with self.assertRaises(AssertionError):
                bay_data.tide("mar24bay", "9414290", dates)

    def test_protocol(self):
        result = recheck.evaluate()
        self.assertEqual(result, gates.read("decisions"))
        self.assertEqual(result["benicia_development"]["beats_original"], 36)
        self.assertIn("sep25bay target", result["benicia"]["misses"])
        self.assertEqual(result["preferred"]["benicia"], "energy")
        self.assertEqual(result["rotterdam"]["overall"]["development"][0], 142)
        for k, previous in (("benicia", "energy"), ("rotterdam", "local")):
            self.assertEqual(result[k]["qualified"], result["preferred"][k] != previous)
