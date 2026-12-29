"""Two independent load allocations. The cold-start fields and water are unchanged."""
from variants import build, available, AREA
from dataclasses import replace
import numpy as np
import json


def change(c,arm,w,src,g,i,last):
    assert arm in ("area","capacity")
    data=build()["supported"]
    totals=json.loads(AREA.read_bytes())["records"]
    conc=src.conc.copy()
    bands=slice(i+1,last+1)
    altered=[]
    results={}
    for node,d in sorted(data.items()):
        if len(d["partners"])!=1:continue
        other=d["partners"][0]
        if other in data:continue
        cols=[available(g,src,n) for n in (node,other)]
        if None in cols:continue
        ports=[g.qext_names[j] for j in cols]
        f,h=np.maximum(w.qext[bands][:,cols].astype(float),0.).T
        x,y=(src.conc[k][bands].astype(float) for k in ports)
        both=(f>0)&(h>0)
        load=x*f+y*h
        q=totals[d["area"]]["nodes"]
        ratio=q[node]["fraction"]/(q[node]["fraction"]+q[other]["fraction"])
        if arm=="area":
            # Transfer from the measured outlet to its sibling. A negative
            # transfer is a reversal. At either bound no outlet exceeds the
            # original island extrema.
            target=x*f-load*ratio
            lower=np.maximum(f*(x-np.maximum(x,y)),h*(np.minimum(x,y)-y))
            upper=np.minimum(f*(x-np.minimum(x,y)),h*(np.maximum(x,y)-y))
            amount=np.where(both,np.clip(target,lower,upper),0.)
        else:
            lo,hi=d["minimum"],d["maximum"]
            active=both&((x<lo)|(x>hi))&(y>=lo)&(y<=hi)
            common=np.divide(load,f+h,out=x.copy(),where=both)
            amount=np.where(active,np.clip(f*(x-common),h*(lo-y),h*(hi-y)),0.)
        a=x-np.divide(amount,f,out=np.zeros_like(x),where=both)
        b=y+np.divide(amount,h,out=np.zeros_like(y),where=both)
        for z in [a,b]:
            assert np.isfinite(z).all() and z.min()>=0
            assert np.all(z>=np.minimum(x,y)-1.e-8) and np.all(z<=np.maximum(x,y)+1.e-8)
        delta=f*a+h*b-load
        gap=(np.abs(delta)/np.maximum(load,1.)).max()
        assert gap<1e-12
        detail=results[d["area"]]=dict(gap=gap,delta=delta.sum()*g.dt,
             source=load.sum()*g.dt,positive_moved_to_sibling=amount.sum()*g.dt,
             measured_area_ratio=ratio,ports={})
        for k,water,r,s in zip(ports,[f,h],[x,y],[a,b],strict=True):
            col=conc[k].astype(float,copy=True)
            col[bands]=s
            conc[k]=col
            altered.append(k)
            e=detail["ports"][k]=dict(changed=int((s!=r).sum()),volume=water.sum()*g.dt)
            if water.sum()>0:
                e.update(original=np.average(r,weights=water),test=np.average(s,weights=water))
    return replace(src,conc=conc),altered,dict(areas=results,unavailable=[])
