"""Recompute the five site, clock, geometry, model and harmonic diagnostics."""
from pathlib import Path
import math,json
import numpy as np
import transect_scores, directions, placement, december, exchange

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
    h=np.arange(.25,336.25,.25)
    y=100*np.cos(2*np.pi*h/exchange.P)
    x=100*np.cos(.45)*np.cos(2*np.pi*h/exchange.P-.45)
    assert exchange.contrast(h,np.column_stack([x,y,y]))["analysis"]["consistent"]
    np.testing.assert_allclose(placement.interpolate(.75,np.array([[0.,1.,2.,3.,4.]])),3.)
    for module in (transect_scores,directions,placement,december,exchange):
        same(json.loads((HERE/(module.__name__+".json")).read_bytes()),module.evaluate())
        print(module.__name__,"verified")
