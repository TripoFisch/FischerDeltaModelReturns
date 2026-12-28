"""No loss of paired support after the return, no inference from two gaps."""
from pathlib import Path
import sys
import numpy as np

modules=("cycles","thermometers","habitat","thermal_phase","evidence","impact","crosscheck",
         "paired","agreement","station","continuity","outage")
saved={name:sys.modules.pop(name)for name in modules if name in sys.modules}
paths=sys.path.copy()
try:
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from outage import HOUR,bridge
finally:
    sys.path[:]=paths
    for name in modules:
        sys.modules.pop(name,None)
    sys.modules.update(saved)


def example():
    t=1700000000+HOUR*np.arange(-181,2)
    b=np.column_stack((t,np.full(len(t),16.),t))
    a=np.delete(b,-12,axis=0)
    a[-11:,1]+=10.
    return a,b,t[-2]


def test_orders_and_receipt():
    a,b,t=example()
    z=bridge(a,b,t,receipt=True)
    assert z.continuous==1 and bridge(b,a,t,receipt=True).continuous==0
    a[-1,1]=1000.
    assert bridge(a,b,t,receipt=True)==z
    b[-12,2]=t+1
    assert bridge(a,b,t,receipt=True).continuous is None


def test_gap():
    a,b,t=example()
    assert bridge(a,np.delete(b,-12,axis=0),t,receipt=False).continuous is None
    assert bridge(np.delete(a,-8,axis=0),b,t,receipt=False).continuous is None
    assert bridge(a,b,t+30*HOUR,receipt=False).continuous is None
    b[-11:,1]+=10.
    assert bridge(a,b,t,receipt=False).status=="agree"
    b[-11:,1]+=10.
    assert bridge(a,b,t,receipt=False).continuous is None


def test_expiry_and_intervening_jump():
    a,b,t=example()
    b[-12,1]+=4.
    assert bridge(a,b,t,receipt=False).continuous is None
    a,b,t=example()
    a=np.delete(b,-26,axis=0)
    a[-25:,1]+=10.
    assert bridge(a,b,t,receipt=False).continuous is None
