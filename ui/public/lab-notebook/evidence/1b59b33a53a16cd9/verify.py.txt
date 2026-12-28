"""Re-evaluate the section balances and temperature trials with the stored measurements."""
from pathlib import Path
import json
import math
import ledger
import habitat
import thermal_phase
import starts
import numpy as np

HERE=Path(__file__).resolve().parent


def same(a,b):
    if isinstance(a,dict):
        assert a.keys()==b.keys()
        for k in a:
            same(a[k],b[k])
    elif isinstance(a,list):
        for x,y in zip(a,b,strict=True):
            same(x,y)
    elif isinstance(a,float):
        assert math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-6),(a,b)
    else:
        assert a==b,(a,b)


if __name__=="__main__":
    h=np.arange(-167.,1.)
    t=np.arange(1.,25.)
    assert np.allclose(thermal_phase.adjusted(h,np.full(len(h),13.),t),13.)
    signal=lambda v:2*np.cos(2*np.pi*v/24.)+.7*np.sin(2*np.pi*v/12.4206)
    x=15+signal(h)-.006*h
    # Predict a wave on the latest underlying level, without carrying on a fitted drift.
    np.testing.assert_allclose(thermal_phase.adjusted(h,x,t),15+signal(t),rtol=0,atol=1e-10)
    try:
        habitat.Prior({"sensor":np.array([[1.,5.]])},0)
    except AssertionError:
        pass
    else:
        raise AssertionError("later observation accepted")
    same(json.loads((HERE/"coverage.json").read_bytes()),starts.coverage())
    for module in (ledger,habitat,thermal_phase,starts):
        same(json.loads((HERE/(module.__name__+".json")).read_bytes()),module.evaluate())
        print(module.__name__,"verified")
