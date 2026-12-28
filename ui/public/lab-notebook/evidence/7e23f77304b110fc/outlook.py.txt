"""Hourly, daily and complete-window benchmarks on exact historical clocks."""
from pathlib import Path
import json
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"bay_mallard_sensors_20261228"))
import salt_clock as sc
from salt_clock import H,sha

DAY=H*24
SPAN=DAY*14
END=1796284800
METHODS=("hold","mean","short","fortnight")
BANDS={**{str(i):(i,i) for i in range(1,15)},"all":(1,14),"1-2":(1,2),"3-5":(3,5),
       "6-10":(6,10),"11-14":(11,14),"first":(1,7),"second":(8,14)}
QUANTITIES=("salinity","water_temperature")
SITES=("FFFC1","RYEC1")


def fit(a,t,name,receipt=False):
    prior=a[(a[:,0]<=t)&(a[:,0]>t-SPAN)&(a[:,0]%H==0)]
    if receipt:
        prior=prior[(prior[:,2]>=prior[:,0])&(prior[:,2]<=t)]
    if not len(prior) or prior[-1,0]<t-3*H:
        return None
    def history(hours):
        b=prior[prior[:,0]>t-hours*H]
        if len(b)<hours*.9 or np.diff(np.r_[t-hours*H,b[:,0],t]).max()>3*H:
            return None
        return b
    recent=history(25)
    if recent is None:
        return None
    forecast=[np.full(336,prior[-1,1]),np.full(336,recent[:,1].mean())]
    for n in (49,336):
        b=history(n)
        if b is None:
            return None
        periods=(2*sc.M2,sc.M2) if n==49 else (sc.M2,12.,sc.K1,25.8193)
        if name=="water_temperature":
            periods=(24.,sc.M2)
        def design(x):
            return np.column_stack([np.ones_like(x),*(f(x*2*np.pi/p)for p in periods for f in (np.cos,np.sin))])
        coeff,_,rank,_=np.linalg.lstsq(design((b[:,0]-t)/H),b[:,1],rcond=None)
        if rank!=len(coeff):
            return None
        y=design(np.arange(1,337))@coeff
        forecast.append(np.maximum(0,y)if name=="salinity" else y)
    return np.column_stack(forecast)


def roll(a,name):
    first=int(a[:,0].min())
    start=((first+SPAN-8*H+DAY-1)//DAY)*DAY+8*H
    readings={k:v for k,v,_ in a if k%H==0}
    attempts,used,received=[],[],[]
    records=[]
    for t in range(start,END-SPAN+1,DAY):
        attempts.append(t)
        if fit(a,t,name,True) is not None:
            received.append(t)
        x=fit(a,t,name)
        if x is None:
            continue
        used.append(t)
        for i in range(14):
            ts=t+i*DAY+np.arange(1,25)*H
            truth=np.array([readings.get(k,np.nan)for k in ts])
            y=np.column_stack([truth,x[i*24:(i+1)*24]])
            y=y[np.isfinite(y[:,0])]
            if len(y)>=18:
                records.append((t,i+1,y))
    complete=[s for s in used if sum(t==s for t,_,_ in records)==14]
    return dict(attempts=attempts,used=used,received=received,complete=complete,days=len(records)),records


def score(x):
    err=x[:,1:]-x[:,[0]]
    result={"n":len(x)}
    for k,key in enumerate(METHODS):
        a=abs(err[:,k])
        result[key]=dict(mae=float(a.mean()),rms=float(np.mean(a*a)**.5),
                         bias=float(err[:,k].mean()),median=float(np.median(a)),
                         p90=float(np.quantile(a,.9)),p95=float(np.quantile(a,.95)),
                         better=int((a<abs(err[:,0])).sum()),worse=int((a>abs(err[:,0])).sum()))
    return result


def summarize(rows):
    out={}
    for label,(lo,hi) in BANDS.items():
        tables=[x for _,day,x in rows if lo<=day<=hi]
        if not tables:
            out[label]=None
            continue
        out[label]=dict(hourly=score(np.vstack(tables)),daily=score(np.vstack([x.mean(axis=0)for x in tables])))
    return out


def evaluate():
    obs,info=sc.observations()
    results={}
    for site in SITES:
        results[site]={}
        for name in QUANTITIES:
            k=site+"_"+name
            assert info[k]["unit"]==("psu" if name=="salinity" else "degC")
            count,rows=roll(obs[k],name)
            results[site][name]=dict(support=count,eligible=summarize(rows),
                       full=summarize([r for r in rows if r[0] in count["complete"]]))
    return dict(scores=results,source={p.name:sha(p)for p in (Path(__file__),sc.HERE/"rushgauge.npz",
                                                 sc.HERE/"rushgauge.json",Path(sc.__file__))})
