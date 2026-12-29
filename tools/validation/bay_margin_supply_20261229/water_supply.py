"""Discriminate between inherited and arriving salt on the same water histories."""
import json
import sys
import time
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path
import numpy as np

from chemistry import OLD, direct, group, initialize, qd, rt, seasonal, sha, solve
from corridor import transit

HERE=Path.cwd()
SOURCES="control initial supplied unit vernalis drains other".split()
TESTS="interval nearby balanced".split()


def perturb(src,w,g,i,n,clock,a,cost):
    month=datetime.fromtimestamp(int(clock[i]),timezone.utc).month
    candidates,skipped=seasonal(month)
    keys=[]; qs=[]; report={}
    for node,d in candidates.items():
        if cost.get(node,float("inf"))>(25 if a=="nearby" else 120):
            continue
        k="dicu_drain_"+str(node)
        if k not in src.conc or k not in g.qext_names:
            continue
        j=g.qext_names.index(k)
        if g.qext_pool[j] or g.node_ids[g.qext_at[j]]!=node:
            continue
        keys.append(k)
        report[k]=dict(d,hours=cost[node])
        qs.append(j)
    if not keys:
        return src,dict(inputs={},month=month)
    span=slice(i+1,n+1)
    flow=np.maximum(w.qext[span][:,qs].astype(float),0.)
    orig=np.stack([src.conc[k][span] for k in keys],axis=1).astype(float)
    low,mid,high=np.array([report[k]["q"] for k in keys]).T
    if a=="interval":candidate=np.clip(orig,low,high)
    else:candidate=np.broadcast_to(mid,orig.shape).copy()
    load=(orig*flow).sum(1)
    if a=="balanced":
        new=(candidate*flow).sum(1)
        ok=(new>0)&(load>0)
        candidate[ok]*=(load[ok]/new[ok])[:,None]
        candidate[~ok]=orig[~ok]
    candidate[flow==0]=orig[flow==0]
    delta=(candidate*flow).sum(1)-load
    discrepancy=np.max(np.abs(delta)/np.maximum(1,load))
    if a=="balanced":assert discrepancy<1e-12
    conc=src.conc.copy()
    for ix,k in enumerate(keys):
        v=src.conc[k].astype(float,copy=True)
        v[span]=candidate[:,ix]
        conc[k]=v
        f=flow[:,ix]
        r=report[k]
        r.update(volume=f.sum()*g.dt)
        if f.sum()>0:
            r.update(original=np.average(orig[:,ix],weights=f),
                     altered=np.average(candidate[:,ix],weights=f))
    return replace(src,conc=conc),dict(inputs=report,
        max_step_fraction=discrepancy,change_fraction=delta.sum()/load.sum() if load.sum()>0 else None,
        month=month,selected_volume=flow.sum()*g.dt,
        all_drains_volume=np.maximum(w.qext[span][:,[j for j,k in enumerate(g.qext_names)
                                     if group(k)=="drains"]].astype(float),0.).sum()*g.dt)


def salt_source(src,g,last,a):
    if a=="unit":
        one=np.ones(last+1)
        return replace(src,conc={k:one for k in g.qext_names},boundary={k:one for k in src.boundary})
    if a in ("supplied","control"):
        return src
    def keep(key):
        return ("other" if group(key) in ("sac","remainder") else group(key))==a
    # The water itself is unchanged even where we remove its conductivity.
    return replace(src,conc={k:v if keep(k) else np.zeros_like(v) for k,v in src.conc.items()},
                   boundary={k:v if a=="other" else np.zeros_like(v) for k,v in src.boundary.items()})


def blocks(actual,y,codes):
    data={}
    for k in ("DGL_GLE","ORX_DGL","GLE_GLC"):
        idx=[codes.index(s) for s in k.split("_")]
        out=data[k]=[]
        for j in range(0,len(y)-99,100):
            obs=actual[j:j+100,idx].astype(float)
            joint=np.isfinite(obs).all(axis=1)
            if joint.sum()<80:
                continue
            estimate=y[j:j+100,idx].astype(float)
            out.append(dict(block=j//100,n=int(joint.sum()),observed=obs[joint].mean(),
                            mean=estimate[joint].mean()))
    return data


def run(c,mode):
    st,obs,codes=direct(c)
    w,src,g,i,last,tr,clock,given,held,hist,values=st
    initialize(rt.western.CFG,g,w,tr,i,clock[i-300:i+1],hist,given,values)
    with np.load(rt.HERE/(c+"-margin.npz")) as p:
        base,t=p["y"],p["t"]
    with np.load(rt.PRIOR/(c+"-observed.npz")) as p:
        actual,hold=p["actual"],p["hold"]
        np.testing.assert_array_equal(p["t"],t)
    assert len(codes)==43 and len(obs)==43
    assert g.dt==300 and (np.diff(t)==900).all() and t[0]==clock[i]+900
    cost,paths=transit(g.node_ids,g.net,w,i)
    print(c,"connected",sum(t<=120 for t in cost.values()),flush=True)
    assert mode in ("all","memory","corridor")
    arms=(SOURCES if mode!="corridor" else ["control"])+(TESTS if mode!="memory" else [])
    for a in arms:
        before_run=time.monotonic()
        if a in TESTS:
            source,notes=perturb(src,w,g,i,last,clock,a,cost)
            for k,item in notes["inputs"].items():
                item["links"]=paths[int(k.split("_")[-1])]
        else:
            source=salt_source(src,g,last,a)
            notes={}
        initial=solve.snapshot(tr) if a in ["control","initial"]+TESTS else None
        rr,y,_,b=qd.run(w,source,g,i,last,obs,every=3,start=initial)
        np.testing.assert_array_equal(t,clock[rr])
        residual=abs(b["unaccounted"])/max(1.,b["mass_start"],b["in"])
        assert initial is not None or b["mass_start"]==0.
        assert a!="initial" or b["in"]==0.
        assert residual<1.e-6 and np.isfinite(y).all() and y.min()>=0
        if a=="control":
            print(c,"max control discrepancy",abs(base-y).max(),flush=True)
            np.testing.assert_array_equal(base,y)
        else:
            assert (HERE/(c+"-load-control.json")).exists()
        meta=dict(case=c,arm=a,budget=b,minimum=y.min(),residual=residual,
                  water=sha(w.flow.tobytes()),base=sha(base.tobytes()),run=sha(y.tobytes()),
                  observed=sha(actual.tobytes()),times=sha(t.tobytes()),bands={})
        meta["chemistry"]=notes
        before=json.loads((OLD/"loading-records.json").read_bytes())[c]["control"]
        assert all(before[k]==meta[k] for k in ("times","base","observed","water"))
        meta.update(maximum=y.max(),issue=clock[i],end=clock[last],blocks=blocks(actual,y,codes))
        if a=="control" or a in TESTS:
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
        print(c,a,round(time.monotonic()-before_run,2),residual,len(notes.get("inputs",{})),flush=True)


if __name__=="__main__":
    for c in sys.argv[2:]:
        run(c,sys.argv[1])
