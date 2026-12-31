"""A point load has no discharge at rest. A reversed excursion must reverse its response."""
import unittest
import numpy as np
from wet import advance,OPTIONS


class StorageTests(unittest.TestCase):
    def test_signed_tide(self):
        net = dict(codes=np.array([388,389,390,398]),start=np.arange(4),end=np.arange(4)+1,
                   boundary=np.array([1,0,0,0,1],bool),length=np.full(4,3200.),area=np.full(4,360.),
                   width=np.full(4,92.),perimeter=np.full(4,100.),n=np.full(4,.03),abs_flow=np.full(4,120.))
        picks = np.arange(4)
        f = np.array([.5,.2,.85,.5])
        tide = np.sin(np.arange(97)[:,None,None]/13.)*np.full((1,2,2),.34)
        for mode in OPTIONS:
            still,_ = advance(net,np.ones_like(tide),picks,f,mode)
            np.testing.assert_array_equal(still,0.)
            rising,_ = advance(net,tide,picks,f,mode)
            falling,_ = advance(net,-tide,picks,f,mode)
            np.testing.assert_allclose(rising,-falling,atol=1.e-9)
            if mode=="static":
                np.testing.assert_array_equal(rising,0.)
            else:
                self.assertGreater(abs(rising).max(),1.)


if __name__=="__main__":
    unittest.main()
