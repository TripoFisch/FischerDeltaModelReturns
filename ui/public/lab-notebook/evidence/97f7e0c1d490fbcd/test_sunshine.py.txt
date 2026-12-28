"""Analytic response, no overlap and coverage checks."""
from pathlib import Path
import sys
import numpy as np

modules=("thermometers","cycles","habitat","thermal_phase","cooling","outlook","salt_clock","sunshine")
saved={name:sys.modules.pop(name)for name in modules if name in sys.modules}
paths=sys.path.copy()
try:
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from sunshine import H,DAY,START,DAY0,TAU,solar,response,shared,historical,coefficients,predict,cycles
finally:
    sys.path[:]=paths
    for name in modules:
        sys.modules.pop(name,None)
    sys.modules.update(saved)


def test_heating():
    x=solar()[:180]
    j,gain=response(x,6+.04*x[:,3])
    assert TAU[j]==28 and abs(gain-.04)<1e-10
    assert response(x,np.full(len(x),10.))==(0,0.)
    assert response(np.arange(80.)[:,None],-np.arange(80.))==(0,0.)


def test_donor():
    t=START
    days=np.arange(-180,0)+.5
    mean=cycles.design(days)@np.array([16.,-3.,6.])
    times=t+H*np.arange(-180*24+1,1)
    a=np.column_stack((times,np.repeat(mean,24),times))
    driver=coefficients(a,t,solar())
    np.testing.assert_allclose(driver[0]["beta"],[16.,-3.,6.])
    assert historical(a,t,True)is not None
    a[:,2]=t+1
    assert historical(a,t,True)is None
    a[:,1]=14.
    regular=coefficients(a,t,solar())
    pool={"x":driver,"a":regular,"b":regular,"c":regular}
    np.testing.assert_allclose(predict(a,t,"x",pool),14.,atol=1e-10)
    del pool["c"]
    assert shared("x",pool,0)is None


def test_clock():
    # Three disjoint thermal histories. Age is measured from the latest observation.
    levels=np.arange(-2,337)[None,:]*np.array([[1.],[2.]])
    pool={k:(None,levels+offset)for k,offset in enumerate([1.,2.,3.])}
    delta=shared("t",pool,2)
    np.testing.assert_array_equal(delta[:,0],[3.,6.])
    np.testing.assert_array_equal(delta[:,-1],[338.,676.])
