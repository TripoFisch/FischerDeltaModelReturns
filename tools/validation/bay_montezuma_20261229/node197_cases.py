"""Instrument the equation at the paired Discovery Bay mouths through time."""
from collections import Counter
import json
import os
from pathlib import Path
import re as re
import sys
import time
from unittest.mock import patch

import numpy as np

LIB=Path(os.environ["MC"])/"step/newton/lib"
sys.path.insert(0,str(LIB))
import fdmr_py
assert Path(fdmr_py.__file__).resolve()==(LIB/"fdmr_py.so").resolve()
import chadbourne_identify as ci
import tp_switch as ts
from marsh import HERE,MC,sha,save

NEWTON={"nbase":"","nhalf":"half","nlate":"late","nquarter":"quarter","nvector":"aitken"}
EQUATION={"vmin":"minimum","vnorm":"norm","vhead":"head"}
HOST=("vmin","nbase")


def indices(net,specs):
    p=net.pool_names.index("discovery_bay")
    sizes=ci.operate.pool_sizes(net,specs)
    assert sizes[p]==3
    row=sum(sizes[:p])+p
    ports=net.pools[p][1]
    dbids=[net.node_ids[k] for k,*_ in ports]
    assert dbids==[197,198] and len(ports)==2
    return p,row,ports


class Endpoint:
    """Read-only traces of accepted states. Include both east and west."""
    def __init__(self,sv,net,h,specs):
        self.child=sv
        self.p,self.row,self.ports=indices(net,specs)
        self.states=[]
        np.testing.assert_allclose(sv.elements()[self.row:self.row+3],h.initial[2][self.p])
        self.capture(0)

    def __getattr__(self,name):
        return getattr(self.child,name)

    def capture(self,n):
        z=self.child.node_levels()
        pool,left,right=self.child.elements()[self.row:self.row+3]
        self.states.append((n,pool,z[self.ports[0][0]],z[self.ports[1][0]],left,right))

    def step(self,params,inflow):
        parts=self.child.step(params,inflow)
        self.capture(parts)
        return parts


def local_law(monitor,c,arm):
    trace=np.asarray(monitor.states)
    path=MC/"step/newton"/(c+"-"+arm+"-ports.npz")
    np.savez(path,trace=trace)
    parts,pool,east,west,qe,qw=trace[1:].T
    result=dict(n=len(pool),ports=monitor.ports,columns=["parts","pool_m","east_m","west_m","east_m3s","west_m3s"],
                sha=sha(path),stagger=parts.sum()-len(parts))
    for name,head,q,port in (("east",east-pool,qe,monitor.ports[0]),("west",west-pool,qw,monitor.ports[1])):
        _,pos,neg,_,_=port
        scale=(2*9.81)**.5
        assert pos>0
        a=q/(pos*scale)
        headloss=a*abs(a)
        if neg==0:
            residual=np.abs(np.minimum(a,headloss-head))
        else:
            b=q/(neg*scale)
            residual=np.abs(np.where(q>=0,headloss,b*abs(b))-head)
        sample=np.flatnonzero((residual>1.e-4)|((q< -1.e-9)&(neg==0)))
        result[name]=dict(minimum=q.min(),maximum=q.max(),reverse=(q< -1.e-9).sum(),
            holding=(abs(q)<=1.e-9).sum(),flowing=(q>1.e-9).sum(),worst=residual.max(),
            mean_abs=np.mean(residual),rms=np.mean(residual**2)**.5,
            violations=len(sample),examples=[dict(k=int(k+1),q=q[k],dh=head[k],residual=residual[k])
                                          for k in sample[:15]])
    return result


def observations(path,events):
    rows=[]
    records=[]
    causes=[]
    with path.open() as file:
        for line in file:
            parts=line.split()
            if not parts:continue
            key=parts[0]
            if key=="N197_ROW":
                values=[float(s) for s in parts[1:]]
                assert len(values)==9
                rows.append(values)
            elif key=="N197_RES":
                u=line.split(" ",4)
                rows[-1].extend([float(s) for s in u[1:4]])
                rows[-1].append(u[4].strip())
            elif key=="MZ_CAUSE":causes.append(line.strip())
            elif key=="N197_END":
                k,n,i=map(int,parts[1:])
                assert k==len(records)+1
                records.append((k,n,i))
                if rows or causes:
                    events.append(dict(k=k,accepted=n,iterations=i,causes=causes,rows=rows))
                    rows=[]
                    causes=[]
    assert not rows and not causes
    return np.asarray(records)


