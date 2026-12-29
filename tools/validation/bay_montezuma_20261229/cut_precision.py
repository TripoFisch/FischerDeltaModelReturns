"""Paired untouched and split reach experiments at fixed numerical tolerances."""
from collections import Counter
from contextlib import nullcontext
import json
import sys
import time

import numpy as np
import fdmr_py
from fdmr_plugins.dsm2 import operate
from channel_cut import split,distances_for_rules
from path_water import prepare,FT
from marsh import MC,HERE,clock,utc,save,sha

CASES=("oct03","nov19")
SCALES=(4,6,8)
F=MC/"cut-pairs"


class Probe:
    """Keep all rule-driven operations and accepted step counts."""
    def __init__(self,sv):
        self.sv=sv
        self.command=[]
        self.steps=[]

    def __getattr__(self,k):
        return getattr(self.sv,k)

    def step(self,p,q):
        self.command.append([r[-1] for r in p]+[r[-1] for r in q])
        n=self.sv.step(p,q)
        self.steps.append(n)
        return n


def names(c,p,s):
    assert c in CASES and p in (0,1) and s in SCALES
    return f"{c}-{p}-e{s}"


def local_problem(net,h):
    i=net.channel_ids.index(513)
    l,r,L,n,sections=net.channels[i]
    z,q=h.initial[1][i]
    assert len(z)==len(q)==7 and abs(z[0]-h.initial[0][l])<1.e-5 and abs(z[-1]-h.initial[0][r])<1.e-5
    return dict(length=L,n=n,sections=sections,midpoints=net.midpoints[i],stage=z,flow=q,
                theta=h.theta,t0=h.t0,dt=h.dt,first=l,last=r,steps=h.steps)


def synthetic(row,bound,s,split_at,perturb):
    L,n=row["length"],row["n"]
    sec,mids=row["sections"],row["midpoints"]
    z=list(row["stage"])
    q=list(row["flow"])
    if perturb:
        assert split_at and abs(q[0])>1.e-3
        q[0]*=1.01
    level=[z[0],z[-1]]
    if split_at:
        channels=[(0,2,L/6,n,sec[:2]),(2,1,L-L/6,n,sec[1:])]
        mid=[mids[:1],mids[1:]]
        initial=[(z[:2],q[:2]),(z[1:],q[1:])]
        level.append(z[1])
    else:
        channels=[(0,1,L,n,sec)]
        mid=[mids]
        initial=[(z,q)]
    forcing=[(k,bound[:,k].tolist()) for k in range(2)]
    sv=fdmr_py.SaintVenant(len(level),channels,[],[],[],(level,initial,[]),
                            row["dt"],row["steps"],row["theta"],10.**(-s),
                            forcing,[],[],[],[],midpoints=mid)
    fields=[]
    tally=Counter()
    imbalance=through=peak=0.
    for _ in range(row["steps"]):
        tally[sv.step([],[])]+=1
        level,flow,_=sv.channel(0)
        if split_at:
            zr,qr,_=sv.channel(1)
            assert abs(level[-1]-zr[0])<1.e-10
            delta=abs(flow[-1]-qr[0])
            imbalance+=delta
            through+=abs(flow[-1])
            peak=max(peak,delta)
            level=list(level)+list(zr)[1:]
            flow=list(flow)+list(qr)[1:]
        fields.append([level,flow])
    a=np.asarray(fields,dtype=np.float64)
    assert a.shape==(row["steps"],2,7) and np.isfinite(a).all()
    np.testing.assert_allclose(a[:,0,[0,-1]],bound,rtol=0,atol=1e-10)
    bottom=np.array([u[0][0] for u in sec])
    assert np.min(a[:,0,:]-bottom)>0
    return a,dict(substeps=dict(tally),imbalance=imbalance/max(through,1),peak_m3s=peak)


def isolated(row,bounds,s):
    a,control=synthetic(row,bounds,s,False,False)
    out={"base":control}
    for positive in (False,True):
        b,report=synthetic(row,bounds,s,True,positive)
        dz,dq=np.max(abs(b-a),axis=(0,2))/np.array([FT,operate.CFS])
        matched=dz<=1.e-5 and dq<=1.e-4 and report["imbalance"]<1.e-6 and report["peak_m3s"]<1.e-5
        report.update(dz_ft=dz,dq_cfs=dq,matches=matched)
        out["positive" if positive else "split"]=report
    out["identity_ok"]=out["split"]["matches"] and not out["positive"]["matches"]
    return out


