"""Separate flow-conditioned head turnover from ordinary time smoothing."""
from pathlib import Path
from unittest.mock import patch
import json,math,sys

import numpy as np

import tp_operator as op
import tp_resolution as solve
import tp_switch as ts
import tp_terminal as trial
from marsh import MC,HERE,clock,save,sha,CASES
from node197_geometry import normalize

ARM="tcstep"


def record(c):
    previous=solve.ct.breach.qd.run
    rows=[]
    def tap(w,src,g,i,end,stations,*args,**kwargs):
        if not stations:return previous(w,src,g,i,end,stations,*args,**kwargs)
        tally=kwargs["tally"]
        j=g.channel_ids.index(185)
        n=g.net.up[j]
        b=g.qext_names.index("bc_151")
        assert g.node_ids[n]==151
        def see(k,tr,flow,ext):
            tally(k,tr,flow,ext)
            v=g.net.first[j]
            rows.append((k,tr.c[v],tr.cn[n],tr.node_concentration_time[n]/300.,
                      flow[j,0],ext[b],src.conc["bc_151"][k],tr.v[v]))
        kwargs["tally"]=see
        return previous(w,src,g,i,end,stations,*args,**kwargs)
    with (patch.dict(solve.RATIO,{ARM:1}),patch.object(solve.ct.breach.qd,"run",tap)):
        solve.run(c,ARM)
    for a in (ARM,"tjbase"):
        assert ts.trace(c,a)["control_ok"]
    with np.load(MC/(c+"-"+ARM+".npz")) as x,np.load(MC/(c+"-tjbase.npz")) as y:
        assert set(x.files)==set(y.files)
        for k in x.files:np.testing.assert_array_equal(x[k],y[k])
    path=MC/(c+"-300s-head.npz")
    np.savez_compressed(path,values=np.asarray(rows))
    save(c+"-head-history.json",dict(source=sha(HERE/(c+"-"+ARM+"-trace.json")),
            prior=sha(HERE/(c+"-tjbase-trace.json")),exact=True,digest=sha(path),records=len(rows)))


def moving(start,vol,cells,ci,flow):
    """Fill expansions from adjacent water. Contract at the current local concentration."""
    mass=start*vol[0]
    supply=mass
    state=np.empty(len(flow))
    peak=0.
    absolute=0.
    area_in=area_out=0.
    before=start
    for k,(old,v,cell,c,f) in enumerate(zip(vol[:-1],vol[1:],cells,ci,flow,strict=True)):
        dv=v-old
        filling=max(dv,0.)*cell+min(dv,0.)*before
        area_in+=max(dv,0.)
        area_out+=max(-dv,0.)
        begin=(old*before+filling)/v
        change=(c-begin)*(-math.expm1(-f/v))
        end=begin+change
        ret=c-change*v/f if f>0. else c
        assert min(begin,c)-1.e-6<=ret<=max(begin,c)+1.e-6
        assert min(begin,c)-1.e-6<=end<=max(begin,c)+1.e-6
        mass+=filling+(c-ret)*f
        supply+=max(filling,0.)+f*c
        absolute+=abs(end*v-old*before-filling-(c-ret)*f)
        peak=max(peak,abs(mass-end*v))
        state[k]=end
        before=end
    assert max(peak,absolute)<=1.e-6*supply
    return state,dict(closure=absolute/supply,peak=peak,
           storage_in=area_in,storage_out=area_out,start_m3=vol[0],end_m3=vol[-1])


