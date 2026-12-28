"""Recheck local control support, manufactured conservation and survey comparisons."""
from pathlib import Path
import json
import math

import diurnal
import paired
import temperatures
import thermal

HERE=Path(__file__).resolve().parent


def same(x,y):
    if isinstance(x,dict):
        assert x.keys()==y.keys()
        for k in x:
            same(x[k],y[k])
    elif isinstance(x,list):
        assert len(x)==len(y)
        for a,b in zip(x,y):
            same(a,b)
    elif isinstance(x,float):
        assert math.isclose(x,y,rel_tol=1e-10,abs_tol=1e-9),(x,y)
    else:
        assert x==y,(x,y)


if __name__=="__main__":
    for name,fn in (("paired",paired.evaluate),("paired-inlet",paired.inlet),
                    ("thermal",thermal.evaluate),("temperatures",temperatures.evaluate), ("diurnal",diurnal.evaluate)):
        same(paired.read(HERE/(name+".json")),fn())
        print(name,"verified")
    new=paired.read(HERE/"thermal.json")
    old=paired.read(HERE/"thermal-control.json")
    for key in ("truncated_output","weather_only"):
        same(new["exclusion"][key],old["exclusion"][key])
    for group in new["mix"].values():
        for result in group.values():
            assert abs(result["expected"]-result["step_one"])<1e-10
            assert abs(result["final"]-result["steady"])<1e-9
            assert result["bounded"] and result["order_gap"]<1e-10
    assert max(v["worst"] for v in new["position"])<1e-10
    assert new["exclusion"]["future_effect"]==0.
    assert old["exclusion"]["future_effect"]>0.
    print("Thermal budgets and timing verified")
