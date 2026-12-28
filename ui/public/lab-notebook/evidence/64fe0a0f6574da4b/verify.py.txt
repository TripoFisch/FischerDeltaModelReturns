"""Recompute the exact station and branch diagnostics."""
from pathlib import Path
import math,json
import numpy as np
import exact, junction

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
    q=np.array([[-1.,0.,-3.],[0.,2.,6.],[1.,-8.,0.]])
    np.testing.assert_array_equal(junction.weights(q),np.array([[0.,0.,0.],[0.,.25,.75],[1.,0.,0.]]))
    for module in (exact,junction):
        same(json.loads((HERE/(module.__name__+".json")).read_bytes()),module.evaluate())
        print(module.__name__,"verified")
