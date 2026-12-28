"""Equal physical coverage with unequal gauge cadence, including invalid values."""
import json
import math
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from capture import Coverage, Assimilation


def run(column, extra):
    gate = Coverage.__new__(Coverage)
    schedules = [column]+extra
    gate.window = 300
    gate.points = [(str(j),0,0) for j in range(len(schedules))]
    gate.observed = np.full((320,len(schedules)),np.nan)
    gate.min_share,gate.space,gate.base,gate.max_innovation = .5,"log",0.,math.log(3.)
    for j,t in enumerate(schedules):
        gate.observed[t,j] = 100.
    gate.model = {k:np.full(len(schedules),80.) for k in range(320) if np.isfinite(gate.observed[k]).any()}
    current = Assimilation.innovations(gate,299)[0]
    future = gate.innovations(299)[0]
    assert gate.min_share==.5
    if np.isfinite(future[0]):
        assert np.isclose(future[0],math.log(1.25))
    return list(map(bool,[np.isfinite(current[0]),np.isfinite(future[0])]))


def evaluate():
    dense = np.arange(2,300,3)
    hourly = np.arange(11,300,12)
    scenarios = {
        "hourly_alone":(hourly,[]),
        "hourly_mixed":(hourly,[dense]),
        "dense":(dense,[hourly]),
        "burst":(np.arange(120,180),[]),
        "future":(np.arange(300,320),[]),
        "twelve_hours":(hourly[:12],[]),
        "thirteen_hours":(hourly[:13],[])}
    actual = {k:run(*x) for k,x in scenarios.items()}
    assert actual["hourly_alone"]==actual["dense"]==[True,True]
    assert actual["hourly_mixed"]==[False,True]
    assert actual["burst"]==actual["twelve_hours"]==[True,False]
    assert actual["thirteen_hours"]==[True,True] and actual["future"]==[False,False]
    return actual


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2))
