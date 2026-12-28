"""Observed post-origin flow on common timesteps and independent water balances."""
import csv
import json
from pathlib import Path

import numpy as np

from skill import GAUGES, HERE, PREV, digest

HISTORY = HERE.parent/"bay_clock_20261227/history.csv"
WATER = HERE/"water.npz"
RECEIPT = HERE/"hydro.json"
FIELDS = ("Sturgeon", "DSM2", "hold")


def inputs():
    meta = json.loads(RECEIPT.read_bytes())
    assert meta["water_sha256"] == json.loads(PREV.read_bytes())["own_water_sha256"]
    for p in (WATER, PREV, HERE/"capture.py"):
        assert meta["sha256"][p.name] == digest(p)
    with np.load(WATER,allow_pickle=False) as f:
        data = {k:f[k].astype(float) if f[k].dtype.kind=="f" else f[k] for k in f.files}
    data.update(origin=meta["origin"],end=meta["end"])
    assert np.all(np.diff(data["t"])==300) and data["t"][-1]==data["end"]
    q = data["inst"]
    w = meta["theta"]
    assert np.allclose(data["q"][1:],q[1:]*w+q[:-1]*(1-w),atol=1e-5,rtol=1e-6)
    vals = {s:{} for s in ("FPT","SUT","SSS","SDC","11447650","Mallard")}
    with HISTORY.open() as f:
        for r in csv.DictReader(f):
            if r["site"] in vals and r["period"]=="november":
                assert r["unit"]=="m3/s"
                vals[r["site"]][int(r["time"])]=float(r["value"])
    for t,q,u in json.loads(GAUGES.read_bytes())["mallard_q"]:
        assert u=="m3/s" and t not in vals["Mallard"]
        vals["Mallard"][t]=q
    return data,vals


def stat(x):
    return {"mean":float(x.mean()),"rms":float(np.mean(x*x)**0.5),"peak":float(abs(x).max())}


def score(y):
    assert np.isfinite(y).all()
    ref=y[:,0]
    result={"n":len(y),"observed_mean":float(np.mean(ref))}
    for k,x in zip(FIELDS,y.T[1:]):
        result[k]=dict(**stat(x-ref),wrong_sign=int(((x<0)!=(ref<0)).sum()),
                       corr=float(np.corrcoef(x,ref)[0,1]) if np.ptp(x)>0 and np.ptp(ref)>0 else None)
    return result


def compare(a,gauges,site,channel,endpoint=None):
    times=a["t"]
    mask=(times>a["origin"])&(times%900==0)
    t=times[mask]
    measured=gauges[site]
    reading=max(k for k in measured if 0<=a["origin"]-k<=21600)
    j=a["ids"].tolist().index(channel)
    def at(key):
        f=a[key][mask,j]
        return f.mean(axis=1) if endpoint is None else f[:,endpoint]
    y=np.column_stack(([measured.get(k,np.nan) for k in t],at("q"),at("ref"),
                       np.full(len(t),measured[reading])))
    return t,y,dict(hold_age=int(a["origin"]-reading),**score(y[np.isfinite(y[:,0])]))


def filter_day(t,x):
    # Piecewise-linear time integral over exactly 25 hours with no interpolated gaps.
    w=np.ones(101)*0.01
    w[[0,-1]]/=2
    ok=t[100:]-t[:-100]==90000
    return np.stack([np.convolve(v,w,"valid")[ok] for v in x.T],axis=1)


def attribution(t,up,down):
    out={}
    for lag in (0,3):
        n=lag*4
        a,b=up[:len(t)-n],down[n:]
        keep=np.isfinite(a[:,0]) & np.isfinite(b[:,0])
        u,d,ts=a[keep],b[keep],t[n:][keep]
        group=out[str(lag)]={}
        for name,x,y in (("paired",u,d),("smoothed",filter_day(ts,u),filter_day(ts,d))):
            result=group[name]={"upstream":score(x),"sum":score(y),"change":score(y-x)}
            # Exact decomposition retains the covariance term. No independence assumption.
            for j,key in enumerate(FIELDS,1):
                eu=x[:,j]-x[:,0]
                ed=y[:,j]-y[:,0]
                reach=ed-eu
                assert np.allclose(ed**2,eu**2+reach**2+2*eu*reach)
                result[key+"_cross_term"]=float(2*np.mean(eu*reach))
    return out


def storage(a,ref):
    # Midpoint approximation: exactly half the stored volume of boundary channels.
    q,v,ext=(a[k] for k in (("ref","ref_v","ref_step") if ref else ("q","v","step")))
    idx=a["ids"].tolist().index
    cut=[idx(c) for c in (414,379,383,421)]
    inside=[idx(c) for c in range(415,421)]
    mask=a["t"]>a["origin"]
    lateral=ext[:,np.isin(a["xnodes"],np.arange(335,342))].sum(axis=1)
    volume=v[:,inside].sum(axis=1)+v[:,cut].sum(axis=1)/2
    net=q[:,cut[0]].mean(axis=1)-q[:,cut[1:]].mean(axis=2).sum(axis=1)+lateral
    rate=np.diff(volume)/300
    residual=net[mask]-rate[mask[1:]]
    return {"unclosed":stat(residual),"lateral":stat(lateral[mask]),
            "storage_rate":stat(rate[mask[1:]]),"net_m3":float(net[mask].sum()*300),
            "volume_change_m3":float(volume[-1]-volume[~mask][-1])}


def evaluate():
    a,gauges=inputs()
    out={"sha256":{p.name:digest(p) for p in [WATER,RECEIPT,HISTORY,GAUGES,Path(__file__)]}}
    series={}
    for site,channel in (("FPT",414),("SUT",379),("SSS",383),("SDC",421),("11447650",414)):
        t,series[site],out[site]=compare(a,gauges,site,channel)
    out["quarters"]=len(t)
    branches=series["SUT"]+series["SSS"]+series["SDC"]
    out["sum"]=score(branches[np.isfinite(branches[:,0])])
    out["balance"]={"Sturgeon":storage(a,False),"DSM2":storage(a,True)}
    out["reach"]=attribution(t,series["FPT"],branches)
    return out


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
