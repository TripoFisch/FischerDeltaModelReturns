"""Matched concentration knockout, on the original water and guarded restart."""
import sys
from pathlib import Path
import json
from dataclasses import replace
import numpy as np
from source_tag import HERE, rt, direct, group, sha, qd
from warm import solve
from research_start import initialize


def run(c,arms):
    st,obs,codes=direct(c)
    w,src,g,i,last,tr,clock,given,held,hist,values=st
    initialize(rt.western.CFG,g,w,tr,i,clock[i-300:i+1],hist,given,values)
    with np.load(rt.HERE/(c+"-margin.npz")) as p:
        base,t=p["y"],p["t"]
    with np.load(rt.PRIOR/(c+"-observed.npz")) as p:
        actual,hold=p["actual"],p["hold"]
        np.testing.assert_array_equal(p["t"],t)
    assert len(codes)==43 and len(obs)==43
    for a in arms:
        assert a in ("control","sac","vernalis","drains")
        conc={k:np.zeros_like(v) if group(k)==a else v for k,v in src.conc.items()}
        source=replace(src,conc=conc)
        rr,y,_,b=qd.run(w,source,g,i,last,obs,every=3,start=solve.snapshot(tr))
        np.testing.assert_array_equal(t,clock[rr])
        residual=abs(b["unaccounted"])/b["mass_start"]
        assert residual<1.e-6 and np.isfinite(y).all() and y.min()>=0
        if a=="control":
            print(c,"max control discrepancy",abs(base-y).max(),flush=True)
            np.testing.assert_array_equal(base,y)
        else:
            assert (HERE/(c+"-load-control.json")).exists()
        meta=dict(case=c,arm=a,budget=b,minimum=y.min(),residual=residual,
                  water=sha(w.flow.tobytes()),base=sha(base.tobytes()),run=sha(y.tobytes()),
                  observed=sha(actual.tobytes()),times=sha(t.tobytes()),bands={})
        h=(t-clock[i])/3600
        for band,l,u in [("whole",0,336),("d1-2",0,48),("d3-5",48,120),
                             ("d6-10",120,240),("d11-14",240,336),("week2",168,336),("d14",312,336)]:
            out=meta["bands"][band]={}
            for j,s in enumerate(codes):
                ok=(h>l)&(h<=u)&np.isfinite(actual[:,j])
                n=int(ok.sum())
                record=out[s]=dict(n=n)
                if n<24:continue
                m=actual[ok,j]
                p=base[ok,j]
                z=y[ok,j]
                def rms(v):return np.sqrt(np.mean((v-m)**2))
                record.update(bias=(p-m).mean(),shift=(z-p).mean(),prior=rms(p),after=rms(z),
                              hold=rms(hold[j]) if np.isfinite(hold[j]) else None)
        (HERE/(c+"-load-"+a+".json")).write_text(json.dumps(meta,
                    default=lambda x:x.item(),allow_nan=False,separators=(",",":"))+"\n")
        print(c,a,residual,flush=True)


if __name__=="__main__":
    run(sys.argv[1],sys.argv[2:])
