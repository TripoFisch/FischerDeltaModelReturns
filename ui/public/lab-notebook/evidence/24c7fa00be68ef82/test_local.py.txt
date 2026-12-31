"""Check chronology and degenerate concentration histories."""
import unittest
import numpy as np
from local_memory import DAY,H,PRIOR,recent_weights,persistence,analog_signal,bridge


class Local(unittest.TestCase):
    def test_old_issues_only(self):
        t=np.arange(-3*DAY,H,H)
        v=np.arange(len(t),dtype=float)
        event=[]
        for launch in (-3*DAY,-2*DAY,0):
            now=t[(t>launch)&(t<=launch+DAY)]
            event.append(dict(selection="daily",issue=launch,pub=launch,targets=list(now)+[1],
                              forecast={k:np.r_[v[np.isin(t,now)]+i,1.e7] for i,k in enumerate(PRIOR)}))
        w,n=recent_weights(event,t,v,0)
        self.assertEqual(n["issues"],2)
        self.assertGreater(w[0],.95)
        self.assertIsNone(recent_weights(event[:1],t,v,0)[0])
        with self.assertRaises(ValueError):
            recent_weights(event,t+1,v,0)

    def test_residual_signal(self):
        t=np.arange(-80,1)*H
        self.assertEqual(persistence(t,np.ones(len(t)),0)[0],1.)
        self.assertEqual(persistence(t,(-1.)**(t/H),0)[0],0.)
        self.assertIsNone(persistence(t[:20],np.ones(20),0)[0])

    def test_constant_neighbors(self):
        h=np.arange(1,30)
        t=np.arange(-300.,1.)
        estimate,selected=analog_signal(t,np.full(len(t),22.),{},h)
        self.assertEqual(len(selected),5)
        self.assertTrue(all(x<=-25 for x in selected))
        np.testing.assert_array_equal(estimate,22.)
        missing=(t<-9)|(t>=-3)
        self.assertIsNone(analog_signal(t[missing],np.full(missing.sum(),22.),{},h)[0])
        with self.assertRaises(ValueError):
            analog_signal(t+1,t,{},h)

    def test_return(self):
        h=np.arange(1,200)
        result=bridge(h,h,np.zeros(len(h)))
        np.testing.assert_array_equal(result[h>=50],h[h>=50])
        np.testing.assert_array_equal(result[h<=25],0.)


if __name__=="__main__":
    unittest.main()
