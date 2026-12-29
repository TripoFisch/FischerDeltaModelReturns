"""Pressure, conductivity and operating controls, each scored on unchanged clocks."""
import json as json
from pathlib import Path as Path
import sys
from unittest.mock import patch as patch

import numpy as np

import gate_scores as gs
import tp_hydro_stage as water
import tp_switch as ts
from marsh import HERE,MC,CASES as CASES,clock,save,sha
from node_recheck import trace,read as read,verified_load as verified_load
from node197_geometry import normalize


def hydraulic(c,a):
    d=trace(c,a)
    x=MC/(c+"-"+a+"-pins.npz")
    if "demand" in d:
        assert sha(x)==d["demand"]["readings"] and d["demand"]["reproduced"]
        with np.load(x) as f:t,h,down,p,i,o,q=f["series"].T
        return t,h,p,i,None,o,q
    if "intake" in d:
        x=MC/(c+"-"+a+"-intake.npz")
        assert sha(x)==d["intake"]["archive"]
        with np.load(x) as f:return tuple(f["levels"].T)
    if "resection" in d:
        assert d["resection"]["valid"] and sha(x)==d["resection"]["readings"]
        with np.load(x) as f:return tuple(f["series"].T)
    assert a in ("nbase","vmin","vmint","vminswap")
    with ts.repeat(c,a) as h:
        return h["times"],h["levels"][:,0],None,None,None,None,None


def gauge(c,a,observed):
    full,z,p,i,k,o,q=hydraulic(c,a)
    with ts.repeat(c,a) as replay:
        np.testing.assert_array_equal(full,replay["times"])
        np.testing.assert_array_equal(z,replay["levels"][:,0])
        command=replay["applied"]
        actual=replay["effective"]
    issue,end=clock(c)
    t=observed["t"]
    legal=(full>issue)&(full%900==0)
    np.testing.assert_array_equal(t,full[legal])
    h=(t-issue)/3600
    pairs={"151":(z,observed["TPP"])}
    if p is not None:pairs.update(TPP=(p,observed["TPP"]))
    if i is not None:
        pairs.update(TPI=(i,observed["TPI"]),TPS=(o,observed["TPS"]),
             pressure=(o-i,observed["TPS"]-observed["TPI"]),
             drawdown=(i-p,observed["TPI"]-observed["TPP"]))
    if k is not None:
        pairs.update(at_TPI=(k,observed["TPI"]),pressure2=(o-k,observed["TPS"]-observed["TPI"]))
    result={}
    s=full>issue
    for name,(left,right) in pairs.items():
        periods=result[name]={}
        for label,(lo,hi) in water.DATES.items():
            mask=(h>lo)&(h<=hi)
            periods[label]=water.stage(t[mask],right[mask],left[legal][mask])
    controls={}
    for span,valid in (("pre",~s),("after",s)):
        rate=-command[valid].sum(axis=1)
        controls[span]=dict(n=int(valid.sum()),on=(rate>0).sum(),nonzero_steps=np.sum(
            (command[valid,0]!=0.)|(command[valid,1]!=0.)),
            toggles=np.sum((rate[1:]>0)!=(rate[:-1]>0)),mean=z[valid].mean(),minimum=z[valid].min(),
            gross_m3=rate.sum()*300,delivered_m3=-300*actual[valid].sum())
    return dict(measurements=result,demand=controls,steps=len(trace(c,a)["subdivided"]))


def local(c,arms):
    file=gs.PRIOR/(c+"-observed.npz")
    with np.load(file) as f:
        t=f["t"]
        h=(t-clock(c)[0])/3600
        o=f["actual"]
        names=f["names"].tolist()
        hold=f["hold"]
    col=names.index(ts.ci.TP)
    estimates={}
    for arm,alias in arms.items():
        with gs.get(c,alias) as f:
            np.testing.assert_array_equal(f["t"],t)
            estimates[arm]=f["y"]
    report={}
    for b,(lo,hi) in {**gs.ts.BANDS,**water.DATES}.items():
        m=(h>lo)&(h<=hi)
        sites={}
        for j,name in enumerate(names):
            ok=m&np.isfinite(o[:,j])
            if ok.sum()<24:continue
            r=sites[name]={a:gs.stats(y[:,j],o[:,j],ok) for a,y in estimates.items()}
            if np.isfinite(hold[j]):r["hold"]=gs.stats(np.full(len(h),hold[j]),o[:,j],ok)
        base=list(arms)[0]
        row=report[b]=dict(count=len(sites),all={},TPP=sites.get(ts.ci.TP))
        for a in arms:
            full=[r[a]["rmse"] for r in sites.values()]
            changed=[r[a]["rmse"]/max(1.e-12,r[base]["rmse"])-1. for r in sites.values()]
            pairs=[r for r in sites.values() if "hold" in r]
            row["all"][a]=dict(mean=np.mean(full),largest=max(changed),winner_count=sum(x<0 for x in changed),
                  greater_than_5pct={name:y for name,y in zip(sites,changed,strict=True) if y>.05},
                  hold_pairs=len(pairs),hold_wins=sum(r[a]["rmse"]<r["hold"]["rmse"] for r in pairs))
            k=m&(t%3600==0)&np.isfinite(o[:,col])
            if k.sum()>=24:row["all"][a].update(whole_hours=gs.stats(estimates[a][:,col],o[:,col],k))
    return {"observations":sha(file),"scores":report}


def compare(name,dates,arms):
    result={}
    for c in dates.split(","):
        x=water.obs(c)
        q={a:a for a in arms}
        measured={a:gauge(c,b,x) for a,b in q.items()}
        scores=local(c,q)
        for a,k in measured.items():
            g=k["measurements"]
            section=scores["scores"]["whole"]
            def read_field(s):
                return round(g[s]["whole"]["raw"],4) if s in g and "raw" in g[s]["whole"] else None
            print(c,a,*(read_field(s) for s in ("151","TPP","TPI","TPS","pressure")),
                  round(section["TPP"][a]["rmse"],3) if section["TPP"] else None,
                  round(section["all"][a]["mean"],4),k["demand"]["after"]["toggles"])
        result[c]=dict(pressure=measured,ec=scores,source={a:sha(HERE/(c+"-"+a+"-trace.json")) for a in arms})
    save(name+"-response.json",normalize(result))


if __name__=="__main__":compare(sys.argv[1],sys.argv[2],sys.argv[3:])
