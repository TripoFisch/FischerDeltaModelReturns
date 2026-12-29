"""Find rejected steps without modifying an installed or shared solver."""
import json
import os
from pathlib import Path
import re
import sys
from unittest.mock import patch

import numpy as np

PRIVATE=Path(os.environ["MC"])/"step/lib"
sys.path.insert(0,str(PRIVATE))
import fdmr_py
assert Path(fdmr_py.__file__).resolve()==(PRIVATE/"fdmr_py.so").resolve()

import chadbourne_identify as ci
from marsh import HERE,MC,save,sha

BASE={"adiag":40,"a80":80,"a160":160,"aunion":40}


def previous(c,arm):
    return json.loads((HERE/(c+"-"+arm+"-trace.json")).read_bytes())


def equal(c,a,b,name):
    original=MC/(c+"-"+a+name+".npz")
    private=MC/(c+"-"+b+name+".npz")
    record={}
    with np.load(original) as x,np.load(private) as y:
        assert x.files==y.files
        for k in x.files:
            record[k]=bool(np.array_equal(x[k],y[k]))
    return dict(prior=sha(original),updated=sha(private),fields=record,equal=all(record.values()))


def location(message,ids):
    loc=re.search(r"(Node|Element|Channel)\((\d+)(?:, (\d+))?\)",message)
    if not loc:return None
    kind,index,k=loc.groups()
    i=int(index)
    if kind!="Element":
        return {"type":kind,"id":ids[kind][i],"point":k}
    j=i
    for name,values in ids["Element"].items():
        if j<len(values):
            return {"type":name,"ordinal":j,"id":values[j],"point":k}
        j-=len(values)
    return {"type":"unknown","ordinal":i,"point":k}


def read_log(path,labels):
    rows=[]
    causes=[]
    for line in path.read_text().splitlines():
        if line.startswith("MZ_CAUSE "):
            _,duration,message=line.split(" ",2)
            causes.append(dict(seconds=float(duration),reason=message,location=location(message,labels)))
        elif line.startswith("MZ_HALVED "):
            _,i,pieces,forced=line.split()
            rows.append(dict(k=int(i),parts=int(pieces),scheduled=forced=="true",retries=causes))
            causes=[]
    assert not causes
    return rows


def run(c,arm):
    build=json.loads((HERE/"adaptive-step-build.json").read_bytes())
    assert sha(PRIVATE/"fdmr_py.so")==build["binding"]
    mode=arm.removesuffix("t")
    split=mode!=arm
    iters=BASE[mode]
    original=ci.operate.solver
    forced=[]
    if mode!="adiag":
        controls=[previous(c,a) for a in ("adiag","adiagt")]
        assert all(r["private"]["unchanged"] for r in controls)
        if mode=="aunion":
            forced=sorted({k for h in controls for k,v in h["subdivided"]})
        elif not any("NoConvergence" in q["reason"] for r in controls
                     for event in r["private"]["events"] for q in event["retries"]):
            print("No nonlinear limit",c,mode)
            return
    labels={}
    def observe(net,h,specs,*args,**kw):
        labels.update(Node=net.node_ids,Channel=net.channel_ids,Element={
            "pool":list(getattr(net,"pool_names",range(len(net.pools)))),
            "link":list(getattr(net,"link_names",range(len(net.links)))),
            "gate":list(getattr(net,"gate_names",range(len(specs["gates"])))),
            "flood":list(getattr(net,"flooded_names",range(len(net.flooded))))})
        return original(net,h,specs,*args,**kw)
    key=c+"-"+arm
    log=MC/"step"/(key+"-retry.log")
    env=dict(MZ_HALVE=",".join(map(str,forced)),MZ_ITERS=str(iters))
    with (patch.dict(ci.ARMS,{arm:(ci.F if split else None,1.e-4)}),
          patch.dict(ci.REFS,{1.e-4:mode}),patch.dict(os.environ,env),
          patch.object(ci.operate,"solver",observe),log.open("wb") as f):
        fd=os.dup(2)
        try:
            os.dup2(f.fileno(),2)
            ci.full(c,arm)
        finally:
            os.dup2(fd,2)
            os.close(fd)
    data=previous(c,arm)
    events=read_log(log,labels)
    assert [[r["k"],r["parts"]] for r in events]==data["subdivided"]
    assert [r["k"] for r in events if r["scheduled"]]==forced
    private=dict(environment=env,binding=build["binding"],events=events,log=sha(log))
    if mode=="adiag":
        prior="itwin" if split else "icurr"
        checks={s:equal(c,prior,arm,s) for s in ("","-checks","-history")}
        private.update(previous=prior,archives=checks,unchanged=all(v["equal"] for v in checks.values())
                       and previous(c,prior)["subdivided"]==data["subdivided"])
    data.update(private=private)
    save(key+"-trace.json",data)
    print(c,arm,private.get("unchanged"),len(events),events[:2])


if __name__=="__main__":run(*sys.argv[1:])
