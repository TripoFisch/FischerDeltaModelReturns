"""Distinguish time selection from the effect of tidal averaging."""
from pathlib import Path
import json
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

from hydro import HERE,HISTORY,compare,inputs,stat,WATER
from skill import digest


def support(t, up, down, fraction):
    # At a gap all three terms have zero weight. No interpolation over a gap.
    weights=np.r_[0.5,np.ones(99),0.5]
    shared=np.isfinite(up[:,0])&np.isfinite(down[:,0])
    w=sliding_window_view(shared,101)*weights
    ok=w.sum(axis=1)>=100*fraction
    if not ok.any():
        return {"n":0}
    u=w[ok]
    u/=u.sum(axis=1,keepdims=True)
    clock=t[50:-50][ok]
    result={"n":len(clock),"first_h":float(clock.min()/3600),"last_h":float(clock.max()/3600)}
    for name,arr in (("up",up),("sum",down),("reach",down-up)):
        summaries=result[name]={}
        for k,col in enumerate(("Sturgeon","DSM2","hold"),1):
            e=np.where(shared,arr[:,k]-arr[:,0],0.)
            windows=sliding_window_view(e,101)[ok]
            daily=np.sum(windows*u,axis=1)
            raw_bias=float((windows*u).sum()/len(u))
            assert abs(raw_bias-daily.mean())<1e-8
            summaries[col]={**stat(daily),"same_support_raw_bias":raw_bias,
                            "same_support_raw_rms":float(np.mean((windows*windows*u).sum(axis=1))**0.5)}
    return result


def evaluate():
    a,obs=inputs()
    vals={}
    for site,ch in (("FPT",414),("11447650",414),("SUT",379),("SSS",383),("SDC",421)):
        t,vals[site],_=compare(a,obs,site,ch)
    assert np.all(np.diff(t)==900)
    s=vals["SUT"]+vals["SSS"]+vals["SDC"]
    diff=vals["FPT"][:,0]-vals["11447650"][:,0]
    match=diff[np.isfinite(diff)]
    out={"common":dict(n=len(match),**stat(match)),
         "sha256":{p.name:digest(p) for p in [Path(__file__),HERE/"hydro.py",HISTORY,WATER]}}
    for site in ("FPT","11447650"):
        if site!="FPT" and out["common"]["rms"]>2:
            out[site]={"excluded":True}
            continue
        out[site]={str(x):support(t-a["origin"],vals[site],s,x/100) for x in (90,100)}
    return out


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
