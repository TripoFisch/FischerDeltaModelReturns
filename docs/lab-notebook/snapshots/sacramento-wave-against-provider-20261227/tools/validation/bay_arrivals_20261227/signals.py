"""Route only hydrograph changes observed before issue, with explicit reach times."""
from pathlib import Path
from datetime import datetime,timezone
import json
import numpy as np

from fdmr_plugins.river_routing import model
from fdmr_plugins.river_routing.channel import ChannelShape
from collect import HERE,MAIN,TRIB,REFERENCE,GEO,CLOCK,START,STOP,ORIGINS,sha

H=3600
NAMES=("held","near","tributary","relay","relay_tributary","documented")


def read():
    source=HERE/"arrivals.json"
    info=json.loads(source.read_bytes())
    series=source.with_suffix(".npz")
    for f in (series,HERE/"collect.py",GEO,REFERENCE,CLOCK/"april.json",CLOCK/"history-source.json"):
        assert info["sources"][f.name]==sha(f)
    check=json.loads((CLOCK/"april.json").read_bytes())["inputs"]
    assert all(info["inputs"][f]==check[f] for f in ("observations.sqlite","discharge.csv"))
    assert info["inputs"]["gauges.sqlite"]==json.loads((CLOCK/"history-source.json").read_bytes())["november"]["sha256"]
    ref=json.loads(REFERENCE.read_bytes())
    assert ref["source_sha256"]["river_geometry.json"]==sha(GEO)
    geo=json.loads(GEO.read_bytes())
    x={MAIN[0]:0.,**geo["gauges_m"],**geo["tributary_joins_m"]}
    assert all(x[r["site"]]==r["chainage_m"] for r in ref["gauges"])
    shapes={k:ChannelShape(**ref["channel_shapes"][k]) for k in MAIN}
    with np.load(series,allow_pickle=False) as data:
        history={p:{s:data[p+"_"+s] for s in MAIN+TRIB} for p in START}
    for p,records in history.items():
        for site,values in records.items():
            assert len(values)==info["counts"][p+"_"+site][1]
            assert np.all(np.diff(values[:,0])>0)
            assert np.all((values[:,0]>=START[p])&(values[:,0]<=STOP[p]))
    return x,shapes,history


def observe(v,t):
    """Return only exact target timestamps, including any target gaps."""
    idx=np.searchsorted(v[:,0],t)
    out=np.full(len(t),np.nan)
    if len(v):
        ok=(idx<len(v))&(v[np.minimum(len(v)-1,idx),0]==t)
        out[ok]=v[idx[ok],1]
    return out


def change(series,origin,horizon,lag,offset=0.):
    """A translated anomaly. Freeze its end when the source reaches the issue.

    horizon, lag, offset and time stamps use seconds. The next reach begins
    contributing only when the intervening gauge's issue time has arrived.
    """
    assert lag>0 and offset>=0
    result=np.zeros_like(horizon,dtype=float)
    use=horizon>offset
    if not use.any():
        return result
    t=series[:np.searchsorted(series[:,0],origin,side="right")]
    if not len(t) or t[-1,0]!=origin:
        result[use]=np.nan
        return result
    phase=np.clip(horizon[use]-offset,0.,lag)
    at=origin-(lag-np.r_[0.,phase])
    j=np.searchsorted(t[:,0],at)
    assert j.max()<len(t)
    left=np.maximum(0,j-1)
    exact=t[j,0]==at
    ok=exact|((j>0)&(t[j,0]-t[left,0]<=H))
    q=np.interp(at,t[:,0],t[:,1])
    q[~ok]=np.nan
    result[use]=q[1:]-q[0]
    return result


def forecast(records,origin,x,shapes,hours,sites=MAIN,feeds=TRIB):
    series={k:a[:np.searchsorted(a[:,0],origin,side="right")] for k,a in records.items()}
    gauges=[]
    for k in sites:
        v=series[k]
        recent=v[(v[:,0]>=origin-72*H)&(v[:,0]<origin),1]
        if len(recent)<72:
            return {}
        gauges.append(model.GaugeRecord(x[k],shapes[k],[float(recent.mean())]))
    clock=model.wave_clock(x[sites[-1]],gauges)
    arrived={}
    for j,target in enumerate(sites[1:],1):
        anchor=series[target]
        if not len(anchor) or anchor[-1,0]!=origin:
            continue
        held=np.full(len(hours),anchor[-1,1])
        river=held.copy()
        tributary=np.zeros_like(river)
        paths={}
        for i in range(j,0,-1):
            up,down=sites[i-1],sites[i]
            offset=clock(x[target])-clock(x[down])
            lag=clock(x[down])-clock(x[up])
            paths[up]=[offset/H,lag/H]
            river+=change(series[up],origin,hours*H,lag,offset)
            for k in feeds:
                if x[up]<=x[k]<x[down]:
                    delay=clock(x[down])-clock(x[k])
                    paths[k]=[offset/H,delay/H]
                    tributary+=change(series[k],origin,hours*H,delay,offset)
            if i==j:
                near=river.copy()
                joined=near+tributary
                duration=lag/H
        strategy=dict(held=held,near=near,tributary=joined,relay=river,relay_tributary=river+tributary)
        if j==1:
            strategy["documented"]=held+change(series[sites[0]],origin,hours*H,470*60.)
        elapsed=(clock(x[target])-clock(x[sites[0]]))/H
        arrived[target]=dict(nearest=duration,elapsed=elapsed,paths=paths,values=strategy)
    return arrived


def starts(period):
    first=START[period]+7*24*H
    return sorted(set(range(first,STOP[period],6*H)).union(ORIGINS[period]))


def cases():
    x,shapes,history=read()
    for period,records in history.items():
        for origin in starts(period):
            hours=np.arange(1,1+min(336,(STOP[period]-origin)//H))
            if not len(hours):
                continue
            outputs=forecast(records,origin,x,shapes,hours)
            for target in MAIN[1:]:
                if target not in outputs:
                    yield period,origin,target,None
                    continue
                r=outputs[target]
                r["h"]=hours
                r["actual"]=observe(records[target],origin+hours*H)
                yield period,origin,target,r
