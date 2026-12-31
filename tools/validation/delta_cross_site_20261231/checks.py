"""Synthetic topology, timing and scoring gates independent of actual future data."""
import unittest

import numpy as np

import channel_links as links
from paired_issue import PREDICT, prior
from evaluate import paired, verdict
from network_stations import START, END, STEP


def point(k,u,v,x):
    return dict(channel=k,model=dict(index=k,up=u,down=v,length_m=1000.),distance_m=x)


class Forward(unittest.TestCase):
    def test_clock(self):
        self.assertEqual(len(PREDICT),1344)
        self.assertEqual(PREDICT[0],START+STEP)
        self.assertEqual(PREDICT[-1],END)

    def test_point_direction(self):
        a,b=point(0,1,2,250.),point(2,3,4,450.)
        links1={2:[(3,750.,1)]}
        speeds={(0,1):1.,(2,1):.5}
        self.assertEqual(links.closest(a,b,links1,speeds),2400.)
        self.assertIsNone(links.closest(b,a,links1,speeds))
        self.assertIsNone(links.closest(a,b,links1,speeds,limit=2399.))
        self.assertIsNone(links.closest(a,a,links1,speeds))

    def test_no_false_throughflow(self):
        geo=dict(elements=[dict(up=0,down=1,start_m=0.,end_m=100.)])
        q=np.ones((100,1))
        edges,speeds=links.network(geo,dict(area=q,flow_up=q,flow_down=-q))
        self.assertFalse(edges)
        self.assertFalse(speeds)
        q[:50]*=-1
        edges,speeds=links.network(geo,dict(area=abs(q),flow_up=q,flow_down=q))
        self.assertEqual(speeds[0,-1],.5)
        self.assertEqual(edges[0][0][1],200.)

    def test_unbalanced_sampling(self):
        x=np.zeros(100)
        x[:4]=25
        x[1:4]=np.nan
        self.assertEqual(prior(x,np.zeros(100))["delta"],1.)
        x[17*4:]=np.nan
        self.assertIsNone(prior(x,np.zeros(100))["delta"])

    def test_missing_and_incomplete(self):
        control=np.ones(1344)
        candidate=np.ones(1344)
        obs=np.full(1344,np.nan)
        for n in (0,1,268,269,336):
            obs[:n*4:4]=0.
            for elapsed in (False,True):
                result=paired(obs,{"a":control,"b":candidate},("a","b"),elapsed)
                self.assertEqual(result["hours"],n)
                self.assertEqual(result["complete"],elapsed and n>=269)
                self.assertEqual(result["scores"]["a"]["samples"],n)
        candidate[:400]=np.nan
        result=paired(obs,{"a":control,"b":candidate},("a","b"),True)
        self.assertEqual(result["hours"],236)
        self.assertFalse(result["complete"])

    def test_tie(self):
        self.assertEqual(verdict(95.,100.),"tie")
        self.assertEqual(verdict(94.9,100.),"win")
        self.assertEqual(verdict(105.,100.),"tie")
        self.assertEqual(verdict(105.1,100.),"loss")


if __name__=="__main__":
    unittest.main()
