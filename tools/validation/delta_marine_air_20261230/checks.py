"""Independent numerical and clock guards for the marine-weather experiment."""

import sqlite3
import unittest
from datetime import UTC, datetime, timedelta

import numpy as np
from fetch import UNITS
from freeze import contrast, maps, select
from sources import check_time, distance_gate, wind
from verify import match, measurements


class Meteorology(unittest.TestCase):
    def test_signed_distance(self):
        u, v = wind(np.ones(4), [90, 180, 270, 0])
        np.testing.assert_allclose(u, [-1, 0, 1, 0], atol=1e-12)
        np.testing.assert_allclose(v, [0, 1, 0, -1], atol=1e-12)
        hours = np.array([6, 9, 12])
        u = np.zeros(13)
        u[::3] = [2, 2, 2, -2, -2]
        np.testing.assert_allclose(distance_gate(u, hours, 43200), [1, 0.5, 0])
        self.assertEqual(distance_gate(u, np.array([6]), 100)[0], 1)

    def test_bad_hours_or_units(self):
        origin = datetime(2026, 8, 19, tzinfo=UTC)
        times = [(origin + timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M") for h in range(343)]
        h = {k: [1.0] * 343 for k in UNITS}
        h["time"] = times
        row = {
            "utc_offset_seconds": 0,
            "timezone": "GMT",
            "hourly_units": {"time": "iso8601", **UNITS},
            "hourly": h,
        }
        check_time(row, origin)
        times[9] = times[8]
        with self.assertRaises(AssertionError):
            check_time(row, origin)
        times[9] = "2026-08-19T09:00"
        row["hourly_units"]["wind_speed_10m"] = "km/h"
        with self.assertRaises(AssertionError):
            check_time(row, origin)

    def test_clock_median_and_coverage(self):
        rows = {0: (4,), 100: (6,), 1200: (2,), 6000: (3,)}
        exact, record = match(rows, np.array([0, 10800]), 900)
        self.assertEqual(exact[0], 5)
        self.assertTrue(np.isnan(exact[1]))
        self.assertEqual(record["matched"], 1)
        with self.assertRaises(AssertionError):
            match(rows, np.array([0, 900]), 1800)

    def test_weights(self):
        obs = contrast([{0: 14.0, 1: 9.0}, {0: 10.0}, {}], [0, 1])
        np.testing.assert_allclose(obs, [[2.0, -2.0, 0.0], [0.0, 0.0, 0.0]])
        d = np.array([[14.0, 10.0, 10.0], [13.0, 9.0, 9.0]])
        result = maps(d, np.array([9.0, 10.0]), obs, np.ones(2), np.array([0.0, 1.0]), [0, 1])
        np.testing.assert_allclose(result["M"][0], result["I"][0])
        np.testing.assert_allclose(result["M"][1], result["G"][1])
        np.testing.assert_allclose(result["U"][1], [12.0, 8.0, 8.0])
        np.testing.assert_allclose(result["G"].mean(axis=1), [9.0, 10.0])

    def test_repeated_reports_and_issue_cut(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript("""
          CREATE TABLE series (id,source,site,parameter,unit);
          CREATE TABLE obs(series_id,t,value,qualifier,fetched_at);
          INSERT INTO series VALUES (1,'ghcnh','A','air_temperature','degC'),
            (2,'nws','B','air_temperature','degC'), (3,'nws','B','wind_direction','deg'),
            (4,'ghcnh','A','wind_speed','m/s');
          INSERT INTO obs VALUES (1,100,21,NULL,101),(2,100,22,NULL,101),
            (2,101,99,NULL,102),(2,102,23,'bad',103),(2,200,19,NULL,201),
            (3,100,270,NULL,101),(4,100,2,NULL,101);
        """)
        site = {"nws": "B", "ghcnh": "A"}
        data, receipt = select(db, site, "air_temperature", 99, 102)
        self.assertEqual(data, {100: (22.0, "nws", 101)})
        self.assertEqual(receipt, {"duplicates": 1, "rejected": 2})
        self.assertEqual(measurements(db, site, "east", 99, 102)[0], {})
        db.execute("UPDATE series SET unit='degF' WHERE id=1")
        with self.assertRaises(ValueError):
            select(db, site, "air_temperature", 99, 102)


if __name__ == "__main__":
    unittest.main()
