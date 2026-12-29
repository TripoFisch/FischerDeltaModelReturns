"""Trace the four Tom Paine withdrawals independently of the separate gate."""
from contextlib import ExitStack
from dataclasses import asdict
import inspect
import json
import sys
from unittest.mock import patch

import numpy as np
from fdmr_plugins.dsm2 import operate

import chadbourne_identify as ci
from marsh import HERE,MC,package,save,clock,sha,CASES

NAMES=("dicu_div_151","dicu_div_152","dicu_seep_151","dicu_seep_152")
POLICY={"pbase":(False,None),"pbranch":(True,None),
        "pfixed":(True,"pbase"),"preverse":(False,"pbranch"),"pfirst":(True,"pbase")}


def inputs():
    results={}
    for c in ("aug19","nov19"):
        path=package(c)/("run" if c=="aug19" else "20261119T1200Z-asof")/"output/hist_fc_mss.h5"
        t=operate.tables(path)
        rules=[r for r in t.rules if any(v in str(r).lower() for v in (*NAMES,"tom_paine","channel=185"))]
        specs=[asdict(g) for g in t.gates if "paine" in g.name.lower() or g.node in (151,152)]
        values=[r[:2] for r in t.series if any(v in str(r).lower() for v in (*NAMES,"tom_paine"))]
        for s in NAMES:
            down,up=[r for r in rules if r[0] in (s+"_off",s+"_on")]
            assert down[2]=="chan_stage(channel=185, dist=0) <= 2.0"
            assert up[2]=="chan_stage(channel=185, dist=0) >2.2"
        results[c]=dict(rules=rules,gates=specs,forcing=values,source=sha(path))
    save("tp-switch-inputs.json",results)


def path(c,name):
    return MC/(c+"-"+name+"-operations.npz")


def trace(c,name):
    return json.loads((HERE/(c+"-"+name+"-trace.json")).read_bytes())


def repeat(c,name):
    proof=trace(c,name)
    assert proof["operations"]==sha(path(c,name))
    return np.load(path(c,name))


def changed(a,b,eps=0.):
    return np.flatnonzero(np.max(np.abs(a-b),axis=1)>eps)


def run(c,arm):
    assert c in CASES and arm in POLICY
    split,source=POLICY[arm]
    started,final=clock(c)
    k=c+"-"+arm
    stamp={}
    filed={}
    ref=None
    if source is not None:
        with repeat(c,"pbase") as base,repeat(c,"pbranch") as other:
            diff=changed(base["applied"],other["applied"])
            assert len(diff)
            ref=(base if source=="pbase" else other)["applied"].copy()
            if arm=="pfirst":stamp.update(first=int(diff[0]))
        stamp.update(source=source,source_sha=sha(path(c,source)))
    origin=operate.simulate
    apply='            given = op.variables[("ext_flow", name)].value * CFS'
    edits=inspect.getsource(origin)
    assert edits.count(apply)==1
    replacement=apply+"\n            given = _apply(i,name,given)"
    raw=[]
    def assign(i,name,given):
        if name not in NAMES:return given
        idx=NAMES.index(name)
        raw[i,idx]=given
        if ref is None or (arm=="pfirst" and i!=stamp["first"]):return given
        return float(ref[i,idx])
    attrs={}
    scope={**vars(operate),"_apply":assign}
    exec(compile(edits.replace(apply,replacement),"<tom-paine-operation>", "exec"),scope,attrs)
    simulated=attrs["simulate"]

    def logged(op,h,specs,first,watch=None,points=False):
        nonlocal raw
        assert points and h.dt==300 and watch is not None
        raw=np.full((h.steps,len(NAMES)),np.nan)
        assert set(NAMES).issubset(op.controlled)
        columns=[op.qext_columns[key] for key in NAMES]
        levels=np.empty((h.steps,3))
        def mon(j,w):
            levels[j]=w.at(185,0.)[0],w.at(185,w.length(185))[0],w.at(194,0.)[0]
            watch(j,w)
        z,q,e,pts=simulated(op,h,specs,first,watch=mon,points=True)
        times=h.t0+300*np.arange(1,h.steps+1)
        assert times[-1]==final and np.isfinite(raw).all() and np.isfinite(levels).all()
        applied=h.qext[1:,columns].copy()
        np.testing.assert_array_equal(applied,ref if ref is not None and arm!="pfirst" else raw
                                      if arm!="pfirst" else np.where((np.arange(len(raw))==stamp["first"])[:,None],ref,raw))
        keys=list(op.controlled)
        configured=h.qext[1:,[op.qext_columns[v] for v in keys]]
        stamp.update(names=NAMES,all_controls=keys,theta=h.theta,channels=[185,194],
             start=int(times[0]),issue=started,final=final,changed=len(changed(raw,applied)))
        filed.update(times=times,levels=levels,raw=raw,applied=applied,configured=configured)
        return z,q,e,pts

    transport=ci.breach.qd.run
    def sampled(*args,**kw):
        if len(args)<6 or not args[5] or not hasattr(args[0],"flow"):
            return transport(*args,**kw)
        w,src,g,a,b,obs=args[:6]
        ix=next(i for i,r in enumerate(obs) if r[0]==ci.TP)
        name,j,x=obs[ix][:3]
        u=g.net.up[j]
        assert g.node_ids[u]==151 and g.channel_ids[j]==185
        extra=[("185 head",j,0.,"junction"),("185 cell",j,x,"channel_cell")]
        rr,y,q,receipt=transport(*args[:5],[*obs,*extra],*args[6:],**kw)
        weight=1.-x/(g.net.length[j]*.5/g.net.n[j])
        np.testing.assert_allclose(y[:,ix],weight*y[:,-2]+(1.-weight)*y[:,-1],rtol=1.e-10)
        stamp["node_weight"]=weight
        filed.update(ec=y[:,[ix,-2,-1]],effective=w.qext[1:,[g.qext_names.index(n) for n in NAMES]])
        return rr,y[:,:-2],q,receipt

    with (patch.dict(ci.ARMS,{arm:(ci.F if split else None,1.e-4)}),
          patch.object(operate,"simulate",logged),patch.object(ci.breach.qd,"run",sampled)):
        ci.full(c,arm)
    assert "ec" in filed and "applied" in filed
    np.savez_compressed(path(c,arm),**filed)
    proof=trace(c,arm)
    proof.update(parameters=stamp,operations=sha(path(c,arm)))
    save(k+"-trace.json",proof)
    print(k,"changed",stamp["changed"],stamp["node_weight"])


if __name__=="__main__":
    if sys.argv[1]=="inputs":inputs()
    else:run(*sys.argv[1:])
