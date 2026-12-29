"""Controlled paired terminal loading with exact preservation of the combined flux."""
from dataclasses import replace
from unittest.mock import patch
import json,sys
import numpy as np

import tp_matched as matched
import tp_resolution as solve
from marsh import MC,HERE,clock,sha,save
from gate_audit import series_digest
from node197_geometry import normalize

INLET=("bc_151","dicu_drain_152")
ARMS=("dcmean","dcswap","dclag")


def alter(x,y,a):
    assert x.shape==y.shape and min(x.min(),y.min())>=0.
    if a=="dcmean":return .5*(x+y),.5*(x+y),0
    if a=="dcswap":return y.copy(),x.copy(),0
    assert a=="dclag"
    total=x+y
    contrast=x-y
    h=contrast[0]
    delta=1.-np.exp(-300./86400.)
    values=np.empty_like(contrast)
    count=0
    for r,(v,b) in enumerate(zip(contrast,total,strict=True)):
        z=h+delta*(v-h)
        h=max(-b,min(b,z))
        count+=int(z!=h)
        values[r]=h
    return .5*(total+values),.5*(total-values),count


def run(c,a):
    assert a in ARMS
    need,used=[],[]
    obtain=solve.ct.gate_cases.historical
    checks={}
    def change(key):
        st,m=obtain(key)
        w,src,g,i,end,*_=st
        columns=[g.qext_names.index(k) for k in INLET]
        assert [g.node_ids[g.qext_at[j]] for j in columns]==[151,152]
        q,z=w.qext[1:end+1,columns].astype(float).T
        assert min(q)>0 and np.min(q)==np.max(q)
        np.testing.assert_array_equal(q,z)
        x,y=[np.asarray(src.conc[k],float) for k in INLET]
        u,v,clips=alter(x,y,a)
        assert np.isfinite(u).all() and np.isfinite(v).all() and min(u.min(),v.min())>=0.
        err=abs(x+y-u-v)/np.maximum(x+y,1.)
        assert err.max()<1.e-12
        fixed=replace(src,conc={**src.conc,"bc_151":u,"dicu_drain_152":v})
        both=slice(i+1,end+1)
        part=lambda a:dict(sha=series_digest(a),before=a[:i+1].mean(),after=a[both].mean(),
                           low=a.min(),high=a.max())
        checks.update(flow=q[0],left=part(x),right=part(y),first=part(u),second=part(v),clips=clips,
                      error=err.max(),distinct=np.sum(u!=x),volume=np.sum(q[i:])*300.,
                      memory_seconds=86400 if a=="dclag" else None)
        return (w,fixed,*st[2:]),m
    with (patch.object(solve.ct.gate_cases,"historical",change),patch.dict(solve.RATIO,{a:1}),
          matched.matching(need,used,None) as driver):
        driver(c,a)
    p=MC/(c+"-kmatch-steps.npz")
    tag=json.loads((HERE/(c+"-kmatch-steps.json")).read_bytes())
    assert sha(p)==tag["file"]
    with np.load(p) as f:np.testing.assert_array_equal(used,f["need"])
    ref,orig,key=matched.record(c,"tjbase")
    test,d,proof=matched.record(c,a)
    assert d["history"]==orig["history"]
    np.testing.assert_array_equal(ref["t"],test["t"])
    location=d["target"]
    change=np.max(abs(test["y"]-ref["y"]),axis=0)
    checks.update(clock=sha(p),unchanged_water=d["history"],steps=len(need),previous=key,new=proof,
                  changed=np.flatnonzero(change>1.e-5),peak=change.max(),point=change[location],
                  other=np.delete(change,location).max(),west=abs(test["west"]-ref["west"]).max())
    assert checks["distinct"]>0 and checks["point"]>1.e-5
    save(c+"-"+a+"-allocation.json",normalize(checks))
    print(c,a,checks["other"],checks["west"],checks["point"],flush=True)


if __name__=="__main__":run(*sys.argv[1:])
