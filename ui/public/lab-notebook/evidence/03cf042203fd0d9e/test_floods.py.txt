"""Synthetic timing, missing-data and numerical regression checks."""
import csv
import hashlib
from pathlib import Path
import tempfile
import unittest

import numpy as np

import floods as f
import routing


class Tests(unittest.TestCase):
    def test_clock_tie(self):
        b = .028316846592
        q = 3*b
        y = np.array([b, (q+b)/2, q, b, b])
        self.assertEqual(f.clocks(y, b, 0., 1)["first"], routing.timing(y, b)[0])
        self.assertEqual(f.clocks(y, b, 0., 1)["first"], 2.)

    def test_clock_switch(self):
        q = np.zeros(72)
        q[4:8] = [3., 6., 7., 2.]
        q[40:44] = [4., 6., 10., 0.]
        self.assertEqual(f.clocks(q, 0., 8., 1), dict(first=5., common=42., near=41., peak=42.))
        q[0] = 11.
        self.assertTrue(all(x is None for x in f.clocks(q, 0., 8., 1).values()))

    def test_reuse_earlier_screen(self):
        x = np.full(250, 25.)
        x[70:80] += 25.
        x[116:130] += 40.
        y = np.roll(x, 13)
        times = list(routing.eligible(x, y, f.Counter()))
        self.assertEqual(times, [70])
        s = f.event("", x[22:142], y[22:142], 1)
        previous = routing.event(x, y, 70)
        for k, v in s["methods"].items():
            for field in ("rmse", "mae", "volumeError", "clipVolume", "balance"):
                self.assertAlmostEqual(v[field], previous["methods"][k][field])
        y[95] = np.nan
        self.assertFalse(list(routing.eligible(x, y, f.Counter())))

    def test_quarter_hour_conservation(self):
        q = np.full(480, 5.)
        q[195:325] = 240.
        s = f.event("", q, np.roll(q, 52), 4)
        self.assertEqual(s["methods"]["fixed"]["rmse"], 0.)
        for k, v in s["methods"].items():
            self.assertLess(abs(v["balance"]), 1e-5)

    def test_malformed_inputs(self):
        site, year = "11451800", 2015
        row = dict(monitoring_location_id="USGS-"+site, parameter_code="00060", statistic_id="00011",
                   unit_of_measure="ft^3/s", approval_status="Approved", qualifier="", value="10",
                   time="2015-10-01 00:00:00+00:00")
        rows = [row, dict(row, value="15"), dict(row, time="2015-10-01 00:15:00+00:00", qualifier="e"),
                dict(row, time="2015-10-01 00:30:00+00:00"), dict(row, time="2015-10-01 00:43:00+00:00")]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/f"{site}-{year}.csv"
            with path.open("w", newline="") as out:
                w = csv.DictWriter(out, list(row))
                w.writeheader()
                w.writerows(rows)
            receipts = {(site, year): dict(n=len(rows), sha256=hashlib.sha256(path.read_bytes()).hexdigest())}
            x, c = f.load_year(Path(folder), site, year, receipts)
            self.assertEqual((c["usable"], c["duplicate"], c["flagged"], c["offGrid"]), (1, 1, 1, 1))
            self.assertAlmostEqual(x[2], .28316846592)
            path.write_text("changed")
            with self.assertRaises(ValueError):
                f.load_year(Path(folder), site, year, receipts)


if __name__ == "__main__":
    unittest.main()
