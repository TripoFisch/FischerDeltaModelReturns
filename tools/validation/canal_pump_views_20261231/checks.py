"""Offline checks on travel, direction, missing data and eligibility."""
import unittest

import numpy as np

from pumps import passage, sample
from pump_archive import CLOCK, START
from verify import observations, trial


class Protocol(unittest.TestCase):
    def test_half_and_full_length(self):
        t = np.arange(7)*900
        half = passage(t,np.full(7,1.),450.)
        full = passage(t,np.full(7,1.),900.)
        self.assertTrue(np.isnan(half[0]) and np.isnan(full[0]))
        np.testing.assert_allclose(half[1:], t[1:]-450.)
        np.testing.assert_allclose(full[1:], t[:-1])

    def test_reversal_and_no_water(self):
        t=np.arange(8)*900
        v=np.asarray([1.,1.,-1.,1.,1.,np.nan,1.,1.])
        at=passage(t,v,600.)
        np.testing.assert_array_equal(np.isfinite(at),[False,True,False,False,True,False,False,True])
        self.assertTrue(np.isnan(passage(t,v,1800.)).all())

    def test_no_extrapolation(self):
        q=sample(np.arange(3.),np.asarray([-.5,.5,1.,1.5,3.]),np.asarray([1.,2.,np.nan]))
        np.testing.assert_allclose(q,[np.nan,1.5,2.,np.nan,np.nan])

    def test_revisions(self):
        def rec(at,t,v):
            return (at,{"a":{"f":{t:v}}},{"a":{"f":[]}})
        x,log=observations([rec(START+4000,START+3600,2.),rec(START+5000,START+3600,5.)],"a","f")
        self.assertEqual(x[0],2.)
        self.assertEqual(len(log["revisions"]),1)
        self.assertTrue(np.isnan(x[1:]).all())
        with self.assertRaises(ValueError):
            observations([rec(START+3000,START+3600,2.)],"a","f")

    def test_required_coverage(self):
        a=np.ones(len(CLOCK))
        b=a.copy()
        self.assertIsNone(trial(a,a+1,b,False)["improves"])
        self.assertTrue(trial(a,a+1,b,True)["improves"])
        b[:68]=np.nan
        self.assertIsNone(trial(a,a+1,b,True)["improves"])
        b[67]=1.
        self.assertTrue(trial(a,a+1,b,True)["improves"])


if __name__=="__main__":
    unittest.main()