def sequence(c,t,original):
    f=MC/(c+"-300s-head.npz")
    assert sha(f)==json.loads((HERE/(c+"-head-history.json")).read_bytes())["digest"]
    with np.load(f) as x:step,cell,node,integral,q,z,b,v=x["values"].T
    assert len(step)==len(t)*3 and (np.diff(step)==1).all()
    assert min(v)>0. and min(z)>=0. and min(node)>=0. and min(integral)>=0.
    np.testing.assert_array_equal(node[2::3],original["node"])
    np.testing.assert_array_equal(cell[2::3],original["cell"])
    np.testing.assert_allclose(v,original["volumes"][1:],rtol=1.e-6)
    u=np.maximum(-q,0.)
    incoming=(u+z)*300
    np.testing.assert_allclose(incoming.reshape(-1,3).sum(axis=1),original["arrivals"],rtol=1.e-9)
    mixture=np.divide(cell*u+b*z,u+z,out=node.copy(),where=u+z>0.)
    dx,x=op.projections()
    start=original["at_issue"]
    fixed,prior=trial.methods(original)
    model=dict(zero=node[2::3],frozen=fixed["frozen"],previous=fixed["incoming_mapped"],
           mean=node.reshape(-1,3).mean(axis=1))
    model["ema"]=trial.exchange(start,900.,node,np.full_like(node,300.))[0][2::3]
    ledgers={}
    fractions={"short":x["platform"]/dx,"mapped":(x["platform"]+39.)/dx,"half":.5}
    for tag,prop in fractions.items():
        for law,ci,water in (("point",node,incoming),("integral",integral,incoming),
                            ("directional",mixture,incoming),("sweep",node,abs(q)*300)):
            key=law+"_"+tag
            x,_,proof=trial.exchange(start,original["original"]*prop,ci,water)
            model[key]=x[2::3]
            ledgers[key]=proof
        for law,ci in (("changing",integral),("changing_point",node)):
            key=law+"_"+tag
            p,proof=moving(start,original["volumes"]*prop,cell,ci,incoming)
            model[key]=p[2::3]
            ledgers[key]=proof
    return model,dict(ledger=ledgers,prior=prior,integral_offset=np.mean(integral-node),
            endpoint_rms=op.rmse(integral-node),range_m3s=[q.min(),q.max()],
            reversals=np.sum(q[:-1]*q[1:]<0.),three_step_reversals=np.sum(
            (q.reshape(-1,3).min(axis=1)<0.)&(q.reshape(-1,3).max(axis=1)>0.)))


def assess(c):
    t,y,hold,source=trial.observations(c)
    original=trial.prepare(c,"nbase",t,trial.water(c))
    state,proof=sequence(c,t,original)
    dx,sites=op.projections()
    old=json.loads((HERE/(c+"-terminal.json")).read_bytes())["nbase"]["results"]
    outcome={}
    for pos in ("legacy","platform"):
        w=1.-2.*sites[pos]/dx
        values=outcome[pos]={}
        for label,p in state.items():
            ref=w*original["node"]+(1.-w)*original["cell"]
            x=w*p+(1.-w)*original["cell"]
            scores=values[label]=trial.paired(t,y,ref,x,hold)
            if label=="previous":assert normalize(scores)==old[pos]["incoming_mapped"]
    save(c+"-terminal-step.json",normalize(dict(analysis=proof,source=source,results=outcome,
                       record=sha(HERE/(c+"-head-history.json")))))


def conclusion():
    def read(c):return json.loads((HERE/(c+"-terminal-step.json")).read_bytes())
    rows={c:read(c) for c in CASES}
    primary=[c for c in CASES if c!="nov19"]
    targets={}
    for pos in ("legacy","platform"):
        loads=targets[pos]={}
        for k in rows[primary[0]]["results"][pos]:
            d={c:s["results"][pos][k] for c,s in rows.items()}
            whole={c:a["whole"] for c,a in d.items()}
            avg=lambda fn:np.mean([fn(whole[c]) for c in primary])
            err=avg(lambda q:q["rmse"])
            tag=loads[k]=dict(mean=err,original=avg(lambda q:q["original"]),
                  mae=avg(lambda q:q["mae"]),anomaly=avg(lambda q:q["anomaly"]),
                  wins=sum(whole[c]["rmse"]<whole[c]["original"] for c in primary),
                  changes={c:x["rmse"]-x["original"] for c,x in whole.items()},
                  hourly=avg(lambda q:q["hours"]["original"]-q["hours"]["trial"]),
                  removed=avg(lambda q:q["single"]["gain"]),
                  scale={str(s):avg(lambda q:q["scales"][str(s)]) for s in op.SCALE},
                  veto={c+"-"+p:x["rmse"]/x["original"]-1 for c,b in d.items() for p,x in b.items()
                                if x["rmse"]>1.05*x["original"]},
                  hold_loss=[c for c,q in whole.items() if q["hold"] is not None
                                            and q["original"]<q["hold"]<=q["rmse"]])
            if k.endswith("mapped") or k in ("zero","mean","ema"):
                print(pos,k,round(err,3),tag["wins"],len(tag["veto"]),flush=True)
    save("terminal-step-review.json",normalize(dict(groups=targets,
             receipts={c:sha(HERE/(c+"-terminal-step.json")) for c in CASES})))


if __name__=="__main__":
    for c in sys.argv[1:]:
        if c=="report":conclusion()
        elif c=="score":
            for key in CASES:assess(key)
        else:
            assert c in CASES
            if not (HERE/(c+"-head-history.json")).exists():record(c)
            assess(c)
