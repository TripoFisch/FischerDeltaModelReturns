"""Evaluate issue-time wave transfers on common measurement and forecast hours."""
from collections import defaultdict
import json
from pathlib import Path
import numpy as np

import signals
from collect import HERE,MAIN,ORIGINS,START,sha

BANDS=[(1,6),(7,12),(13,24),(25,48),(49,72),(73,120),(121,168),(169,336)]
NATIVE=HERE.parent/"bay_sacramento_20261227/comparison.json"


def metrics(q,y):
    e=q-y
    return dict(rms=float(np.mean(e**2)**.5),mae=float(np.abs(e).mean()),
                bias=float(e.mean()),minimum=float(q.min()),negative=int((q<0.).sum()))


def summarize(v,y,mask,origins):
    ix=mask&np.isfinite(y)
    valid=ix&np.all([np.isfinite(m) for m in v.values()],axis=0)
    starts=len(np.unique(origins[valid]))
    row=dict(possible=int(mask.sum()),observed=int(ix.sum()),paired=int(valid.sum()),
             starts=starts,supported=bool(starts>=4 and valid.sum()>=24))
    if valid.any():
        row["methods"]={k:metrics(q[valid],y[valid]) for k,q in v.items()}
    return row


def compare(entries):
    n_missing=sum(r is None for _,r in entries)
    good=[(o,r) for o,r in entries if r is not None]
    if not good:
        return dict(issues=len(entries),missing=n_missing)
    h=np.concatenate([r["h"] for o,r in good])
    y=np.concatenate([r["actual"] for o,r in good])
    origins=np.concatenate([np.full(len(r["h"]),o) for o,r in good])
    near=np.array([r["nearest"] for o,r in good])
    total=np.array([r["elapsed"] for o,r in good])
    first=h<=np.repeat(near,[len(r["h"]) for o,r in good])
    moving=h<=np.repeat(total,[len(r["h"]) for o,r in good])
    complete=np.concatenate([np.full(len(r["h"]),r["h"][-1]==336) for o,r in good])
    v={k:np.concatenate([r["values"][k] for o,r in good]) for k in good[0][1]["values"]}
    all_hours=dict(through_first=first,after_first=(~first)&moving,late=~moving,
                   first12=h<=12,all=h>=1,full_origin=complete)
    for lo,hi in BANDS:
        sel=(h>=lo)&(h<=hi)
        all_hours[str(lo)+"-"+str(hi)]=sel
        all_hours["full_"+str(lo)+"-"+str(hi)]=sel&complete
    results={label:summarize(v,y,mask,origins) for label,mask in all_hours.items() if mask.any()}
    return dict(issues=len(entries),missing=n_missing,nearest=[float(near.min()),float(near.max())],
                total=[float(total.min()),float(total.max())],bands=results,
                negatives={k:int((q<0).sum()) for k,q in v.items()})


def provider(r,target,origin):
    reference=json.loads(NATIVE.read_bytes())
    assert origin==reference["issue"] and reference["columns"]==["lead_hours","measured","cnrfc","joined","hold"]
    k=dict(zip(MAIN[1:],("BDBC1","CLUC1","WLKC1")))[target]
    values=np.array(reference["series"][k]["rows"])
    hours=values[:,0].astype(int)
    assert np.array_equal(hours,np.arange(1,16))
    if r is None:return dict(missing=True)
    ix=hours-1
    assert np.array_equal(r["actual"][ix],values[:,1])
    assert np.array_equal(r["values"]["held"][ix],values[:,4])
    v={name:arr[ix] for name,arr in r["values"].items()}
    v.update(cnrfc=values[:,2],joined=values[:,3])
    out={}
    for lo,hi in [(1,6),(7,15),(1,15)]:
        result=summarize(v,values[:,1],(hours>=lo)&(hours<=hi),np.full(len(ix),origin))
        out[f"{lo}-{hi}"]=result
    return out


def evaluate():
    groups=defaultdict(list)
    native={}
    fixed={}
    for period,o,s,r in signals.cases():
        groups[period,s].append((o,r))
        if o in ORIGINS[period]:
            entry=compare([(o,r)])
            if r is not None:
                entry.update(paths=r["paths"],end_hour=int(r["h"][-1]))
            fixed.setdefault(str(o),{})[s]=entry
        if o==ORIGINS["november"][-1]:
            native[s]=provider(r,s,o)
    by_event={period:{s:compare(groups[period,s]) for s in MAIN[1:]} for period in START}
    files=[HERE/"arrivals.json",Path(__file__),Path(signals.__file__),NATIVE,Path(signals.model.__file__),
           Path(signals.model.__file__).parent/"channel.py"]
    return dict(periods=by_event,fixed=fixed,provider=native,inputs={f.name:sha(f) for f in files})


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
