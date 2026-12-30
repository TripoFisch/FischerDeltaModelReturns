"""Offline physical and time-cutoff assertions using no real measurements."""

import sqlite3
import unittest

import numpy as np
from review import gate
from surface import alter, climate, contrast


class CycleChecks(unittest.TestCase):
    def test_coverage_and_causal_samples(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE series(id,source,site,parameter,unit);
            CREATE TABLE obs(series_id,t,value,qualifier,fetched_at);
            INSERT INTO series VALUES(1,'nws','A','air_temperature','degC');
            INSERT INTO series VALUES(2,'ghcnh','B','air_temperature','degC');
        """)
        issue = 7 * 86400
        rows = [(1, issue - i * 86400, 16.0, None, issue + 1) for i in range(4)]
        # Reject a future observation, a flag, late reports from the prior week,
        # an impossible value and a superseded duplicate from the archive.
        rows.extend(
            [
                (1, issue + 1, 4.0, None, issue + 1),
                (1, 86400, 40.0, "flag", issue),
                (1, 0, 20.0, None, 0),
                (1, 2 * 86400, -900.0, None, 0),
                (2, issue, 41.0, None, 0),
            ]
        )
        db.executemany("INSERT INTO obs VALUES(?,?,?,?,?)", rows)
        curve, r = climate(db, {"ghcnh": "B", "nws": "A"}, "air_temperature", issue)
        self.assertEqual(curve, {0: 16.0})
        self.assertEqual((r["n"], r["last"], r["later"]), (4, issue, 4))
        db.execute("DELETE FROM obs WHERE t=?", (issue,))
        short, _ = climate(db, {"nws": "A"}, "air_temperature", issue)
        self.assertEqual(short, {})

    def test_equal_station_and_missing_contrast(self):
        curves = {"a": {0: 1.0, 1: 2.0}, "b": {0: 3.0}, "c": {0: 8.0}}
        d, n = contrast(curves, {"a", "b"})
        self.assertEqual(n, 1)
        self.assertAlmostEqual(d[0], -2.0)
        np.testing.assert_array_equal(d[1:], 0.0)
        d, n = contrast(curves, {"absent"})
        self.assertEqual(n, 0)
        np.testing.assert_array_equal(d, 0.0)

    def test_ramp_cloud_and_saturation(self):
        packet = {
            "issue": 0,
            "start": -900,
            "weather": {
                "air_temperature": [10.0] * 11,
                "dew_point": [9.0] * 11,
                "cloud_cover": [0.9] * 11,
                "wind_speed": [3.0] * 11,
            },
        }
        source = {"air_temperature": -4.0, "dew_point": 2.0, "cloud_cover": 0.2}
        obs = {"contrast": {"W": {f: {"cycle": [x] * 24} for f, x in source.items()}}}
        revised = alter(packet, obs, "W")["weather"]
        self.assertEqual(revised["air_temperature"][:6], [10.0, 10.0, 9.0, 8.0, 7.0, 6.0])
        self.assertEqual(revised["dew_point"][-1], 6.0)
        self.assertEqual(revised["cloud_cover"][-1], 1.0)
        self.assertEqual(revised["wind_speed"], packet["weather"]["wind_speed"])
        self.assertEqual(alter(packet, obs, "A")["weather"]["cloud_cover"], [0.9] * 11)
        self.assertEqual(packet["weather"]["air_temperature"], [10.0] * 11)

    def test_rio_safety_guard(self):
        row = {"TL": 1.0, "base": 0.8, "W": 0.82}
        result = {"lead": {"all": row}, "site": {"RVB": row}, "start": {"date": row}}
        self.assertTrue(gate(result, result, "W", True)["passed"])
        self.assertFalse(gate(result, result, "W", False)["passed"])
        row["W"] = 0.86
        self.assertFalse(gate(result, result, "W", True)["passed"])


if __name__ == "__main__":
    unittest.main()
