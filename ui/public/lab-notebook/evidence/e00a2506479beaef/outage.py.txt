"""Check the surviving instrument's own clock across the other site's outage."""
from pathlib import Path
from unittest.mock import patch
import sys
import numpy as np
HERE=Path(__file__).resolve().parent
PRIOR=HERE.parent/"bay_thermal_consensus_20261228"
sys.path.insert(0,str(PRIOR))
import evidence
import impact
from continuity import assess,Assessment,available,HOUR,LIMIT_C


def bridge(a,b,t,*,receipt):
    earlier=assess(a,b,t,receipt=receipt)
    blank=Assessment(earlier.status,earlier.varying)
    if earlier.status!="sustained":
        return blank
    x,y=(available(v,t,receipt=receipt)for v in (a,b))
    ts,i,j=np.intersect1d(x[:,0],y[:,0],return_indices=True,assume_unique=True)
    delta=x[i,1]-y[j,1]
    ok=np.flatnonzero(abs(delta)<=LIMIT_C)
    if not len(ok):
        return blank
    k=ok[-1]
    if t-ts[k]>24*HOUR or ts[k+1]-ts[k]<=HOUR:
        return blank
    if np.any(np.diff(ts[k+1:])>HOUR)or np.any(np.sign(delta[-1])*delta[k+1:]<=LIMIT_C):
        return blank
    candidates=[]
    for side,(primary,other)in enumerate(((x,y),(y,x))):
        v=primary[primary[:,0]>=ts[k]]
        q=other[other[:,0]>=ts[k]]
        if np.any(np.diff(v[:,0])>HOUR) or np.any(abs(np.diff(v[:,1]))>LIMIT_C):
            continue
        if np.any(abs(v[:,1]-v[0,1])>LIMIT_C):
            continue
        if q[1,0]!=ts[k+1] or abs(q[1,1]-q[0,1])<=LIMIT_C:
            continue
        candidates.append(side)
    return Assessment(earlier.status,earlier.varying,candidates[0],int(ts[k]))if len(candidates)==1 else blank


def evaluate():
    with patch.object(evidence,"assess",bridge),patch.object(impact,"assess",bridge):
        full=evidence.evaluate()
        leads=impact.evaluate()
    hashes={**full["source"],**leads["source"]}
    hashes[Path(__file__).name]=evidence.c.sha(Path(__file__))
    return dict(scores=leads["scores"],starts=leads["starts"],timeline=full["scores"],source=hashes)
