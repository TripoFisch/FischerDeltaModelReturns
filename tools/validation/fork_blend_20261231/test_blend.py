"""The chosen distribution must absorb identical power across reversals."""
import unittest

import numpy as np

from blend import apportioned
from heads import local


class BlendTests(unittest.TestCase):
    def test_reversal(self):
        side = np.array([-1.,-1.e-8,0.,1.e-8,1.])
        q = np.column_stack([np.full_like(side,-45.),side,45.-side])
        a = np.tile([150.,40.,120.],(len(q),1))
        basis = np.array([[[-1.,0.],[0.,-1.],[1.,0.]]])
        for scheme in ("merge","scatter"):
            for exponent in (1,2):
                head,loss = apportioned(q,a,basis,scheme,exponent)
                _,prior = local(q,a,basis,scheme)
                power = (abs(q)*loss).sum(axis=1)
                np.testing.assert_allclose(power,(abs(q)*prior).sum(axis=1),atol=1.e-12)
                self.assertEqual(head[2,1],0.)
                self.assertLess(abs(head[1,1]-head[3,1]),1.e-9)
                self.assertGreater(power[0],0.)
                empty,_ = apportioned(np.zeros_like(q),a,basis,scheme,exponent)
                np.testing.assert_array_equal(empty,0.)


if __name__=="__main__":
    unittest.main()
