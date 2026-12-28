"""Do the observed strong-flow intervals overlap a held boundary setting?"""
from pathlib import Path
import numpy as np
import clock_rule as c


def stats(observed,model):
    d=model-observed
    if not len(d):
        return dict(n=0)
    return dict(n=len(d),bias=float(d.mean()),rms=float(np.mean(d*d)**.5),
                mae=float(np.mean(abs(d))),wrong=int(((observed<0)!=(model<0)).sum()))


def evaluate():
    m,a,settings,t,q=c.sources()
    rule=m["rule"]
    lo,hi=m["origin"],m["end"]
    idx=np.searchsorted(settings[:,0],t)
    assert np.array_equal(settings[idx,0],t) and t[0]==lo and t[-1]==hi
    positions=settings[idx,1]
    cuts=np.r_[True,np.diff(settings[:,1])!=0]
    known=a[(a[:,0]>lo-6*c.H)&(a[:,0]<=lo)]
    fixed=known[-1] if len(known) else None
    raw=a[(a[:,0]>lo)&(a[:,0]<=hi)]
    j=np.searchsorted(t,raw[:,0])
    assert np.array_equal(t[j],raw[:,0])
    strong=abs(raw[:,1])>=rule["open_above"]
    pairs=np.flatnonzero(np.diff(raw[strong,0])<=rule["max_gap_h"]*c.H)
    valid=raw[strong,0][np.unique(np.r_[pairs,pairs+1])]
    extended=a[(a[:,0]>lo-2*c.D)&(a[:,0]<=hi)]
    intervals=c.gates.states_by_rule(extended[:,:2].tolist(),rule)
    gaps=[[int(raw[i,0]),int(raw[i+1,0])] for i in np.flatnonzero(np.diff(raw[:,0])>c.H)]
    groups={}
    for name,mask in (("all",np.ones(len(raw),bool)),("large",strong),("confirmed",np.isin(raw[:,0],valid)),
                      ("low",~strong),("open",positions[j]==rule["open"]),("closed",positions[j]==rule["closed"])):
        target=raw[mask,1]
        groups[name]=dict(reference=stats(target,q[j][mask]),
                         hold=stats(target,fixed[1]) if fixed is not None else None)
    evidence={name:[] for name in ("unknown","strong","quiet")}
    for stamp in range(lo,hi-8*c.H+1,c.H):
        category={None:"unknown",True:"strong",False:"quiet"}[c.evidence(a,stamp,rule)]
        evidence[category].append(int(stamp))
    files=(Path(__file__),Path(c.__file__),c.FILE,c.PREVIOUS,Path(c.gates.__file__))
    return dict(changes=settings[cuts].tolist(),positions=np.unique(positions).tolist(),
          threshold=rule["open_above"],issue_hold=fixed.tolist() if fixed is not None else None,
          first=int(raw[0,0]),last=int(raw[-1,0]),large_times=raw[strong,0].tolist(),
          confirmed=valid.tolist(),diagnostic_changes=intervals,gaps=gaps,windows=evidence,
          results=groups,hashes={p.name:c.sha(p) for p in files})
