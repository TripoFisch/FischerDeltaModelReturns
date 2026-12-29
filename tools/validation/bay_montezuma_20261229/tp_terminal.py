"""Frozen junction-151 arrival envelope, then equal-volume sampling without changing the solver."""
import json
from pathlib import Path
import sys
import numpy as np

import gate_cases
import november_check
import tp_operator as op
import tp_switch as ts
from marsh import MC,HERE,CASES,save,clock,sha
from node197_geometry import normalize


def observations(c):
    f=op.PRIOR/(c+"-observed.npz")
    with np.load(f) as u:
        j=list(u["names"]).index(ts.ci.TP)
        t=u["t"]
        y=u["actual"][:,j]
        hold=float(u["hold"][j])
    if c=="nov19":
        q,sites,old,recovered=november_check.evidence()
        assert sites[j]=="TPP" and not np.isfinite(y).any()
        np.testing.assert_array_equal(q,t)
        np.testing.assert_array_equal(old[:,j],y)
        y=recovered[:,j]
        return t,y,None,dict(source=sha(f),supplemental=sha(november_check.ARCHIVE))
    return t,y,hold if np.isfinite(hold) else None,dict(source=sha(f))


def water(c):
    # Reuse only the external BC series. Interior flows and withdrawals must
    # come from the run actually tested, not the prior cached water.
    st,_=gate_cases.historical(c)
    w,src,g,i,end,stamp,times,*_=st
    j=g.channel_ids.index(185)
    n=g.net.up[j]
    at151=[h for k,h in enumerate(g.qext_names) if not g.qext_pool[k] and g.qext_at[k]==n]
    edges=[v for k,v in enumerate(g.channel_ids) if n in (g.net.up[k],g.net.down[k])]
    print(c,at151,edges,g.node_ids[n],i,end,g.net.n[j],flush=True)
    assert edges==[185] and set(at151)=={"dicu_div_151","dicu_seep_151","bc_151"}
    assert g.node_ids[n]==151 and n not in g.net.boundary_nodes
    q=w.qext[1:end+1,g.qext_names.index("bc_151")].astype(float)
    # The original QUAL driver initializes missing concentration columns to zero.
    has="bc_151" in src.conc
    b=np.asarray(src.conc["bc_151"][1:end+1],float) if has else np.zeros(end)
    assert np.isfinite(q).all() and np.isfinite(b).all()
    return i,end,times[1:end+1],q,b,has


def alias(c,a):
    if c in ("oct18","nov02") and a!="nbase":
        filename="tp-motion-fixed.json" if a=="drelay" else "tp-demand-fixed.json"
        data=json.loads((HERE/filename).read_bytes())
        proof=data.get("cases",data)[c]
        assert proof["trials"][a]["exact"] and proof["reference"]==sha(ts.path(c,"nbase"))
        return "nbase"
    return a


def interval(x):
    return x.reshape(-1,3).sum(axis=1)*300.


def prepare(c,a,t,source):
    name=alias(c,a)
    p=ts.trace(c,name)
    i,last,times,bc,b,has=source
    assert p["issue"]==i and p["last"]==last and p["valid"]
    history=MC/(c+"-"+name+"-history.npz")
    assert sha(history)==p["history"]
    with ts.repeat(c,name) as h,np.load(history) as m:
        np.testing.assert_array_equal(times,h["times"])
        np.testing.assert_array_equal(t,times[i+2::3])
        q=m["tp_flow"][1:,0].astype(float)
        v=m["tp_volume"].astype(float)/p["tom"]["cells"]
        ex=h["effective"][:,[0,2]].astype(float)
        ec,node,cell=h["ec"].T
    dx,x=op.projections()
    np.testing.assert_allclose(dx,p["tom"]["length_m"]/p["tom"]["cells"])
    np.testing.assert_allclose(ec,node+2*x["legacy"]/dx*(cell-node),atol=1.e-8)
    assert min(v)>0. and min(node)>=0. and min(cell)>=0.
    diff=q-ex.sum(axis=1)-bc
    audit={"q_max":max(abs(q)),"bc":[min(bc),max(bc)],"bc_has_ec":has,
           "bc_ec":[min(b),max(b)],"ex_max":ex.max(),"signed_m3":300*diff.sum(),
           "peak_m3s":max(abs(diff)),"fraction":np.sum(abs(diff))/np.sum(abs(q)+abs(bc)+np.sum(abs(ex),axis=1)),
           "issue_cell_volume":v[i],"minimum_cell_volume":v[i:].min(),
           "maximum_cell_volume":v[i:].max(),"operations":p["operations"],
           "history":p["history"],"source":sha(HERE/(c+"-"+name+"-trace.json"))}
    print(c,a,"node check",has,audit["bc"],audit["bc_ec"],audit["ex_max"],audit["peak_m3s"],audit["fraction"],flush=True)
    assert ex.max()<=1.e-9 and audit["fraction"]<=1.e-6
    # The original 15-minute output samples the final 300 s record.
    f=np.maximum(-q[i:],0.)
    z=np.maximum(bc[i:],0.)
    boundary=b[i:]
    external=interval(z)
    channel=interval(f)
    sweep=interval(abs(q[i:]))
    incoming=external+channel
    mixed=np.divide(interval(z*boundary)+cell*channel,incoming,
                    out=node.copy(),where=incoming>0.)
    return dict(audit=audit,baseline=ec,node=node,cell=cell,at_issue=p["initial_tp"]["updated"][0],
                original=v[i],volumes=v[i:],signed=(f[2::3],z[2::3],boundary[2::3]),
                arrivals=incoming,sweep=sweep,mixture=mixed)


