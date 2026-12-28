"""Feather and Bear cascade experiments, evaluated separately by issue group."""
import importlib.util
import json
from pathlib import Path
import sys

import numpy as np

HERE=Path(__file__).resolve().parent
CONFLUENCE=HERE.parent/"bay_confluence_20261227"
sys.path.insert(0,str(CONFLUENCE))
import network as n

FILE=HERE.parent/"river_causal/model.py"
spec=importlib.util.spec_from_file_location("storage_controls",FILE)
reservoir=importlib.util.module_from_spec(spec)
spec.loader.exec_module(reservoir)
KEYS=("held","wilkins","translated","cascade","single")
DT=n.DT
H=n.H
ORIGIN=7*96


def paths(geometry,means,lag):
    x,shapes,length,fit=geometry
    g=[n.signals.model.GaugeRecord(x[k],shapes[k],[means[k]]) for k in (n.W,n.V)]
    clock=n.signals.model.wave_clock(x[n.F],g)
    lower=clock(x[n.V])-clock(x["11407000"])
    q=means[n.L]+means[n.R]
    f=fit["gridley_historical"]
    shared=length["feather_bear_to_sacramento"]*(f["area_a"]*q**f["area_b"])/(1.5*q)
    k={s:[lag[s]-lower-shared,shared,lower] for s in (n.L,n.R)}
    assert all(min(v)>0 for v in k.values())
    return k


def fixed(past,t,site,grid,ks):
    u=n.signals.observe(past[site],np.minimum(grid,t))
    inputs=np.zeros((len(u),len(ks)))
    inputs[:,0]=u
    routed,check=reservoir.cascade(grid,inputs,ks)
    return routed[:,-1],check["max_exterior_interval_conservation_error_m3"]


def estimate(source,t,last,geometry):
    past,means=n.history(source,t)
    lag,_=n.times(geometry,means)
    if n.L not in lag or n.R not in lag:
        return None
    stages=paths(geometry,means,lag)
    h=np.arange(1,1+min(336,(last-t)//H))
    grid=t+np.arange(-ORIGIN,4*h[-1]+1)*DT
    first=n.verona(past,t,h*H,lag)
    held=np.full(len(h),past[n.V][-1,1])
    q=dict(held=held,wilkins=held+first["wilkins"],translated=held+first["all"])
    maximum=0.
    for label in ("cascade","single"):
        current=q["wilkins"].copy()
        for s,ks in stages.items():
            values,worst=fixed(past,t,s,grid,ks if label=="cascade" else [sum(ks)])
            maximum=max(maximum,worst)
            current+=values[ORIGIN+4*h]-values[ORIGIN]
        q[label]=current
    return dict(hours=h,q=q,y=n.signals.observe(source[n.V],t+h*H),
                transit=lag[n.W]/H,maximum=maximum,stages=stages)


def chunk(p,index,count):
    raw,geometry=n.inputs()
    start,last=n.BOUNDS[p]
    issues=[t for t in range(start+7*24*H,last,6*H) if t+H<=last][index::count]
    rows=[]
    checks=[]
    for t in issues:
        item=estimate(raw[p],t,last,geometry)
        if item is None:
            continue
        h=item["hours"]
        checks.append([t,item["maximum"],*item["stages"][n.L],*item["stages"][n.R]])
        rows.append(np.column_stack([np.full(len(h),t),h,np.full(len(h),item["transit"]),
                                    item["y"],*[item["q"][k] for k in KEYS]]))
    file=Path(f"storage-{p}-{index}.npz")
    assert not file.exists()
    np.savez_compressed(file,rows=np.vstack(rows),checks=np.asarray(checks),issues=np.asarray(issues))


if __name__=="__main__":
    chunk(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))
