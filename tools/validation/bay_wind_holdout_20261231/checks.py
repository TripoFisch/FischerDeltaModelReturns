"""Small offline checks for the documented timing, data and forecast conventions."""
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from observe import digest, rows, save
from score import (ANCHOR, ARMS, BUOYS, CLOCK, END, HEIGHTS, HOUR, SWITCH, decision, evaluate,
                   ledger, locked, pairs, summary, vector)


def constant(value):
    x = np.broadcast_to(value, (337,2)).tolist()
    return dict(forecast={k:x for k in ARMS},
                persistence={"WSPD":3.,"WSPD10":4.,"WDIR":0.},
                measured=ANCHOR-HOUR, offset_m=10.)


class Protocol(unittest.TestCase):
    def test_clockwise_from_north(self):
        observed = vector([2.,2.,2.,2.], [0.,90.,180.,270.])
        np.testing.assert_allclose(observed, [[0.,-2.],[-2.,0.],[0.,2.],[2.,0.]], atol=1.e-12)
        measurements = vector([4.,4.],[359.,359.])
        estimates = {"shift":vector([4.,4.],[1.,1.]), "calm":vector([4.,1.],[359.,90.])}
        r = summary(measurements, estimates)
        self.assertEqual(r["direction_count"],1)
        self.assertAlmostEqual(r["results"]["shift"]["clockwise_bias_deg"],2.,places=9)
        self.assertAlmostEqual(r["results"]["shift"]["bearing_mae_deg"],2.,places=9)

    def test_vintage(self):
        t = ANCHOR+HOUR
        p = {"WSPD":3., "WDIR":0., "WSPD10":4.}
        q = dict(p, WDIR=180.)
        events = [(t-5,{"x":{t:q}}), (t+5,{"x":{ANCHOR:q,t:p,t+1:{"WSPD":3.}}}),
                  (t+9,{"x":{t:q}}), (t+12,{"x":{t:q}}),(END+1,{"x":{END+1:q}})]
        accepted, revised, invalid = ledger("x",events,"WSPD10")
        self.assertEqual(list(accepted), [t])
        self.assertEqual(accepted[t]["bearing"], 0.)
        self.assertEqual(len(revised),1)
        self.assertEqual(invalid,[t+1])

    def test_days(self):
        t = SWITCH+HOUR
        rec = {s:{"speed":4., "bearing":0.} for s in (ANCHOR,SWITCH,t-300,t,END,END+1)}
        result = evaluate(constant([0.,-4.]),rec,"WSPD10",END+1)
        self.assertEqual(result["hourly"]["native"]["samples"],1)
        self.assertEqual(result["hourly"]["changed"]["samples"],2)
        self.assertEqual(result["actual_times"]["changed"]["samples"],3)
        self.assertEqual(result["days"][2]["changed"]["samples"],1)
        self.assertEqual(result["days"][2]["native"]["samples"],1)
        self.assertEqual(result["days"][14]["changed"]["samples"],1)
        self.assertEqual(result["hourly"]["changed"]["expected_hours"],291)
        self.assertEqual(result["hourly"]["changed"]["reporting_hours"],2)
        self.assertEqual(HEIGHTS,("WSPD10","WSPD"))

    def test_forecast_only_interpolation(self):
        p = constant([2.,-4.])
        for k in ARMS:
            p["forecast"][k][0] = [-2.,-4.]
        obs = {ANCHOR+HOUR//2:{"speed":4.,"bearing":0.}}
        m = pairs(p, obs, "WSPD10", ANCHOR, SWITCH, False, END)
        self.assertAlmostEqual(m["results"]["direct"]["vector_rmse_m_s"],0.,places=10)
        n = pairs(p, obs, "WSPD10", ANCHOR, SWITCH, True, END)
        self.assertEqual(n["samples"],0)

    def test_no_early_or_partial_decision(self):
        sample = evaluate(constant([0.,-3.]), {}, "WSPD10", END)
        report = {site:{"WSPD10":sample} for site in BUOYS}
        self.assertEqual(decision(report,END-1)["status"],"pending")
        self.assertEqual(decision(report,END)["status"],"incomplete")
        p = constant([0.,-3.])
        p["forecast"]["control"] = [[3.,0.]]*337
        obs = {int(t):{"speed":3.,"bearing":0.} for t in CLOCK[-233:]}
        sample = evaluate(p,obs,"WSPD10",END)
        report = {site:{"WSPD10":sample} for site in BUOYS}
        first = decision(report,END)
        self.assertTrue(first["lower_both_metrics_both_sites"]["direct"])
        report[BUOYS[0]]["WSPD10"]["hourly"]["changed"]["direction_count"] = 232
        self.assertEqual(decision(report,END)["status"],"incomplete")
        report[BUOYS[0]]["WSPD10"]["hourly"]["changed"]["samples"] = 232
        self.assertEqual(decision(report,END)["status"],"incomplete")

    def test_missing_speed_and_conflict(self):
        lines = (b"#YY MM DD hh mm WSPD WDIR\n#yr mo dy hr mn m/s degT\n"
                 b"2026 12 31 07 00 MM 240\n")
        self.assertIsNone(rows(lines,"standard")[ANCHOR+HOUR]["WSPD"])
        with self.assertRaises(ValueError):
            rows(lines+b"2026 12 31 07 00 4.5 240\n","standard")

    def test_tamper_and_late_seal(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            file = folder/"station-forecast.json"
            point = constant([0.,-4.])
            save(file,dict(points={site:point for site in BUOYS}, anchor=ANCHOR, last_native=SWITCH,
                           persisted_at=ANCHOR-300, hours=CLOCK.tolist()))
            code = {}
            for name in ("observe.py","score.py"):
                (folder/name).write_bytes(b"test")
                code[name]=digest(b"test")
            record = dict(code=code,sites_sha256=digest(file.read_bytes()),
                          anchor=ANCHOR, frozen_at=ANCHOR-60)
            receipt = folder/"weather-lock.json"
            save(receipt,record)
            locked(folder,folder)
            file.write_bytes(file.read_bytes()+b" ")
            with self.assertRaisesRegex(ValueError,"changed forecast"):
                locked(folder,folder)
            receipt.write_text(json.dumps(dict(record,frozen_at=ANCHOR)))
            with self.assertRaisesRegex(ValueError,"late trial"):
                locked(folder,folder)


if __name__ == "__main__":
    unittest.main()
