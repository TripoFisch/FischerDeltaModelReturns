"""Simple network controls for pressure loss and sign conventions at a Y."""
import unittest

import numpy as np

from heads import advance, local


class Tests(unittest.TestCase):
    def test_merge(self):
        q = np.array([[-40.,-60.,100.]])
        a = np.array([[40.,60.,100.]])
        unit = np.array([[[-1.,0.],[0.,-1.],[1.,0.]]])
        for mode in ("energy","merge","scatter"):
            head,loss = local(q,a,unit,mode)
            power = (abs(q)*loss).sum()
            if mode=="energy":
                self.assertEqual(power,0.)
            else:
                self.assertGreater(power,0.)
            mirrored = unit*np.array([1.,-1.])
            np.testing.assert_allclose(head,local(q,a,mirrored,mode)[0])
            np.testing.assert_allclose(head[:,::-1],local(q[:,::-1],a[:,::-1],unit[:,::-1],mode)[0])

    def test_symmetry(self):
        net = dict(length=np.full(3,800.),width=np.array([60.,30.,30.]),
                   area=np.array([200.,100.,100.]),perimeter=np.array([68.,38.,38.]),
                   n=np.full(3,.025),abs_flow=np.array([100.,50.,50.]),
                   start=np.array([0,1,1]),end=np.array([1,2,3]),
                   boundary=np.array([True,False,True,True]))
        q = np.tile([-100.,50.,50.],(73,1,1))
        sections = np.broadcast_to(net["area"],q.shape)
        direction = np.array([[[-1.,0.],[.8,.6],[.8,-.6]]])
        def run(flow,mode):
            return advance(net,flow,np.arange(3),np.array([[0,1,2]]),sections,direction,mode)[0]
        np.testing.assert_allclose(run(q,"static"),0.,atol=1.e-12)
        np.testing.assert_allclose(run(q,"energy")[:,1,0],run(q,"energy")[:,2,0],atol=1.e-10)
        straight = np.array([[[-1.,0.],[1.,0.],[1.,0.]]])
        np.testing.assert_allclose(local(q[0],sections[0],straight,"scatter")[1],0.,atol=1.e-12)
        pulse = q*np.cos(np.arange(len(q))[:,None,None]/11.)
        values = run(pulse,"scatter")
        self.assertGreater(abs(values).max(),1.e-6)
        np.testing.assert_allclose(values[:,1,:],values[:,2,:],atol=1.e-9)


if __name__=="__main__":
    unittest.main()
