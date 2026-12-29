"""Three earlier labels, no later source terms. Do not add these to the guarded restart."""
from source_tag import direct, qd, BANDS, sha
from variants import build, available
from dataclasses import replace
from pathlib import Path
import numpy as np
import json
import sys


def run(c):
    st,obs,codes=direct(c)
    w,src,g,i,n,_,clock=st[:7]
    p=g.pool_names.index("discovery_bay")
    obs=obs+[("Discovery Bay model","pool",p,"pool_mean")]
    labels=codes+["pool"]
    # November 19 has four extra hours of history before the seven-day pulse.
    first=i-604800//g.dt
    first=int(first)
    assert first>=0 and clock[i]-clock[first]==604800
    keep=build()["supported"]
    for a in ("water","ec","excess"):
        zero=np.zeros(n+1)
        dye={k:zero for k in g.qext_names}
        active=[]
        for node in ("115","121"):
            j=available(g,src,node)
            assert j is not None
            k=g.qext_names[j]
            v=zero.copy()
            if a=="water":v[first+1:i+1]=1.
            elif a=="ec":v[first+1:i+1]=src.conc[k][first+1:i+1]
            elif node in keep:
                v[first+1:i+1]=np.maximum(0.,src.conc[k][first+1:i+1].astype(float)-keep[node]["maximum"])
            dye[k]=v
            if v.max()>0:active.append(node)
        source=replace(src,conc=dye,boundary={k:zero for k in src.boundary})
        rr,y,_,b=qd.run(w,source,g,first,n,obs,every=3)
        h=(clock[rr]-clock[i])/3600
        assert np.isfinite(y).all()
        rel=abs(b["unaccounted"])/max(1.,b["in"])
        audit=dict(case=c,arm=a,ports=active,issue=clock[i],start=clock[first],end=clock[n],budget=b,
                digest=sha(y.tobytes()),times=sha(clock[rr[h>0]].tobytes()),water=sha(w.flow.tobytes()),
                columns=labels,minimum=y.min(),maximum=y.max(),residual=rel,
                accepted=bool(y.min()>=0 and rel<1.e-6),stats={})
        for label,(u,z) in BANDS.items():
            mask=(h>u)&(h<=z)
            audit["stats"][label]=dict(n=int(mask.sum()),values=y[mask].mean(0).tolist())
        Path(c+"-pulse-"+a+".json").write_text(json.dumps(audit,allow_nan=False,
                       default=lambda x:x.item(),separators=(",",":"))+"\n")
        print(c,a,rel,audit["minimum"],flush=True)


if __name__=="__main__":run(sys.argv[1])