def process(path,run):
    events=[]
    rec=observations(path,events)
    assert run["subdivided"]==rec[rec[:,1]>1,:2].tolist() and run["last"]==len(rec)
    counts=Counter(map(str,rec[:,2]))
    rows=[q for p in events for q in p["rows"]]
    # Keep rejected trajectories and the first example of each slowest solve.
    ranked=sorted(events,key=lambda d:(bool(d["causes"]),d["iterations"]),reverse=True)
    picked=ranked[:max(3,min(10,sum(p["accepted"]>1 for p in ranked)))]
    result=dict(log=sha(path),iterations=rec[:,2].sum(),distribution=dict(counts),
         slow=len(events),median=np.median(rec[:,2]),peak=rec[:,2].max(),
         step_damped=sum(any(x[2]!=1. for x in p["rows"]) for p in events),
         rejected=[dict(k=p["k"],causes=p["causes"]) for p in events if p["causes"]],
         columns=["iteration","dt","alpha","stage","head","flow","d_stage","d_head","d_flow",
                  "max_dz","max_dq","max_q","locations"],
         details=picked,raw_rows=len(rows))
    return result


def check_archive(prior,updated):
    with np.load(prior) as a,np.load(updated) as b:
        assert a.files==b.files
        delta={k:np.max(np.abs(a[k]-b[k])) for k in a.files}
        return dict(prior=sha(prior),updated=sha(updated),differences=delta,
                 exact=all(float(v)==0 for v in delta.values()))


def main(c,arm):
    start=time.process_time()
    proof=json.loads((HERE/"node-197-build.json").read_bytes())
    assert sha(LIB/"fdmr_py.so")==proof["binding"]
    settings={"MZ_POLICY":"","MZ_ITERS":"40","MZ_HALVE":""}
    mode=arm.removesuffix("t")
    split=arm!=mode
    share=ci.F
    if arm=="vminswap":
        mode="vmin"
        split=True
        share=1.-ci.F
    if mode in NEWTON:settings["MZ_POLICY"]=NEWTON[mode]
    elif mode in EQUATION:settings["DELTA_RESEARCH_VALVE"]=EQUATION[mode]
    else:raise ValueError(arm)
    if mode!="nbase":
        for a in ("nbase","nbaset"):
            assert ts.trace("oct03",a)["equation"]["reference"]["exact"]
    assert "DELTA_RESEARCH_VALVE" not in os.environ
    original=ci.operate.solver
    key=c+"-"+arm
    log=LIB.parent/(key+"-iterations.log")
    pocket={}
    def observe(net,h,specs,*args,**kw):
        p,pos,ports=indices(net,specs)
        east,west=ports
        assert east[1]==west[1] and east[2]==0 and west[1]==west[2] and not east[4] and not west[4]
        os.environ.update(MZ_NODE=str(east[0]),MZ_POOL=str(p))
        proxy=Endpoint(original(net,h,specs,*args,**kw),net,h,specs)
        pocket.update(solver=proxy,node=east[0],pool=p,area=net.pools[p][0])
        return proxy
    with (patch.dict(ts.POLICY,{arm:(split,None)}),patch.object(ci,"F",share),
        patch.dict(ci.REFS,{1.e-4:mode}),patch.dict(os.environ,settings),
        patch.object(ci.operate,"solver",observe),log.open("wb") as out):
        fd=os.dup(2)
        try:
            os.dup2(out.fileno(),2)
            ts.run(c,arm)
        finally:
            os.dup2(fd,2)
            os.close(fd)
    data=ts.trace(c,arm)
    result=process(log,data)
    law=local_law(pocket.pop("solver"),c,arm)
    result.update(law=law,configuration=pocket,settings=settings,binding=proof["binding"])
    old=None
    if mode=="nbase":
        branch="itwin" if split else "icurr"
        old=MC/(c+"-"+branch+".npz")
        checks={k:check_archive(MC/(c+"-"+branch+k+".npz"),MC/(key+k+".npz"))
                for k in ("-history","-checks")}
        result["additional"]=checks
        assert all(r["exact"] for r in checks.values())
        assert data["subdivided"]==ts.trace(c,branch)["subdivided"]
    if not split and mode in EQUATION:old=Path(os.environ["HY"])/(c+"-valve"+EQUATION[mode]+".npz")
    if old is not None and old.exists():result["reference"]=check_archive(old,MC/(key+".npz"))
    result["cpu"]=time.process_time()-start
    data.update(equation=result)
    save(key+"-trace.json",data)
    print(key,result.get("reference",{}).get("exact"),len(result["rejected"]),law["east"]["violations"],
            law["east"]["worst"],result["slow"],result["peak"],data["ec_peak"])


if __name__=="__main__":main(*sys.argv[1:])
