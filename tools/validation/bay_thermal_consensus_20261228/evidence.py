"""Replay both sensor orders without carrying any selection into later issues."""
from collections import Counter
from pathlib import Path
import numpy as np
from continuity import HERE,assess,LIMIT_C,HOUR as HOUR
import agreement
from agreement import c


def pair():
    d,y=c.load()
    x=d["FPT"]
    x=x[(x[:,0]>=c.LO)&(x[:,0]<=c.HI)]
    ts,i,j=np.intersect1d(x[:,0],y[:,0],return_indices=True,assume_unique=True)
    records=np.column_stack([ts,x[i,1],y[j,1]])
    support=[HERE/"continuity.py",Path(__file__),c.FILE,c.FILE.with_suffix(".json"),
             c.c.DATA,c.c.REPORT,Path(c.__file__),Path(agreement.__file__),
             Path(agreement.__file__).with_name("paired.py")]
    return x,y,records,{p.name:c.sha(p)for p in support}


def evaluate():
    x,y,p,hashes=pair()
    result=Counter()
    rows=[]
    for stamp,a,b in p:
        t=int(stamp)
        first,second=agreement.context(x,t),agreement.context(y,t)
        z=assess(first,second,t,receipt=False)
        other=assess(second,first,t,receipt=False)
        strict=assess(first,second,t,receipt=True)
        assert z.status==other.status and z.time==other.time
        for k in ("varying","continuous"):
            choice=getattr(z,k)
            assert getattr(other,k)==(None if choice is None else 1-choice)
        result["raw_"+z.status]+=1
        result["received_"+strict.status]+=1
        if abs(a-b)>LIMIT_C:
            def poison(q):
                v=q.copy()
                v[v[:,0]>t,1]=1e6
                return v
            assert z==assess(poison(first),poison(second),t,receipt=False)
            rows.append(dict(t=t,first=float(a),second=float(b),**vars(z)))
        else:
            assert z.continuous is None and z.varying is None
    onset=[]
    bad=np.flatnonzero(abs(p[:,1]-p[:,2])>LIMIT_C)
    for k in bad:
        if k and abs(p[k-1,1]-p[k-1,2])<=LIMIT_C:
            lo,hi=p[k-1,0],p[k,0]
            onset.append(dict(before=int(lo),after=int(hi),gap_minutes=(hi-lo)/60,
                              pairs=p[k-1:k+1].tolist(),
                              intervening=[int(((a[:,0]>lo)&(a[:,0]<hi)).sum())for a in (x,y)]))
    return dict(scores=dict(n=len(p),counts=dict(result),disagreements=rows,onset=onset),source=hashes)
