"""Screen a sub-step lag only where two different stations map to zero."""
from __future__ import annotations

import numpy as np

from clock_edge_files import STEP, sf
from clock_math import signed_lag
from tide_transfer import BUFFER, DAY, HORIZON, WEEK
from forward import delta, fit

METHODS=("tide","level","changes","stable")


def candidates(y,astro,reference,observed,predicted):
    # Preserve the identical reference tuple whenever a precondition fails.
    arms={name:reference for name in METHODS}
    if (not observed or not predicted or observed==predicted or reference[0]!=0. or
            len(y)!=len(astro) or not np.isfinite(astro).all() or not np.isfinite(y[-1])):
        return arms
    primary=signed_lag(y,astro)
    alternate=signed_lag(y,astro,24)
    midpoint=len(y)//2
    halves=(signed_lag(y[:midpoint],astro[:midpoint]),
            signed_lag(y[midpoint:],astro[midpoint:]))
    stable=None
    if primary is not None and all(h is not None and h*primary>0 and abs(h)<.5 for h in halves):
        stable=primary
    idx=np.flatnonzero(np.isfinite(y))
    if len(idx)<96:
        return arms
    use=slice(idx[0],idx[-1]+1)
    measured=np.interp(np.arange(len(y)),idx,y[idx])[use]
    for tag,shift in (("level",primary),("changes",alternate),("stable",stable)):
        if shift is None or not 0<abs(shift)<.5:
            continue
        z=np.asarray(delta.shifted(astro[use].tolist(),shift),dtype=float)
        ids=np.isfinite(z)
        xx,yy=z[ids],measured[ids]
        x=xx-xx.mean()
        if (x@x)<1.e-12:
            continue
        gain=float(x@(yy-yy.mean())/(x@x))
        offset=float(yy.mean()-gain*xx.mean())
        if np.isfinite(gain+offset) and gain>0:
            arms[tag]=(shift,gain,offset)
    return arms


def calculate(y,astro,observed,predicted,floor):
    horizon=len(astro)-len(y)-2*BUFFER
    sf.require(len(y)==WEEK+1 and 0<horizon<=HORIZON and np.isfinite(astro).all(),"time support")
    _,_,spec=fit(y,astro[BUFFER:],7)
    control=(spec["shift"],spec["scale"],spec["offset"])
    candidates_by_key=candidates(y,astro[BUFFER:BUFFER+len(y)],control,observed,predicted)
    levels,terms={},{}
    for key,params in candidates_by_key.items():
        lag,gain,offset=params
        terms[key]=dict(lag_min=float(lag)*STEP/60,gain=float(gain),offset=float(offset),
                        changed=params is not control)
        if key!="tide" and params is control:
            levels[key]=levels["tide"]
            continue
        start=BUFFER+len(y)-1
        raw=np.asarray(delta.shifted(astro.tolist(),lag),dtype=float)
        stage=raw[start:start+horizon+1]*gain+offset
        joined=stage+(y[-1]-stage[0])*np.maximum(0.,1.-np.arange(horizon+1)/DAY)
        sf.require(np.isfinite(joined).all() and abs(joined[0]-y[-1])<1.e-10,"continuous")
        levels[key]=np.maximum(0.,joined[1:]) if floor else joined[1:]
    return levels,terms


def check():
    def wave(x):
        return .8*np.cos(2*np.pi*x/12.42)+.33*np.sin(2*np.pi*x/24.)
    t=np.arange(-WEEK-BUFFER,HORIZON+BUFFER+1)/4
    a=wave(t)
    short=t[BUFFER:BUFFER+WEEK+1]
    stats={}
    for minutes in (-44,-12,-5,5,12,44):
        y=wave(short-minutes/60)
        fields,params=calculate(y,a,"A","B",False)
        same,spec=calculate(y,a,"A","A",False)
        sf.require(all(arr is same["tide"] for arr in same.values()),"same-site mutation")
        if abs(minutes)>7:
            sf.require(all(arr is fields["tide"] for arr in fields.values()),"resolved delay changed")
        else:
            for name in METHODS[1:]:
                sf.require(abs(params[name]["lag_min"]-minutes)<.15,"endpoint recovery")
        displaced,_=calculate(y+2,a+.5,"A","B",False)
        for name in METHODS:
            np.testing.assert_allclose(fields[name]+2,displaced[name],atol=1.e-10,rtol=0)
        stats[str(minutes)]={k:r["lag_min"] for k,r in params.items()}
    raw=(0.,1.,0.)
    for y in (np.ones(len(short)),np.full(len(short),np.nan)):
        sf.require(all(v is raw for v in candidates(y,a[BUFFER:BUFFER+len(y)],raw,"A","B").values()),"fallback")
    return stats
