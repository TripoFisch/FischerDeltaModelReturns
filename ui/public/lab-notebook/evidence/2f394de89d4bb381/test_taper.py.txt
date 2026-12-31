"""A point load has no discharge at rest. A reversed excursion must reverse its response."""
import unittest
import numpy as np
from taper import advance,OPTIONS
from passage import current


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
            np.testing.assert_allclose(still,0.,atol=1.e-8)
            rising,_ = advance(net,tide,picks,f,mode)
            falling,_ = advance(net,-tide,picks,f,mode)
            np.testing.assert_allclose(rising,-falling,atol=1.e-9)
            self.assertGreater(abs(rising).max(),1.)

    def test_internal(self):
        f = np.array([[-1.,0.,1.],[0.,-1.,-1.]])
        x,_ = current(np.eye(3),np.ones(3),np.array([5.,8.,-4.]),np.zeros(3))
        self.assertAlmostEqual(-(f@x).sum(),x[0]+x[1])


if __name__=="__main__":
    unittest.main()
