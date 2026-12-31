"""Check transfer signs, kinetic energy loss, reflection and the slack limit."""
import unittest

import numpy as np

from work import exchange, G


class WorkTests(unittest.TestCase):
    def test_conversion(self):
        q = np.array([[-90.,60.,30.]])
        a = np.array([[90.,100.,100.]])
        direction = np.array([[[-1.,0.],[1.,0.],[1.,0.]]])
        _,loss = exchange(q,a,direction,"scatter","common")
        self.assertGreater(loss[0,0],0.)
        self.assertLess(loss[0,1],0.)
        self.assertLess(loss[0,2],0.)
        speed = abs(q/a)
        mean = np.average(speed,weights=abs(q))
        power = np.sum(abs(q)*(speed-mean)**2)/(2.*G)
        np.testing.assert_allclose((abs(q)*loss).sum(),power,atol=1.e-12)

    def test_symmetry(self):
        side = np.array([-1.e-8,0.,1.e-8])
        q = np.column_stack([np.full_like(side,-45.),side,45.-side])
        a = np.tile([150.,40.,120.],(len(q),1))
        basis = np.array([[[-1.,0.],[0.,-1.],[1.,0.]]])
        for group in ("common","groups","merge","speed"):
            head,loss = exchange(q,a,basis,"scatter",group)
            np.testing.assert_allclose(head,exchange(q,a,basis*[1.,-1.],"scatter",group)[0])
            self.assertLess(abs(head[0,1]-head[-1,1]),1.e-9)
            self.assertEqual(head[1,1],0.)
            np.testing.assert_array_equal(exchange(q*0,a,basis,"scatter",group)[0],0.)
            self.assertGreaterEqual((abs(q)*loss).sum(),0.)


if __name__=="__main__":
    unittest.main()
