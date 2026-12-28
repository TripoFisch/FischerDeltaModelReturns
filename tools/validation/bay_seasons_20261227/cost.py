"""Small fixed workload to quantify the cost of genuine station omission."""
from pathlib import Path
from types import SimpleNamespace
import hashlib
import importlib.util
import json
import sys
import time
import numpy as np

from fdmr_plugins.river_routing import heat
from fdmr_plugins.river_routing.model import Element,FlowField


def time_run(mod,count,include_first):
    axes=32
    steps=4*24*7+1
    ones=np.ones((steps,axes))
    field=FlowField([Element(j*1000.,(j+1)*1000.) for j in range(axes)],0,900,
                    50*ones,100*ones,0.5*ones)
    sections=[SimpleNamespace(width=lambda q:np.full_like(q,50.))]*axes
    t=np.arange(steps)*900.
    weather={k:ones*v for k,v in [("air_temperature",15.),("dew_point",12.),
                                   ("wind_speed",2.),("sunlight",100.)]}
    past=steps//2
    stations=[]
    for i in range(count):
        y=12.+0.1*i+np.sin(2*np.pi*t/86400.-i)
        y[past+1:]=np.nan
        if not include_first:
            y[0]=np.nan
        stations.append((500.+i*10000,y))
    args=(field,sections,900,np.full(steps,12.),weather,[],stations,
          list(map(str,range(count))),t,past)
    times=[]
    for _ in range(3):
        start=time.perf_counter()
        temp,_=mod.reach_temperature(*args)
        times.append(time.perf_counter()-start)
    return {"seconds":times,"median":float(np.median(times))},temp


def evaluate(path):
    control=json.loads((Path(__file__).parent/"thermal-control.json").read_bytes())
    assert hashlib.sha256(path.read_bytes()).hexdigest()==control["sha256"]["heat.py"]
    spec=importlib.util.spec_from_file_location("previous_heat",path)
    old=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(old)
    out={}
    for n,first in [(0,False),(3,False),(3,True)]:
        before,a=time_run(old,n,first)
        after,b=time_run(heat,n,first)
        assert np.array_equal(a,b)
        out[f"{n}_{first}"]={"previous":before,"current":after,"predictions_identical":True}
    return out


if __name__=="__main__":
    print(json.dumps(evaluate(Path(sys.argv[1])),indent=2))
