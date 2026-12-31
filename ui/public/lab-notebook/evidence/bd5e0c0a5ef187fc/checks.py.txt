"""Closed forms and publication consistency for the seasonal storage diagnostic."""
import json
from hashlib import sha256
import math
from pathlib import Path
import unittest

import numpy as np
from pulse import transfer,historical,periodic

HERE=Path(__file__).resolve().parent


class ReservoirTest(unittest.TestCase):
    def test_constant(self):
        for stages in (1,2):
            y,m=transfer([3,7,1,2],[1,3,0],[3,1,1],[10,10,10],10,stages)
            np.testing.assert_allclose(y,10.)
            self.assertLess(m["relative"],1.e-14)

    def test_mix(self):
        for n in (1,2):
            y,m=transfer([12,12],[3],[0],[80],20,n)
            self.assertAlmostEqual(y[-1],20.+60.*((3./(3.+12./n))**n))
            self.assertEqual(m["steps"],1)
            self.assertLess(m["relative"],1.e-13)

    def test_reverse(self):
        y,m=transfer([3,7,1,2],[1,3,0],[3,1,1],[100,10,10],10,2)
        self.assertAlmostEqual(m["reverse_m3"],1.5)
        self.assertAlmostEqual(y[1],10.)
        self.assertGreater(y[2],10.)

    def test_gaps(self):
        for n in (1,2):
            y,m=transfer([3,3,3,3],[0,1,1],[0,0,0],[np.nan,np.nan,100],10,n)
            self.assertEqual(m["steps"],1)
            self.assertEqual(y[1],10.)
            self.assertTrue(np.isnan(y[2:]).all())
        t=3600*np.arange(5)
        a=historical(t,np.array([10,np.nan,np.nan,14,15]),t)
        self.assertTrue(np.isnan(a[1:3]).all())
        self.assertEqual(a[0],10.)
        self.assertEqual(a[3],14.)
        x=np.arange(25,dtype=float)
        x[7]=np.nan
        np.testing.assert_allclose(periodic(x,np.array([7,32])),[7,7])
        x[6]=np.nan
        with self.assertRaises(ValueError):
            periodic(x,np.array([6]))

    def test_reproducible_evidence(self):
        for mode in ("prediction","diagnostic"):
            r=json.loads((HERE/(mode+".json")).read_bytes())
            self.assertEqual(r["mode"],mode)
            self.assertEqual(len(r["results"]),16 if mode=="prediction" else 8)
            self.assertEqual(r["observed"] is None,mode=="prediction")
            for case,item in r["cases"].items():
                self.assertEqual(item["script"],sha256((HERE/"transit.py").read_bytes()).hexdigest())
                self.assertEqual(item["operator"],sha256((HERE/"pulse.py").read_bytes()).hexdigest())
                if r["observed"]:
                    s=r["observed"]["sources"][case]
                    self.assertGreaterEqual(s["response"]["acquired"],
                        json.loads((HERE/"prediction.json").read_bytes())["sealed"])
                for b in item["balances"].values():
                    self.assertLess(b["relative"],1.e-9)
                    if mode=="prediction":
                        self.assertEqual(b["steps"],b["expected"])
            for name,item in r["results"].items():
                for dates,score in ((item["eligible"],"eligible_scores"),(list(r["cases"]),"all_starts")):
                    rows=[item["starts"][d] for d in dates]
                    n=sum(x["samples"] for x in rows)
                    expected=math.sqrt(sum(x["samples"]*x["rms"]**2 for x in rows)/n)
                    self.assertEqual(n,item[score]["samples"])
                    self.assertAlmostEqual(expected,item[score]["rms"],places=8)
                self.assertEqual(len(item["controls"]),4)
                self.assertFalse(item["passes_all"])
                self.assertEqual(sum(b["candidate"]["samples"] for b in item["leads"].values()),
                                 item["all_starts"]["samples"])


if __name__=="__main__":
    unittest.main()
