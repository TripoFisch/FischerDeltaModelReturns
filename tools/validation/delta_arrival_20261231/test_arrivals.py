"""Physical limits of a lagged, pre-issue change."""
import unittest
import numpy as np

from arrivals import CLOCK,agreed,cleaned,combine,incoming,lag_fit,stable


class ArrivalCheck(unittest.TestCase):
    def test_constant_no_match(self):
        flat=np.ones(len(CLOCK))
        self.assertIsNone(lag_fit(flat,flat,1))
        self.assertFalse(stable(np.arange(-5,1),np.array([2.,-1.,2.,-1.,-1.,2.])))

    def test_order(self):
        rng=np.random.default_rng(453)
        src=rng.normal(size=len(CLOCK))
        dst=np.roll(src,16)*.5
        fitted=lag_fit(src,dst,2)
        self.assertEqual(fitted["lag"],16)
        self.assertAlmostEqual(fitted["gain"],.5)
        self.assertTrue(fitted["qualified"])
        self.assertFalse(fitted['veto'])
        reverse=lag_fit(src,-dst,2)
        self.assertTrue(reverse["qualified"] and reverse["veto"])
        v=combine({},np.arange(1,81),-1.,20.,np.full(80,20.),src,reverse)
        self.assertTrue(np.any(v["unguarded"]!=v["phaseClock"]))
        np.testing.assert_array_equal(v["travel"],v["phaseClock"])

    def test_arriving_and_disagreement(self):
        source=(CLOCK>=-4).astype(float)
        delta=incoming(source,8,.7,-1,np.arange(1,9))
        np.testing.assert_array_equal(delta[:3],0.)
        np.testing.assert_allclose(delta[3:],.7)
        np.testing.assert_array_equal(agreed(np.array([[3.,-2.],[4.,1.],[2.,5.]])),[2.,0.])

    def test_unsupported_clock(self):
        t=np.array([-10,-9,-8,-5,-4,-3])
        clean=cleaned(t,t.astype(float))
        self.assertTrue(np.isnan(clean[-8]))
        with self.assertRaises(ValueError):
            cleaned(t+10,t)
        with self.assertRaises(ValueError):
            incoming(clean,4,1.,1.,np.arange(5))

    def test_protected_return(self):
        prior=np.full(80,10.)
        result=combine({},np.arange(1,81),-2.,15.,prior)
        for x in result.values():
            np.testing.assert_array_equal(x[:25],15.)
            np.testing.assert_array_equal(x[49:],10.)


if __name__=="__main__":
    unittest.main()
