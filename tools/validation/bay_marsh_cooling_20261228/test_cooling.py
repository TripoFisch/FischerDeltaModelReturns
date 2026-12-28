"""Isolate temporal leakage, donor selection and origin anchoring."""
from pathlib import Path
import sys
import numpy as np
# The historic harness imports a top-level thermometers.py. Restore aliases
# so the independent harbor suite can import its own local driver.
modules=("thermometers","cycles","habitat","thermal_phase","cooling","outlook","cold","fish_inputs","salt_clock")
saved={name:sys.modules.pop(name)for name in modules if name in sys.modules}
paths=sys.path.copy()
try:
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from cooling import H,DAY,cycles,donor,adjust,leads
    from cold import matrix
finally:
    sys.path[:]=paths
    for name in modules:
        sys.modules.pop(name,None)
    sys.modules.update(saved)


def synthetic():
    h=np.arange(1-24*365,337)
    y=cycles.design(h/24)@np.array([16.,2.,5.])
    return np.column_stack([h*H,y,h*H])


def test_annual_and_receipts():
    a=synthetic()
    t=20000*DAY
    a[:,[0,2]]+=t
    c=donor(a,t,True)
    np.testing.assert_allclose(c,[16.,2.,5.],atol=.005)
    a[a[:,0]>t,1]=-400
    np.testing.assert_array_equal(donor(a,t,True),c)
    a[:,2]+=370*DAY
    assert donor(a,t,True)is None


def test_donors():
    a=synthetic()
    c=np.array([16.,2.,5.])
    pool={s:c+i*np.array([2.,0.,0.]) for i,s in enumerate("abcd")}
    pool["here"]=np.zeros(3)
    prediction=adjust(a,0,pool,"here")
    for col in (2,3):
        np.testing.assert_allclose(prediction[:,col],a[-336:,1],atol=1e-11)
    del pool["a"],pool["b"]
    assert adjust(a,0,pool,"here")is None


def test_gaps_and_leads():
    a=synthetic()
    c=donor(a,0)
    pool={0:dict(a=c,b=c,d=c)}
    a=a[(a[:,0]<=0)|(a[:,0]>7*H)]
    flags,rows=leads(a,"site",[0],pool,pool)
    assert not flags["full"] and len(rows)==13 and rows[0][1]==2
    state=np.array([True,False,False])
    row=matrix(state,{"x":~state},np.array([1,2,2]))
    assert row["methods"]["x"]["missed_outside"]==dict(pairs=2,dates=1)
