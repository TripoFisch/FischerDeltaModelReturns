"""Branch contrasts and an optimistic within-channel error bound."""
from sections import inputs,CASES,SITES,BANDS,score,sc,H,sha,Path
import numpy as np


def agreement(t,x,y):
    stats=score(y,x)
    consistent=(x>0)&(y>0)|(x<0)&(y<0)
    n=int((y!=0).sum())
    wrong=(~consistent)&(y!=0)
    longest=0
    duration=0
    for i,z in enumerate(wrong):
        if not i or t[i]-t[i-1]!=900:
            duration=0
        duration=duration+1 if z else 0
        longest=max(longest,duration)
    exact=t%H==0
    ok=np.diff(t[exact])==H
    dx,dy=(np.diff(z[exact])[ok] for z in (x,y))
    active=dy!=0
    stats.update(mean=float(x.mean()),median=float(np.median(x)),wrong=int(wrong.sum()),
                 longest_quarters=longest,agreement=float(consistent.sum()/n) if n else None,
                 change_pairs=len(dx),change_cor=sc.cor(dx,dy),
                 change_agreement=float((dx[active]*dy[active]>0).mean()) if active.any()else None)
    return stats


def contrasts(t,h,records):
    a,b=(records[s] for s in SITES[:2])
    y=b[0]-a[0]
    methods={k:b[1][k]-a[1][k] for k in a[1] if k in b[1]}
    result={}
    for tag,(lo,hi) in BANDS.items():
        ix=np.isfinite(y)&(h>lo)&(h<=hi)
        r=result[tag]=dict(n=int(ix.sum()),supported=bool(ix.sum()>=24))
        if ix.any():
            r.update(mean=float(y[ix].mean()),median=float(np.median(y[ix])),
                     ties=int((y[ix]==0).sum()),negative=int((y[ix]<0).sum()))
            r["methods"]={k:agreement(t[ix],x[ix],y[ix])for k,x in methods.items()}
    return result


def envelope(t,y,x):
    valid=np.isfinite(y)
    series=x[valid]
    y=y[valid]
    t=t[valid]
    if not len(t):
        return dict(n=0)
    lower=series.min(axis=1)
    upper=series.max(axis=1)
    optimistic=score(y,np.clip(y,lower,upper))
    out=dict(n=len(t),below=int((y<lower).sum()),above=int((y>upper).sum()),bound=optimistic)
    out["positions"]=[score(y,v) for v in series.T]
    if len(t)>=288 and np.ptp(t)>=72*H:
        observed=sc.tide(t,y)
        out["observed"]=observed
        for row,v in zip(out["positions"],series.T,strict=True):
            fit=sc.tide(t,v)
            if fit and observed:
                row["ratio"]=fit["amplitude"]/observed["amplitude"]
                row["offset"]=(fit["peak_h"]-observed["peak_h"]+sc.M2/2)%sc.M2-sc.M2/2
    return out


def evaluate():
    scores={}
    files={}
    for case in CASES:
        t,h,records,src=inputs(case)
        files.update(src)
        scores[case]=dict(gradients=contrasts(t,h,records),
               envelope={s:{m:envelope(t,row[0],x)for m,x in row[2].items()} for s,row in records.items()})
    files["gradient.py"]=sha(Path(__file__))
    return dict(scores=scores,source=files)
