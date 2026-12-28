"""Causal continuity check at a pair of co-located water thermometers."""
from pathlib import Path
from dataclasses import dataclass
import sys
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"bay_temperature_pair_20261227"))
from paired import HOUR,LIMIT_C,available,check


@dataclass(frozen=True)
class Assessment:
    status: str
    varying: int | None = None
    continuous: int | None = None
    time: int | None = None


def assess(a,b,t,*,receipt):
    previous=check(a,b,t,receipt=receipt)
    if previous.status!="sustained":
        return Assessment(previous.status)
    older={(True,False):1,(False,True):0}.get(previous.constant)
    unresolved=Assessment("sustained",older)
    x=available(a,t,receipt=receipt)
    y=available(b,t,receipt=receipt)
    ts,i,j=np.intersect1d(x[:,0],y[:,0],return_indices=True,assume_unique=True)
    readings=np.column_stack((x[i,1],y[j,1]))
    delta=readings[:,0]-readings[:,1]
    ok=np.flatnonzero(abs(delta)<=LIMIT_C)
    if not len(ok):
        return unresolved
    k=ok[-1]
    if t-ts[k]>24*HOUR or np.diff(ts[k:]).max()>HOUR:
        return unresolved
    if np.any(delta[k+1:]*np.sign(delta[-1])<=LIMIT_C):
        return unresolved
    candidates=[]
    for p,q in ((0,1),(1,0)):
        a0=readings[k:,p]
        # Include unpaired observations when testing continuity.
        rec=(x,y)[p]
        z=rec[rec[:,0]>=ts[k],1]
        if (np.max(abs(z-a0[0]))<=LIMIT_C and np.max(abs(np.diff(z)))<=LIMIT_C
                and abs(readings[k+1,q]-readings[k,q])>LIMIT_C):
            candidates.append(p)
    return (Assessment("sustained",older,candidates[0],int(ts[k]))
            if len(candidates)==1 else unresolved)
