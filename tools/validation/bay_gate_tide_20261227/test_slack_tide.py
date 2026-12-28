"""Synthetic cases test the causal path and the missing-data fallback."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import slack_tide as tide

H=tide.H
RULE={"open_above":30,"max_gap_h":8}


def records():
    t=np.arange(-172,12,.25)*H
    y=90*np.sin(2*np.pi*t/H/tide.M2)
    return np.column_stack([t,y,t])


def test_oscillation():
    a=records()
    state,flags=tide.predict(a,0,RULE,False)
    assert state==(False,True,True,True) and flags==[True,True]
    np.testing.assert_allclose(tide.weekly(a[a[:,0]<=0]),90*np.sin(np.arange(9)*2*np.pi/tide.M2),atol=1e-10)


def test_future_and_receipt():
    a=records()
    baseline=tide.predict(a,0,RULE,True)
    a[a[:,0]>0,1]=10000
    assert baseline==tide.predict(a,0,RULE,True)==tide.predict(a[a[:,0]<=0],0,RULE,True)
    a[:,2]=1
    assert tide.predict(a,0,RULE,True) is None


def test_gap_and_stop():
    a=records()
    assert tide.predict(a[a[:,0]>-40*H],0,RULE,False) is None
    a=a[(a[:,0]>-23*H)|(a[:,0]<-27*H)]
    assert tide.predict(a[a[:,0]>=-49*H],0,RULE,False)==((False,True,False,False),[False,False])
    a[a[:,0]>=-10*H,1]=0
    assert tide.predict(a,0,RULE,False)[0]==(False,)*4
