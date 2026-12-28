"""Timing comparisons in original units at exactly shared observation times."""
from pathlib import Path
from datetime import datetime, timezone
import json
import numpy as np

from marsh_map import HERE,BASE,SITES,sha

H=3600
M2=12.4206
K1=23.9345


def observations():
    raw=HERE/"rushgauge.npz"
    summary=json.loads(raw.with_suffix(".json").read_bytes())
    prior=BASE/"bay_clock_20261227/history-source.json"
    assert summary["database"]==json.loads(prior.read_bytes())["november"]["sha256"]
    assert summary["hashes"]=={p.name:sha(p) for p in (prior,raw,HERE/"rush.py")}
    with np.load(raw,allow_pickle=False) as f:
        values=dict(f)
    for k,a in values.items():
        assert len(a)==summary["summary"][k]["n"] and np.isfinite(a).all()
        assert np.all(np.diff(a[:,0])>0)
    return values,summary["summary"]


def tide(t,y):
    h=(t-t[0])/H
    x=np.column_stack([np.ones_like(h),h/24,
                       *(f(h*2*np.pi/p) for p in (M2,K1) for f in (np.cos,np.sin))])
    sd=y.std()
    if sd<=0:
        return None
    coeff,_,rank,_=np.linalg.lstsq(x,(y-y.mean())/sd,rcond=None)
    if rank<6:
        return None
    co,si=coeff[2:4]
    amplitude=np.hypot(co,si)
    if amplitude<1e-10:
        return None
    return dict(amplitude=float(amplitude*sd),standardized=float(amplitude),
                peak_h=float((np.arctan2(si,co)%(2*np.pi))*M2/(2*np.pi)))


def cor(x,y):
    return float(np.corrcoef(x,y)[0,1]) if len(x)>1 and x.std()>0 and y.std()>0 else None


def pair(t,x,y):
    n=len(t)
    span=float(np.ptp(t)/H) if n else 0.
    row=dict(n=n,span_h=span,first=int(t[0]) if n else None,last=int(t[-1]) if n else None,
             missing_inside=int(span+1-n) if n else None,supported=False)
    if n<72 or span<7*24:
        return row
    ix=np.diff(t)==H
    a,b=tide(t,x),tide(t,y)
    r=cor(np.diff(x)[ix],np.diff(y)[ix])
    row.update(level=cor(x,y),changes=r,change_count=int(ix.sum()),usgs=a,reserve=b)
    if a is None or b is None or r is None:
        return row
    lag=(b["peak_h"]-a["peak_h"]+.5*M2)%M2-.5*M2
    row.update(supported=True,lag_h=lag,aligned=bool(abs(lag)<1 and r>.5))
    return row


def compare(data):
    result={}
    for scope in ("pairwise","shared"):
        for name in SITES[1:]:
            clocks=SITES if scope=="shared" else (SITES[0],name)
            joint=sorted(set.intersection(*(set(data[s])for s in clocks)))
            label=name+"_"+scope
            months={}
            for m in range(4,13):
                t=np.array([k for k in joint if datetime.fromtimestamp(k,timezone.utc).month==m])
                x,y=(np.array([data[s][k]for k in t])for s in (SITES[0],name))
                months[str(m)]=pair(t,x,y)
            result[label]=dict(months=months,supported=sum(r["supported"]for r in months.values()),
                               passed=sum(r.get("aligned",False)for r in months.values()))
    return result


def evaluate():
    a,summary=observations()
    out={}
    for label,pairing in (("temperature",["water_temperature"]*3),
                          ("salt",["specific_conductance","salinity","salinity"])):
        keys={name:name+"_"+p for name,p in zip(SITES,pairing,strict=True)}
        obs={}
        for site,k in keys.items():
            obs[site]={int(t):v for t,v,_ in a.get(k,[]) if t%H==0}
        out[label]=dict(fields=keys,available={k:len(x)for k,x in obs.items()},
                        units={s:summary.get(k,{}).get("unit")for s,k in keys.items()},comparisons=compare(obs))
    return dict(results=out,source={p.name:sha(p)for p in (Path(__file__),HERE/"rushgauge.json",
                                            HERE/"marsh_map.py",HERE/"rushgauge.npz")})