def envelope(y,mask,lo,hi):
    a=mask&np.isfinite(y)
    data={"n":a.sum()}
    if a.any():
        u,v,w=y[a],lo[a],hi[a]
        data.update(mean_lower=v.mean(),mean_upper=w.mean(),observed=u.mean(),
                    below=(u<v).sum(),above=(u>w).sum(),
                    distance=np.maximum(0.,np.maximum(v-u,u-w)).mean(),
                    enclosed={str(r):((u*(1+r)>=v)&(u*(1-r)<=w)).sum() for r in (0.,.005,.03)})
    return data


def audit(raw,y,mask):
    f,z,b=raw["signed"]
    n=raw["node"]
    ec=raw["cell"]
    a=f>0.
    d=z>0.
    mn=np.minimum(b,ec)
    mx=np.maximum(b,ec)
    lo=np.where(a,np.where(d,mn,ec),b)
    hi=np.where(a,np.where(d,mx,ec),b)
    out={"empty":np.sum(mask&(~a)&(~d)&np.isfinite(y))}
    for label,m in (("single",a^d),("external",d&~a),("channel",a&~d),("both",a&d),("any",a|d)):
        out[label]=envelope(y,m&mask,lo,hi)
    out["endpoint"]=envelope(y,mask,np.minimum(n,ec),np.maximum(n,ec))
    return out


def exchange(start,v,cin,turn):
    """Exact mixed reservoir over a sequence of constant entering concentrations."""
    assert np.isfinite(cin).all() and np.isfinite(turn).all()
    assert min(turn)>=0. and min(cin)>=0. and start>=0. and v>=0.
    if v==0.:
        return cin.copy(),cin.copy(),dict(closure=0.,peak=0.)
    ratio=turn/v
    transfer=-np.expm1(-ratio)
    gain=np.divide(transfer,ratio,out=np.ones_like(ratio),where=ratio>0.)
    state=np.empty(len(cin)+1)
    state[0]=start
    for j in range(len(cin)):
        state[j+1]=state[j]+(cin[j]-state[j])*transfer[j]
    # Stable form of cout = cin - (state_{j+1}-state_j)*v / F
    returning=cin+(state[:-1]-cin)*gain
    returning[turn==0.]=cin[turn==0.]
    low=np.minimum(state[:-1],cin)
    high=np.maximum(state[:-1],cin)
    assert min(np.minimum(state[1:],returning)-low)>=-1.e-8
    assert max(np.maximum(state[1:],returning)-high)<=1.e-8
    absolute=abs((cin-returning)*turn-np.diff(state)*v)
    scale=max(1.,v*start+np.sum(turn*cin))
    assert absolute.sum()/scale<1.e-6
    return state[1:],returning,dict(closure=absolute.sum()/scale,peak=absolute.max())


def analytic():
    f=np.array([0.,1.,1.e-8,5.,100.])
    constant=np.full(5,12.)
    report={}
    for name,v,c in (("zero",0.,12.),("steady",3.,12.),("pulse",3.,1.)):
        p,r,test=exchange(c,v,constant,f)
        expected=constant if v==0. else constant+(c-constant)*np.exp(-np.cumsum(f)/v)
        np.testing.assert_allclose(p,expected,rtol=1.e-12)
        report[name]=dict(values=p,expected=expected,returned=r,**test)
    p,r,test=exchange(1.,3.,np.array([4.,8.,5.,9.,4.]),f)
    report["repeated"]=dict(values=p,returned=r,**test)
    return report


