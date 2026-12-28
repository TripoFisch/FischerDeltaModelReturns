"""Recompute every saved summary from frozen case outputs."""
import json
from pathlib import Path
import math
import align
import match
import exposure
import habitat
import position
import sampling
import driver
import gates

HERE = Path(__file__).resolve().parent


def same(x,y):
    if isinstance(x,dict):
        assert x.keys()==y.keys()
        for k in x:
            same(x[k],y[k])
    elif isinstance(x,list):
        for a,b in zip(x,y,strict=True):
            same(a,b)
    elif isinstance(x,float):
        assert math.isclose(x,y,rel_tol=1e-9,abs_tol=1e-8),(x,y)
    else:
        assert x==y,(x,y)


if __name__=="__main__":
    for study in (position,gates,match,align,habitat,exposure,sampling,driver):
        same(json.loads((HERE/(study.__name__+".json")).read_bytes()),study.evaluate())
        print(study.__name__,"verified")
