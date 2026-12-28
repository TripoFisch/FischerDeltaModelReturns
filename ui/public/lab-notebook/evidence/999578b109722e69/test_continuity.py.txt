"""Symmetry, common changes, expiries and abrupt steps."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from continuity import HOUR,assess


def gauges():
    t=1700000000+HOUR*np.arange(-180,2)
    x=np.column_stack((t,np.full(len(t),20.),t))
    return x,x.copy(),t[-2]


def test_both_flat():
    a,b,t=gauges()
    a[-12:,1]=5.
    z=assess(a,b,t,receipt=True)
    assert z.continuous==1 and z.varying is None
    assert assess(b,a,t,receipt=True).continuous==0
    b[-1,1]=300.
    assert assess(a,b,t,receipt=True)==z
    b[:,2]=t+HOUR
    assert assess(a,b,t,receipt=True).continuous is None


def test_gap_and_expiry():
    a,b,t=gauges()
    a[-26:,1]=5.
    assert assess(a,b,t,receipt=False).continuous is None
    a,b,t=gauges()
    a[-11:,1]=5.
    assert assess(np.delete(a,-12,axis=0),b,t,receipt=False).continuous is None
    b[-3,1]=15.
    assert assess(a,b,t,receipt=False).continuous is None


def test_joint_change():
    a,b,t=gauges()
    a[-12:,1]=5.
    b[-12:,1]=5.
    assert assess(a,b,t,receipt=False).status=="agree"
    b[-12:,1]=12.
    assert assess(a,b,t,receipt=False).continuous is None
