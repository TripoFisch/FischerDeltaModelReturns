"""Distributed and head-limited delivery. No station adjustment or input replacement."""
import inspect
import json
import os
import sys
import time
from unittest.mock import patch

import numpy as np

# Import the private binding first only in a minimum-equation run.
if __name__=="__main__" and len(sys.argv)==3 and "minimum" in sys.argv[2]:
    import node197_cases as node

import tp_demand as source
import tp_switch as ts
from marsh import HERE,CASES,MC,clock,save,sha
from node197_geometry import normalize

MODES=("drelay","dsuction")
previous=source.fraction


def next_share(old,z,mode):
    if mode not in MODES:
        return previous(old,z,mode)
    h=z[0]
    if mode=="dsuction":
        return np.full(4,np.sqrt(np.clip((h-2.)/.2,0.,1.)))
    restart=np.clip((h-2.1)/.1,0.,1.)
    stop=np.clip((h-2.)/.1,0.,1.)
    return np.clip(old,restart,stop)


def analytical():
    old=np.zeros(4)
    result=[]
    for h in (2.,2.05,2.1,2.15,2.2,2.1,2.05,2.1,2.025,2.,2.2):
        old=next_share(old,[h,10.],"drelay")
        result.append(old[0])
    np.testing.assert_allclose(result,[0.,0.,0.,.5,1.,1.,.5,.5,.25,0.,1.],atol=1.e-12)
    q=next_share(old,[2.05,-100.],"dsuction")
    np.testing.assert_allclose(q,.5)
    assert np.all(next_share(q,[1.,10.],"dsuction")==0)
    assert np.all(next_share(q,[5.,10.],"dsuction")==1)
    return result


def screen():
    check=analytical()
    with patch.object(source,"MODES",("dref",*MODES)),patch.object(source,"fraction",next_share):
        result={c:source.fixed(c,"nbase") for c in CASES}
    assert all(r["mismatch"]==0 for r in result.values())
    save("tp-motion-fixed.json",normalize(dict(cases=result,relay_cycle=check)))


def minimum(c,a):
    proof=json.loads((HERE/"node-197-build.json").read_bytes())
    assert sha(node.LIB/"fdmr_py.so")==proof["binding"]
    assert "DELTA_RESEARCH_VALVE" not in os.environ
    if a!="drefminimum":
        assert ts.trace("aug19","drefminimum")["demand"]["identity"]
    activated={"MZ_POLICY":"","MZ_ITERS":"40","MZ_HALVE":"","DELTA_RESEARCH_VALVE":"minimum"}
    setup=node.ci.operate.solver
    pocket={}
    def insert(net,h,specs,*args,**kw):
        p,pos,ports=node.indices(net,specs)
        east,west=ports
        assert east[1]==west[1] and east[2]==0 and west[1]==west[2]
        assert not east[4] and not west[4]
        os.environ.update(MZ_NODE=str(east[0]),MZ_POOL=str(p))
        proxy=node.Endpoint(setup(net,h,specs,*args,**kw),net,h,specs)
        pocket.update(solver=proxy,node=east[0],pool=p,area=net.pools[p][0])
        return proxy
    assert node.ts is ts and node.ci is ts.ci
    path=node.LIB.parent/(c+"-"+a+"-iterations.log")
    now=time.process_time()
    with patch.object(node.ci.operate,"solver",insert),patch.dict(os.environ,activated),path.open("wb") as dest:
        fd=os.dup(2)
        try:
            os.dup2(dest.fileno(),2)
            source.dynamic(c,a)
        finally:
            os.dup2(fd,2)
            os.close(fd)
    d=ts.trace(c,a)
    eq=node.process(path,d)
    law=node.local_law(pocket.pop("solver"),c,a)
    eq.update(law=law,configuration=pocket,settings=activated,binding=proof["binding"],
              cpu=time.process_time()-now)
    d.update(equation=eq)
    save(c+"-"+a+"-trace.json",normalize(d))


def run(c,a):
    assert c in CASES
    k=a.removesuffix("swap").removesuffix("minimum")
    assert k in (*MODES,"dfraction","dcommon","dref")
    assert ts.trace("aug19","dref")["demand"]["identity"]
    analytical()
    with patch.object(source,"MODES",(*source.MODES,*MODES)),patch.object(source,"fraction",next_share):
        try:
            if "minimum" in a:
                minimum(c,a)
            else:source.dynamic(c,a)
        except ValueError as e:
            if " ran dry at point " not in str(e):raise
            save(c+"-"+a+"-dry.json",dict(case=c,arm=a,source=sha(HERE/"tp_motion.py"),
                 failed=str(e),score=None,decision="reject dry channel"))
            print("dry",c,a,e,flush=True)


def benchmark(name,arms):
    import tp_benchmark as tb
    fixed=json.loads((HERE/"tp-motion-fixed.json").read_bytes())["cases"]
    default=tb.assignment
    def assign(c,a):
        if a not in MODES:return default(c,a)
        if fixed[c]["trials"][a]["exact"]:
            assert fixed[c]["reference"]==sha(ts.path(c,"nbase"))
            return "nbase","all applied commands identical by induction"
        assert ts.trace(c,a)["demand"]["reproduced"]
        return a,"replayed"
    with patch.object(tb,"assignment",assign):
        tb.benchmark(name,arms)


if __name__=="__main__":
    if sys.argv[1]=="screen":screen()
    elif sys.argv[1]=="benchmark":benchmark(sys.argv[2],sys.argv[3:])
    else:run(*sys.argv[1:])
