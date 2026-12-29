"""Conservative assignment of inflow properties within the upper slough."""
from dataclasses import replace
from unittest.mock import patch
import json,sys
import numpy as np

import tp_matched as matched
import tp_resolution as solve
import tp_pair_review as report
from marsh import MC,HERE,sha,save
from gate_audit import series_digest
from node197_geometry import normalize

LABELS=["bc_151"]+["dicu_drain_"+str(j) for j in range(152,161)]
ARMS=("dzshift","dzhead","dzreflect")


def assign(x,q,a):
    assert x.shape==q.shape and x.shape[0]==10 and q.min()>0. and x.min()>=0.
    y=x.copy()
    if a in ("dzshift","dzhead"):
        group=slice(1,3) if a=="dzshift" else slice(0,4)
        y[group]=(x[group]*q[group]).sum(axis=0)/q[group].sum(axis=0)
    else:
        assert a=="dzreflect"
        move=(x[:-1]-x[1:])*np.minimum(q[:-1],q[1:])/3.
        y[:-1]-=move/q[:-1]
        y[1:]+=move/q[1:]
    assert np.isfinite(y).all() and y.min()>=0.
    assert np.all(y>=x.min(axis=0)-1.e-8) and np.all(y<=x.max(axis=0)+1.e-8)
    ratio=abs(((x-y)*q).sum(axis=0))/np.maximum(1.,(x*q).sum(axis=0))
    assert ratio.max()<1.e-12
    return y,ratio.max()


def run(c,a):
    assert a in ARMS
    need,used=[],[]
    obtain=solve.ct.gate_cases.historical
    checks={}
    def change(key):
        st,m=obtain(key)
        w,src,g,i,end,*_=st
        columns=[g.qext_names.index(k) for k in LABELS]
        assert [g.node_ids[g.qext_at[j]] for j in columns]==list(range(151,161))
        q=w.qext[1:end+1,columns].astype(float).T
        x=np.array([src.conc[k][1:end+1] for k in LABELS],float)
        y,err=assign(x,q,a)
        revised={k:np.array(src.conc[k],float) for k in LABELS}
        by_site={}
        for j,k in enumerate(LABELS):
            revised[k][1:end+1]=y[j]
            by_site[k]=dict(raw=series_digest(x[j]),rate=series_digest(q[j]),assigned=series_digest(y[j]),
                            original=x[j,i:].mean(),current=y[j,i:].mean(),low=q[j].min(),high=q[j].max(),
                            changed=np.sum(np.abs(x[j]-y[j])>1.e-8))
        if a=="dzshift":np.testing.assert_array_equal(revised["bc_151"],src.conc["bc_151"])
        checks.update(sources=by_site,error=err,steps=end,peak_assignment=abs(x-y).max())
        fixed=replace(src,conc={**src.conc,**revised})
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
    loc=d["target"]
    change=np.max(abs(test["y"]-ref["y"]),axis=0)
    checks.update(clock=sha(p),unchanged_water=d["history"],previous=key,new=proof,
                  changed=np.flatnonzero(change>1.e-5),peak=change.max(),point=change[loc],
                  other=np.delete(change,loc).max(),west=abs(test["west"]-ref["west"]).max())
    save(c+"-"+a+"-allocation.json",normalize(checks))
    print(c,a,checks["other"],checks["west"],checks["point"],flush=True)


if __name__=="__main__":
    if sys.argv[1]=="score":
        with patch.object(report,"ARMS",ARMS):
            report.main(sys.argv[2],sys.argv[3:])
    else:run(*sys.argv[1:])
