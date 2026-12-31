"""Measure the zero-lag seam without altering the operational correlation API."""
from __future__ import annotations

import numpy as np

from clock_files import PREDICTION, OBSERVATION, STEP, sf
from tide_transfer import BUFFER, DAY, HORIZON, WEEK
from forward import delta, fit

ARMS = ("signed","differences","distinct")
METHODS = ("tide",)+ARMS


def signed_lag(y, tide, lag=0, limit=8):
    """Compare the same measured instants for negative, zero and positive lags."""
    if y.shape!=tide.shape or y.ndim!=1 or limit<1 or lag<0:
        raise ValueError("invalid paired series")
    idx = np.arange(limit+lag,len(y)-limit)
    if len(idx)<96:
        return None
    shifts = np.arange(-limit,limit+1)
    pairs = idx[None,:]-shifts[:,None]
    a = y[idx]
    b = tide[pairs]
    if lag:
        a = a-y[idx-lag]
        b = b-tide[pairs-lag]
    keep = np.isfinite(a) & np.isfinite(b).all(axis=0)
    if keep.mean()<.8 or keep.sum()<96:
        return None
    a,b = a[keep],b[:,keep]
    a = a-a.mean()
    b = b-b.mean(axis=1,keepdims=True)
    norm = np.linalg.norm(a)*np.linalg.norm(b,axis=1)
    if norm.min()<=1.e-12:
        return None
    corr = (b@a)/norm
    i = int(np.argmax(corr))
    if i in (0,len(corr)-1) or corr[i]<.5:
        return None
    left,peak,right = corr[i-1:i+2]
    curve = left-2*peak+right
    if not curve < -1.e-12:
        return None
    frac = .5*(left-right)/curve
    if abs(frac)>.500001:
        return None
    return float(shifts[i]+frac)


def same_reference(observations,predictions):
    if not observations or not predictions:
        raise ValueError("station identifiers required")
    return observations==predictions


def levels(y,astro,site):
    sf.require(y.shape==(WEEK+1,) and len(astro)==len(y)+HORIZON+2*BUFFER and
               np.isfinite(y[-1]) and np.isfinite(astro).all(),"input extent")
    tide = astro[BUFFER:BUFFER+len(y)]
    _,_,reference = fit(y,astro[BUFFER:],7)
    original = reference["shift"]
    same = same_reference(OBSERVATION[site],PREDICTION[site])
    plain = signed_lag(y,tide)
    estimates = dict(tide=original,signed=plain,differences=signed_lag(y,tide,24),
                     distinct=original if same else plain)
    forecasts,record = {},{}
    for name,shift in estimates.items():
        if name!="tide" and (shift is None or (name=="distinct" and same)):
            forecasts[name] = forecasts["tide"]
            record[name] = dict(record["tide"],status="same reference" if shift is not None else "fallback")
            continue
        if name=="distinct":
            forecasts[name],record[name]=forecasts["signed"],record["signed"]
            continue
        if name=="tide":
            gain,offset = reference["scale"],reference["offset"]
        else:
            # Match the existing gain/offset estimator on the earlier segment.
            # Short gaps inside that segment are treated as in the reference.
            ids = np.flatnonzero(np.isfinite(y))
            window = slice(ids[0],ids[-1]+1)
            obs = np.interp(np.arange(len(y)),ids,y[ids])[window]
            pre = np.asarray(delta.shifted(tide[window].tolist(),shift),dtype=float)
            valid = np.isfinite(pre)
            x,r = pre[valid],obs[valid]
            xc = x-x.mean()
            gain = float(xc@(r-r.mean())/(xc@xc))
            offset = float(r.mean()-gain*x.mean())
        full = np.asarray(delta.shifted(astro.tolist(),shift),dtype=float)
        start = BUFFER+WEEK
        base = full[start:start+HORIZON+1]*gain+offset
        joined = base+(y[-1]-base[0])*np.maximum(0.,1.-np.arange(HORIZON+1)/DAY)
        sf.require(np.isfinite(joined).all() and abs(joined[0]-y[-1])<1.e-10,"join")
        forecasts[name] = np.maximum(0,joined[1:]) if site=="MRZ" else joined[1:]
        record[name] = dict(shift_min=float(shift*STEP/60),gain=gain,offset=offset,status="fit")
    return forecasts,record


def synthetic():
    def wave(x):
        return .8*np.cos(2*np.pi*x/12.42)+.33*np.sin(2*np.pi*x/24.)
    t = np.arange(-WEEK-BUFFER,HORIZON+BUFFER+1)/4.
    a = wave(t)
    truth = []
    short = t[BUFFER:BUFFER+WEEK+1]
    for minute in range(-12,13):
        y = wave(short-minute/60)
        values,fits = levels(y,a,"Alameda")
        base,_ = levels(y+2.,a+.5,"Alameda")
        for tag in METHODS:
            np.testing.assert_allclose(values[tag]+2.,base[tag],rtol=0,atol=1.e-10)
        truth.append(dict(imposed=minute,**{k:v["shift_min"] for k,v in fits.items()}))
    y = wave(short)
    y[1::3]=np.nan
    values,info = levels(y,a,"San Francisco")
    sf.require(values["distinct"] is values["tide"] and values["signed"] is values["tide"],
               "fallback identity")
    sf.require(signed_lag(np.ones(500),np.ones(500)) is None and
               signed_lag(np.arange(48.),np.arange(48.)) is None,"flat or brief")
    error = {tag:max(abs(d[tag]-d["imposed"]) for d in truth) for tag in METHODS}
    return dict(cases=truth, maximum_min=error)