def run(c,p,s):
    issue,end=clock(c)
    tick=time.perf_counter()
    net,h,op,specs,tf,first,node,imposed=prepare(c)
    original=json.loads((HERE/(c+"-path-proof.json")).read_bytes())
    pts=original["positions_ft"]
    loc=local_problem(net,h)
    tag=names(c,p,s)
    result=dict(case=c,split=bool(p),power=s,t0=h.t0,dt=h.dt,issue=issue,steps=h.steps,stations=list(pts))
    info=split(net,h,op,1) if p else None
    result["geometry"]=info
    op.sv=Probe(operate.solver(net,h,specs,tolerance=10.**(-s)))
    levels=[]
    def visit(i,w):
        assert w.time==h.t0+(i+1)*h.dt
        levels.append([w.at(*z) for z in pts.values()])
    with distances_for_rules(info) if p else nullcontext():
        operate.run_up(op,tf,first)
        z,q,e=operate.simulate(op,h,specs,first,watch=visit)
    np.testing.assert_array_equal(z[:,node],imposed)
    stages=np.array(levels)
    seq=np.array(op.sv.steps)
    commands=np.array(op.sv.command)
    assert stages.shape==(h.steps,len(pts),2) and seq.shape==(h.steps,)
    assert all(np.isfinite(a).all() for a in (stages,commands,z,q,e))
    result.update(cycle_equal=True,counts={int(k):v for k,v in Counter(seq).items()})
    if p:
        x=q[:,info["original"],1]
        change=abs(x-q[:,info["leg"],0])
        result.update(imbalance=change.sum()/max(1.,abs(x).sum()),worst=change.max())
    else:
        try:
            result["isolated"]=isolated(loc,z[:,[loc["first"],loc["last"]]],s)
        except ValueError as exc:
            result["isolated"]=dict(failed=str(exc))
    export=F/(tag+".npz")
    np.savez_compressed(export,state=stages,parts=seq,commands=commands)
    result.update(sha256=sha(export),seconds=time.perf_counter()-tick)
    return result


def paired(c,s):
    info=[]
    for p in (0,1):
        tag=names(c,p,s)
        r=json.loads((F/(tag+".json")).read_bytes())
        info.append(r)
    left,right=info
    answer=dict(runs=info,passed=False)
    if "failed" in left or "failed" in right:return answer
    def arrays(v):
        file=F/(names(c,int(v["split"]),s)+".npz")
        assert sha(file)==v["sha256"]
        with np.load(file) as z:return {k:z[k] for k in z.files}
    u,v=arrays(left),arrays(right)
    a=u["state"]
    b=v["state"]
    assert a.shape==b.shape and left["stations"]==right["stations"]
    assert (left["dt"],left["t0"],left["issue"])==(right["dt"],right["t0"],right["issue"])
    times=left["t0"]+left["dt"]*np.arange(1,len(a)+1)
    keep=times>left["issue"]
    delta=np.abs(a-b)
    def first(mask):
        i=np.flatnonzero(mask)
        return utc(times[i[0]]) if len(i) else None
    sub=u["parts"]!=v["parts"]
    operation=np.any(u["commands"]!=v["commands"],axis=1)
    answer.update(first_substep=first(sub),n_substep=sub.sum(),
                  commands=operation.sum(),first_command=first(operation),
                  peak_command=np.max(abs(u["commands"]-v["commands"])))
    for key,j,limit in (("stage_ft",0,1.e-5),("flow_cfs",1,1.e-4)):
        diff=delta[:,:,j]
        stations=left["stations"]
        peak=diff.max(axis=1)
        per=diff[keep]
        row=answer[key]=dict(max=per.max(),maximum_with_warmup=diff.max(),rmse=np.sqrt(np.mean(per**2)),
            p50=float(np.median(per)),p99=float(np.quantile(per,.99)),counts=np.sum(peak[keep]>limit),
            first=first(peak>limit),stations=dict(zip(stations,per.max(axis=0).tolist())))
        if row["first"]:
            row["first_station"]=stations[int(diff[np.flatnonzero(peak>limit)[0]].argmax())]
    answer["passed"]=(answer["stage_ft"]["max"]<=1.e-5 and answer["flow_cfs"]["max"]<=1.e-4 and
                      not operation.any() and right["imbalance"]<1.e-6 and right["worst"]<1.e-5)
    if s==4:
        old=json.loads((HERE/("cut1-"+c+".json")).read_bytes())
        assert abs(answer["stage_ft"]["max"]-old["peak_stage_ft"])<1.e-10
        assert abs(answer["flow_cfs"]["max"]-old["peak_flow_cfs"])<1.e-8
    return answer


def execute(c,p,s):
    tag=names(c,p,s)
    meta=F/(tag+".json")
    if meta.exists():
        r=json.loads(meta.read_bytes())
        if "failed" not in r:assert r["sha256"]==sha(F/(tag+".npz"))
        print("existing",tag)
        return
    try:
        result=run(c,p,s)
    except ValueError as exc:
        if "step" not in str(exc).lower():raise
        result=dict(case=c,split=bool(p),power=s,failed=str(exc))
    meta.write_text(json.dumps(result,allow_nan=False,default=lambda x:x.item()))
    print(tag,"seconds",result.get("seconds"),"failed",result.get("failed"),flush=True)


def collect(s):
    result={c:paired(c,s) for c in CASES}
    save(f"paired-e{s}.json",result)
    for c,row in result.items():
        print(c,row["passed"],row.get("first_substep"),row.get("first_command"),
              row.get("flow_cfs",{}).get("max"),row["runs"][0].get("isolated",{}).get("identity_ok"))


if __name__=="__main__":
    F.mkdir(exist_ok=True)
    s=int(sys.argv[1])
    assert s in SCALES
    if s==8:
        previous=json.loads((HERE/"paired-e6.json").read_bytes())
        assert any(not r["passed"] for r in previous.values())
    if sys.argv[2]=="collect":collect(s)
    else:execute(sys.argv[2],int(sys.argv[3]),s)
