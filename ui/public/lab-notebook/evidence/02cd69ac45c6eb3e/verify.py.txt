"""Re-evaluate the local ledger, western transect and stage timing checks."""
from pathlib import Path
import json
import math
import levels
import seasons
import inflow
import vertical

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
    for module in (seasons,levels,inflow,vertical):
        same(json.loads((HERE/(module.__name__+".json")).read_bytes()),module.evaluate())
        print(module.__name__,"verified")
