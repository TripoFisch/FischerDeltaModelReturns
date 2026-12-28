"""Clock support and signed discharges over each scored quarter hour."""
from pathlib import Path
import json
import numpy as np

import transect_scores as scores


def paired(raw,origin):
    obs=raw[raw[:,0]>origin]
    assert len(obs)==len(dict(obs))
    return dict(obs)


def clock(info,data,site):
    obs=paired(data[site+"_raw"],info["origin"])
    valid=np.isfinite(data[site][:,0])
    seen=dict(zip(data["t"][valid],data[site][valid,0]))
    ticks=sorted(set(obs)&set(seen))
    return dict(raw=len(obs),scored_clock=len(seen),common=len(ticks),
                raw_off_quarter=sum(int(t%900!=0) for t in obs),
                match=sum(int(obs[t]==seen[t]) for t in ticks),
                raw_step_s=float(np.median(np.diff(sorted(obs)))) if len(obs)>1 else None)


def branches(info,data,rows,site):
    days,ok,held=scores.supported(info,data,rows,site)
    axis=data["water_time"]
    indices=np.searchsorted(axis,data["t"])[:,None]+np.arange(-2,1)
    assert np.array_equal(axis[indices],data["t"][:,None]+300*np.arange(-2,1))
    water=data[site+"_water"]
    assert water.shape==(len(axis),3) and np.isfinite(water).all()
    ends=water[indices,:2].mean(axis=1)
    signs={"positive":(ends>0).all(axis=1),"negative":(ends<0).all(axis=1)}
    signs["mixed_or_zero"]=~(signs["positive"]|signs["negative"])
    out={}
    for band,(lo,hi) in scores.BANDS.items():
        group={}
        for sign,active in signs.items():
            mask=ok&active&(days>=lo)&(days<=hi)
            x=data[site][mask]
            result=dict(n=len(x))
            if len(x):
                result.update(obs=float(x[:,0].mean()),q=float(ends[mask].mean()),
                              free=scores.metrics(x[:,1]-x[:,0]),analysis=scores.metrics(x[:,2]-x[:,0]),
                              hold=scores.metrics(held-x[:,0]) if held is not None else None)
            group[sign]=result
        if min(group[k]["n"] for k in ["positive","negative"])>=48:
            group["bias_difference"]={j:group["positive"][j]["bias"]-group["negative"][j]["bias"]
                                      for j in ["analysis","free"]}
        out[band]=group
    return out


def evaluate():
    cases={}
    for name in scores.CASES:
        info,data,rows,receipt=scores.load(name)
        records={k:clock(info,data,k) for k in scores.SITES}
        a,b=[paired(data[k+"_raw"],info["origin"]) for k in ["SJJ","JER"]]
        same=sorted(set(a)&set(b))
        delta=np.array([a[t]-b[t] for t in same])
        other=dict(sjj=len(a),jer=len(b),common=len(same),exact=int((delta==0).sum()),
                   errors=scores.metrics(delta) if len(same) else None)
        cases[name]=dict(receipt=receipt,clock=records,jersey=other,
            signed={k:branches(info,data,rows,k) for k in scores.SITES})
    return dict(events=cases,sha256={p.name:scores.digest(p) for p in [Path(__file__),Path(scores.__file__)]})


if __name__=="__main__":print(json.dumps(evaluate(),allow_nan=False,indent=2))
