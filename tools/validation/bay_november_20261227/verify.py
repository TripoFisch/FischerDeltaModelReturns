"""Reproduce all reported comparisons without running a new hydraulic forecast."""
import json
import math

from skill import HERE
import coverage
import forcing
import hour_cases
import hydro
import mallard
import skill


def same(a,b):
    if isinstance(a,dict):
        assert a.keys()==b.keys()
        for key in a:
            same(a[key],b[key])
    elif isinstance(a,list):
        assert len(a)==len(b)
        for x,y in zip(a,b):
            same(x,y)
    elif isinstance(a,float):
        assert math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-8),(a,b)
    else:
        assert a==b,(a,b)


if __name__=="__main__":
    hour_cases.check()
    for name,calc in (("hydro-flow",hydro.evaluate),("mallard",mallard.evaluate),
                      ("coverage",coverage.evaluate),("forcing-scores",forcing.evaluate),
                      ("skill",skill.evaluate),("skill-hourly",lambda:skill.evaluate(True))):
        same(json.loads((HERE/(name+".json")).read_bytes()),calc())
        print(name,"verified")
