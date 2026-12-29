"""Condition identical pressure alternatives on the same simulated surface gradient."""
import inspect
import sys
from unittest.mock import patch
import numpy as np
import discovery_tank as dt
from discovery_west_build import WORK,EXE,SRC
from discovery_tank import CASES,read,fit,FT,HERE,MC,sha,save
from discovery_gauges import archive,alignment

CONFIG={"primary":(30,1.,0.),"fine":(15,1.,0.),"coarse":(60,1.,0.),
        "zero":(30,0.,0.),"half":(30,.5,0.),"twice":(30,2.,0.),
        "high":(30,1.,.15),"low":(30,1.,-.15)}
NETWORKS=("nbase","vmin","oopen","ototal")


def driver(t,y,west,east):
    gradient=(west-east)*FT
    block=inspect.getsource(dt.simulate)
    old="*h*FT,len(labels)"
    assert block.count(old)==1
    fn={}
    exec(compile(block.replace(old,"*h*FT,*_gradient,len(labels)"),"<unshifted-west>","exec"),
         {**vars(dt),"EXE":EXE,"WORK":WORK,"CONFIG":CONFIG,"_gradient":gradient},fn)
    def simulate(case,time,h,layout):
        np.testing.assert_array_equal(time,t)
        np.testing.assert_array_equal(h,y)
        return fn["simulate"](case,time,h,layout)
    return simulate


def verify_zero(c,arm):
    ref=read("discovery-tank-budgets.json")[c]["digest"]
    prior=dt.WORK/(c+"-traces.npz")
    assert sha(prior)==ref
    def get(w,key):
        with np.load(w) as data:
            slots=data["labels"][:,1]==key
            x=data["rows"][slots,:-len(dt.INDEX)][:,::3]
            return data["labels"][slots,0],x
    sites,values=get(prior,"primary")
    other,now=get(WORK/(c+"-"+arm+"-traces.npz"),"zero")
    np.testing.assert_array_equal(sites,other)
    err=np.std(values-now,axis=1)
    rms=np.mean((values-now)**2,axis=1)**.5
    assert max(rms)*1e3<1.e-5
    return dict(previous=ref,peak_std_mm=max(err)*1e3,peak_rms_mm=max(rms)*1e3)


def test(c,arm,site,layout):
    assert arm in NETWORKS
    t,h,y,hours=dt.verify(site,c)
    r=read(c+"-"+arm+"-trace.json")
    u,_,z,w,_,_=archive(c,arm)
    np.testing.assert_array_equal(t,u[:len(t)])
    east,west=z[:len(t)],w[:len(t)]
    signal=west-east
    source=dict(hash=r["equation"]["law"]["sha"],n=len(t),mean_ft=signal.mean(),
                rms_ft=np.mean(signal**2)**.5,peak_ft=max(abs(signal)),
                m2=alignment(t,east,west))
    with patch.object(dt,"simulate",driver(t,h,west,east)),patch.object(dt,"verify",lambda *_:(t,h,y,hours)):
        scores,budget=dt.quantify(c+"-"+arm,site,layout)
    assert not scores["five"]["usable"] and scores["after_start"]["usable"]
    budget["zero"]=verify_zero(c,arm)
    budget["gradient"]=source
    print(c,arm,round(source["m2"]["lag_minutes"],3),round(source["rms_ft"],5))
    return scores,budget


def run(arm,*cases):
    proof=read("discovery-west-build.json")
    assert sha(EXE)==proof["binary"] and sha(SRC)==proof["source"]
    site,layout=dt.fixed()
    layout["config"]=CONFIG
    label="discovery-west-"+arm+("-pilot" if cases else "")
    grades={}
    budgets={}
    with patch.object(dt,"CONFIG",CONFIG),patch.dict(dt.BANDS,{"after_start":(24.,144.)}):
        for c in (cases or CASES):
            assert c in CASES
            grades[c],budgets[c]=test(c,arm,site,layout)
        result=dt.decide(grades,budgets,layout)
    for name,item in result.items():
        for x in item["tests"].values():
            x["extra_veto"]=x["bands"]["after_start"]["max_loss_pct"]>5.
        item["strict"]=item.get("eligible",False) and not any(x["extra_veto"] for x in item["tests"].values())
        if name in ("archive","total","total_line_1","total_composite_1"):
            q=item["tests"]["archive"]["sensitivity"]["primary"]
            print(arm,name,round(q["own"],6),round(q["phase"],3),item["strict"])
    save(label+"-cases.json",grades)
    save(label+"-budgets.json",budgets)
    save(label+"-review.json",dict(network=arm,layout=layout,source=proof["binary"],
               scores=sha(HERE/(label+"-cases.json")),ledgers=sha(HERE/(label+"-budgets.json")),
               summary=result))


if __name__=="__main__":run(*sys.argv[1:])
