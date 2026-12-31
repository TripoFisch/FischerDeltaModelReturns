import unittest
import numpy as np

from turnover import response,offsets


class Trial(unittest.TestCase):
    def test_steady(self):
        for n in (1,2):
            y,p=response([50.,50.,50.],[10.,10.],[0.,0.],n)
            self.assertLess(p["relative"],1.e-14)
            self.assertGreater(y[2],y[1])
            self.assertAlmostEqual(y[1],10./60. if n==1 else (10./35.)**2)

    def test_reverse(self):
        y,p=response([20.,40.,25.],[2.,0.],[18.,0.],2)
        self.assertEqual(p["reverse_m3"],8.)
        self.assertEqual(p["extra_m3"],0.)
        self.assertEqual(y[1],0.)
        self.assertGreater(y[2],0.)
        self.assertLess(p["relative"],1.e-14)

    def test_volume(self):
        for n in (1,2):
            y,p=response([50.,55.,42.],[0.,0.],[0.,0.],n)
            self.assertEqual(p["extra_m3"],5.)
            np.testing.assert_array_equal(y,[0.,0.,0.])

    def test_flags_and_support(self):
        z=np.zeros(25)
        x=np.arange(25,dtype=float)
        x[:8]=np.nan
        self.assertIsNone(offsets(x,z,np.ones(25))["time"])
        x[7]=7
        self.assertEqual(offsets(x,z,z)["time"],15.5)
        self.assertIsNone(offsets(x,z,z)["volume"])
        self.assertIsNone(offsets(x,z,np.ones(25))["volume"])
        self.assertEqual(offsets(x,z,np.r_[np.zeros(7),np.ones(18)])["volume"],15.5)

    def test_bad_water(self):
        for n in (1,2):
            with self.assertRaises(ValueError):
                response([1.,2.],[-1.],[0.],n)
            with self.assertRaises(ValueError):
                response([1.,0.],[0.],[0.],n)


if __name__=="__main__":
    unittest.main()
