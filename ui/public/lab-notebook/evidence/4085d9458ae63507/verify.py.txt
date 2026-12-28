"""Recompute the clock checks and mixed-cadence comparisons."""
from pathlib import Path
import math,json
import numpy as np
import synthetic, reporting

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
    a=np.full((1344,8),100.)
    valid=np.ones_like(a,dtype=bool)
    valid[47:96,0]=False
    valid[48:96,1]=False
    result=reporting.error(a+10.,a,valid)
    assert result["daily_mae"]==10. and abs(result["daily_relative"]-.1)<1e-10
    for module in (synthetic,reporting):
        same(json.loads((HERE/(module.__name__+".json")).read_bytes()),module.evaluate())
        print(module.__name__,"verified")
