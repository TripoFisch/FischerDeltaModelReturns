"""Rebuild the five reports and require numerical agreement on both platforms."""
from pathlib import Path
import json
import math

import hours
import spring
import west
import causes
import carry

HERE=Path(__file__).resolve().parent


def same(x,y):
    if isinstance(x,dict):
        assert x.keys()==y.keys()
        for k in x:
            same(x[k],y[k])
    elif isinstance(x,list):
        for a,b in zip(x,y,strict=True):
            same(a,b)
    elif isinstance(x,float):
        assert math.isclose(x,y,rel_tol=1e-9,abs_tol=1.e-7),(x,y)
    else:
        assert x==y,(x,y)


if __name__=="__main__":
    for study in (hours,spring,west,causes,carry):
        same(json.loads((HERE/(study.__name__+".json")).read_bytes()),study.evaluate())
        print(study.__name__,"verified")