def methods(raw):
    dx,x=op.projections()
    lengths={"short":x["platform"],"mapped":x["platform"]+39.,"half":dx*.5}
    start=raw["at_issue"]
    z=raw["node"]
    water=raw["volumes"]
    out={"frozen":np.full_like(z,start)}
    checks={}
    out["zero"],_,checks["zero"]=exchange(start,0.,z,raw["arrivals"])
    np.testing.assert_array_equal(out["zero"],z)
    for tag,n in lengths.items():
        v=raw["original"]*n/dx
        for label,c,q in (("incoming",z,raw["arrivals"]),("sweep",z,raw["sweep"]),
                          ("directional",raw["mixture"],raw["arrivals"])):
            key=label+"_"+tag
            out[key],ret,proof=exchange(start,v,c,q)
            checks[key]=dict(**proof,extent=n,volume=v,exceeds_cell=(v>water).sum(),
                     turns=q.sum()/v,zero_volume=(q==0.).sum(),peak_turn=q.max()/v,
                     returned_min=ret.min(),returned_max=ret.max(),initial=start)
    return out,checks


def paired(t,observed,reference,x,hold):
    r={}
    for label,(lo,hi) in op.WINDOWS.items():
        h=(t-t[0]+900)/3600.
        mask=(h>lo)&(h<=hi)&np.isfinite(observed)
        if mask.sum()<24:continue
        y=observed[mask]
        p=reference[mask]
        u=x[mask]
        tm=t[mask]
        row=r[label]=dict(n=mask.sum(),**op.error(u,y),original=op.rmse(p-y),
                   hold=None if hold is None else op.rmse(hold-y))
        if label in ("whole","d14"):
            wh=tm%3600==0
            row.update(single=op.influential(u,p,y,tm),scales=op.perturb(u,p,y))
            if wh.sum()>=12:
                row.update(hours=dict(n=wh.sum(),trial=op.rmse((u-y)[wh]),original=op.rmse((p-y)[wh])))
    assert "whole" in r
    return r


def issue(c):
    t,y,hold,provenance=observations(c)
    launch,end=clock(c)
    assert (t[0],t[-1])==(launch+900,end)
    source=water(c)
    result=dict(observations=provenance,clock=[launch,end],arms={})
    # Report all physical arrival envelopes before testing any pocket.
    cache={}
    for a in ("nbase","dcommon","drelay"):
        x=cache[a]=prepare(c,a,t,source)
        r=result["arms"][a]=dict(hydraulic=x["audit"],identity=alias(c,a))
        r["whole"]=audit(x,y,t>launch)
        r["last_day"]=audit(x,y,t>launch+13*86400)
        print(c,a,r["whole"]["any"],flush=True)
    save(c+"-arrival.json",normalize(result))
    dx,stations=op.projections()
    full={}
    for a,raw in cache.items():
        state,proof=methods(raw)
        record=full[a]=dict(tests=proof,results={})
        for pos in ("legacy","platform","resident"):
            w=1. if pos=="resident" else 1.-2.*stations[pos]/dx
            prior=w*raw["node"]+(1.-w)*raw["cell"]
            if pos=="legacy":np.testing.assert_allclose(prior,raw["baseline"],rtol=1.e-10)
            scores=record["results"][pos]={}
            for k,p in state.items():
                x=w*p+(1.-w)*raw["cell"]
                if k=="zero":np.testing.assert_array_equal(x,prior)
                scores[k]=paired(t,y,prior,x,hold)
    save(c+"-terminal.json",normalize(full))


def summary():
    keys=(*CASES,)
    cases={c:json.loads((HERE/(c+"-terminal.json")).read_bytes()) for c in keys}
    primary=[c for c in keys if c!="nov19"]
    output=dict(solver=sha(Path(__file__)),solution_tests=analytic(),
            records={c:[sha(HERE/(c+"-"+label+".json")) for label in ("arrival","terminal")] for c in keys},
            by_arm={})
    for a in cases[primary[0]]:
        summary=output["by_arm"][a]=dict()
        for pos,choices in cases[primary[0]][a]["results"].items():
            for k in choices:
                item=summary.setdefault(pos,{})
                trials={c:cases[c][a]["results"][pos][k] for c in keys}
                base=[trials[c]["whole"]["original"] for c in primary]
                trial=[trials[c]["whole"]["rmse"] for c in primary]
                losses={}
                hold=[]
                for c,r in trials.items():
                    for p,v in r.items():
                        if v["rmse"]>1.05*v["original"]:losses[c+"-"+p]=v["rmse"]/v["original"]-1.
                    b=r["whole"]
                    if b["hold"] is not None and b["original"]<b["hold"]<=b["rmse"]:hold.append(c)
                item[k]=dict(before=np.mean(base),after=np.mean(trial),vetoes=losses,
                           worsens_hold=hold,change_by_issue={c:trials[c]["whole"]["rmse"]-
                           trials[c]["whole"]["original"] for c in keys},
                           exceeded={c:cases[c][a]["tests"].get(k,{}).get("exceeds_cell") for c in keys})
    save("terminal-review.json",normalize(output))


if __name__=="__main__":
    analytic()
    for c in sys.argv[1:]:
        if c=="review":summary()
        else:issue(c)
