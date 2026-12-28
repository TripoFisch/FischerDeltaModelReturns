"""Recompute all the local diagnostics at full precision from clipped inputs."""
import importlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def check(a,b):
    if isinstance(a,dict):
        assert a.keys() == b.keys()
        for k,v in a.items():
            check(v,b[k])
    elif isinstance(a,list):
        assert len(a) == len(b)
        for x,y in zip(a,b):
            check(x,y)
    elif isinstance(a,float):
        assert math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-9), (a,b)
    else:
        assert a == b,(a,b)


if __name__ == "__main__":
    for name in ("gridley","lower","alert","junction","fork"):
        expected = json.loads((HERE/(name+".json")).read_bytes())
        check(expected,importlib.import_module(name).evaluate())
        print(name, "verified")
