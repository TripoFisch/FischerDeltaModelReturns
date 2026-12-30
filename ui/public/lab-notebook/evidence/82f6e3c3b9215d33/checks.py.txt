"""Small offline identities and aggregate checks. Run as a script, no archive required."""
import json
import unittest
from pathlib import Path

import numpy as np

from cross import compare
from diagnose import daily, lead_days, uncertainty
from read_thermometers import END, ISSUE, SITES, STEP
from score import check_mapping


def report(file):
    return json.loads(Path(__file__).with_name(file).read_bytes())


class Checks(unittest.TestCase):
    def test_issue_and_day_edges(self):
        rows = np.array([[t, 11., 10., 9.] for t in (ISSUE+STEP, ISSUE+86400, ISSUE+86400+STEP, END)])
        self.assertEqual(lead_days(rows).tolist(), [0, 0, 1, 13])
        summary = daily(rows, 1)
        self.assertEqual(summary[0]['n'], 2)
        self.assertEqual(summary[-1]['expected'], 80)
        self.assertEqual(sum(x['expected'] for x in summary), 1328)
        self.assertEqual(summary[2]['n'], 0)
        self.assertNotIn("rmse", summary[2])

    def test_changing_receipt_order_breaks_the_join(self):
        mapping = report("channel_ids.json")
        check_mapping(mapping)
        mapping[0], mapping[1] = mapping[1], mapping[0]
        with self.assertRaises(ValueError):
            check_mapping(mapping)

    def test_cannot_compare_mismatched_clocks_or_readings(self):
        a = np.array([[ISSUE + j*86400, 11., 9., 8.] for j in range(1, 14)], dtype=float)
        b = a.copy()
        b[:, 2] += 1.
        self.assertEqual(compare(a, b)["sensitivity"], [1., 1., 1.])
        self.assertEqual(uncertainty(a), [1., 1., 1.])
        for k in (0, 1, 3):
            broken = b.copy()
            broken[2, k] += 1
            with self.assertRaises(ValueError):
                compare(a, broken)

    def test_thermometers_and_long_gaps(self):
        receipt = report("thermometers-inputs.json")
        observed = report("thermometers.json")
        geometry = report("locations.json")
        self.assertEqual(set(SITES), set(observed["stations"]))
        for site, ch in SITES.items():
            source = receipt["sites"][site]
            self.assertEqual((source["unit"], source["channel"]), ("degC", ch))
            self.assertEqual(geometry["sites"][site]["nearest"], ch)
            self.assertLess(geometry["sites"][site]["distance_m"], 1000)
            r = observed["stations"][site]
            self.assertEqual(r["cold"], r["n"])
            self.assertEqual(sum(d["n"] for d in r["days"]), r["n"])
            self.assertLessEqual(int(r["prior"]["t"]), ISSUE)
            self.assertGreater(int(r["prior"]["fetched_at"]), ISSUE)
        self.assertEqual(observed["pooled"]["n"], 6571)
        self.assertEqual(sum(d["expected"] for d in observed["days"]), 7968)
        for key in ("held", "rmse"):
            square = sum(x[key]**2*x["n"] for x in observed["stations"].values())
            self.assertAlmostEqual(square, observed["pooled"][key]**2 * 6571, places=6)

    def test_crossed_weather_keeps_support_and_controls(self):
        exp = report("weather-contrasts.json")
        self.assertEqual(exp["runs"]["original-held"]["metrics"]["pooled"]["all"],
                         report("thermometers.json")["pooled"])
        for law in ("original", "lake"):
            a, b = [exp["runs"][law + "-" + kind] for kind in ("held", "observed")]
            self.assertEqual(a["prior_sha256"], b["prior_sha256"])
            self.assertEqual(a["budget"]["in"], b["budget"]["in"])
            self.assertLess(max(r["budget"]["relative_error"] for r in (a, b)), 1e-7)
            for info in b["weather"].values():
                self.assertEqual(info["exact"] + info["interpolated"], 1328)
                self.assertEqual(info["gaps_or_extension"], 0)
            for site in SITES:
                self.assertEqual(a["metrics"][site]["all"]["held"], b["metrics"][site]["all"]["held"])
                self.assertEqual(a["metrics"][site]["all"]["n"], b["metrics"][site]["all"]["n"])
            difference = a["metrics"]["pooled"]["all"]["rmse"] - b["metrics"]["pooled"]["all"]["rmse"]
            key = law + "-held_to_" + law + "-observed"
            self.assertAlmostEqual(exp["contrasts"][key]["pooled"]["rmse_reduction"], difference)
        self.assertEqual(exp["runs"]["original-observed"]["weather"], exp["runs"]["lake-observed"]["weather"])


if __name__ == "__main__":
    unittest.main()
