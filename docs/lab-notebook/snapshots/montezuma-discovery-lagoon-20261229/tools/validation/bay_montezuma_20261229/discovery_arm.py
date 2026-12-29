"""Conditional, conservative separate western canal calculations. SI in solver."""
import json
from pathlib import Path
import resource
import subprocess
import sys
import time
from unittest.mock import patch

import numpy as np

from marsh import HERE,MC,sha,save
from discovery_gauges import archive
import discovery_tank as dt
from discovery_tank import CASES,read,FT

WORK=MC/"discovery/arm"
SRC=HERE/"discovery_arm.rs"
EXE=WORK/"moving-ports"
INDEX=("gross_e","gross_w","gross_inner","input_e","input_w","input_inner","work","energy",
       "dissipation","storage_damping","velocity_damping","relative_work",
       "relative_global","relative_front","relative_rear","peak_head_equation",
       "minimum_volume","peak_flow","worst_step_m3","worst_iter","iterations","closures","coasting")
# Time step, simultaneous gradient number, common vertical shift, artificial
# western-only lag in seconds and gradient multiplier (zero for imposed lags).
CONFIG={"primary":(30,0,0.,0,1.),"fine":(15,0,0.,0,1.),"coarse":(60,0,0.,0,1.),
        "zero":(30,0,0.,0,0.),"half":(30,0,0.,0,.5),"twice":(30,0,0.,0,2.),
        "high":(30,0,.15,0,1.),"low":(30,0,-.15,0,1.),
        "lead5":(30,0,0.,-300,0.),"lag5":(30,0,0.,300,0.),
        "lead10":(30,0,0.,-600,0.),"lag10":(30,0,0.,600,0.),
        "vmin":(30,1,0.,0,1.),"oopen":(30,2,0.,0,1.),"ototal":(30,3,0.,0,1.)}
NET=("nbase","vmin","oopen","ototal")
BANDS={**dt.BANDS,"after_start":(24.,144.)}


def build():
    WORK.mkdir(exist_ok=True)
    cmd=["rustc","--edition","2021","-O","-C","codegen-units=1",SRC.name]
    subprocess.run([*cmd,"--test","-o",WORK/"test"],check=True)
    report=subprocess.run([str(WORK/"test"),"--test-threads=1"],capture_output=True,text=True)
    print(report.stdout)
    if report.returncode:raise RuntimeError(report.stderr)
    assert "5 passed" in report.stdout
    subprocess.run([*cmd,"-o",EXE],check=True)
    save("discovery-arm-build.json",dict(binary=sha(EXE),source=sha(SRC),command=cmd,
        tests=report.stdout.splitlines(),version=subprocess.check_output(["rustc","--version"],text=True).strip()))


def choices():
    site,params=dt.fixed()
    route=read("discovery-route-map.json")
    assert route["guard"] and route["inputs"]==sha(HERE/"discovery-lagoon-basins.json")
    area=read("discovery-lagoon-basins.json")
    assert area["connected"]
    fractions=route["runs"]["main"]["front_area_fraction"]
    lp=route["runs"]["main"]["length"]
    lm=params["length"]["west"]["line"]
    variants={}
    for label,(a,b,s,e,w) in params["variants"].items():
        variants[label]=[0,1.,1.,a,b,s,e,w,0.,0.,0.]
    for s in (1.,1.5,2.):
        for k in ("line","composite"):
            a,b=[params["length"][v][k] for v in ("east","west")]
            variants["original_%s_%g"%(k,s)]=[0,1.,1.,a,b,s,0.,1.,0.,0.,0.]
    for allocation in ("pair","all"):
        share=area["western_fraction_"+allocation]
        def add(key,front,length,s,inner=0.,inner_area=0.,k=0.):
            variants[allocation+"_"+key]=[1,share,front,0.,length,s,0.,1.,inner,inner_area,k]
        add("static",1.,0.,1.)
        for s in (1.,1.5,2.):
            add("mouth_%g"%s,1.,lm,s)
            add("plug_%g"%s,1.,lm+lp/3.,s)
            for cut,p in (("half",.5),("third",1/3.),("two_thirds",2/3.)):
                for k in (1.,0.):
                    label="two_%s_%g_%g"%(cut,k,s)
                    add(label,fractions[cut],lm+p*lp*.5,s,lp*.5,s,k)
                    if cut=="half" and s>1.:
                        add(label+"_inner",fractions[cut],lm+p*lp*.5,1.,lp*.5,s,k)
    assert len(variants)==79
    return site,dict(variants=variants,table=params["table_m_m2"],signals=NET,config=CONFIG,
                 verification=sha(HERE/"discovery-gauge-support.json"),
                 geometry=sha(HERE/"discovery-route-map.json"))


def sample(c,t):
    changes=[]
    receipts={}
    for arm in NET:
        u,_,east,west,_,_=archive(c,arm)
        np.testing.assert_array_equal(t,u[:len(t)])
        changes.append((west-east)[:len(t)]*FT)
        receipts[arm]=read(c+"-"+arm+"-trace.json")["equation"]["law"]["sha"]
    return np.asarray(changes),receipts


def run_series(t,h,delta,layout,selection):
    curves=layout["table"]
    labels=[(s,q) for s in selection for q in CONFIG]
    words=[len(curves),*np.ravel(curves),len(t),*h*FT,len(delta),*delta.ravel(),len(labels)]
    for key,tag in labels:
        words.extend([*CONFIG[tag],*layout["variants"][key]])
    block=(" ".join(map(str,words))+"\n").encode("ascii")
    p=subprocess.run([str(EXE)],input=block,capture_output=True)
    if p.returncode:raise RuntimeError(p.stderr.decode())
    values=np.frombuffer(p.stdout,dtype="<f8").reshape(len(labels),len(t)*5+len(INDEX))
    assert np.isfinite(values).all()
    return labels,values


def simulate(c,t,h,layout):
    levels={}
    receipts={}
    delta,inputs=sample(c,t)
    # Exact check of the common, unchanged pressure laws without a gradient.
    previous=dt.WORK/(c+"-traces.npz")
    assert sha(previous)==read("discovery-tank-budgets.json")[c]["digest"]
    with np.load(previous) as old:
        np.testing.assert_array_equal(old["t"],t)
        subset=old["labels"][:,1]=="primary"
        ref=dict(zip(old["labels"][subset,0],old["rows"][subset,:len(t)*3:3]))
    comparison={}
    variants=list(layout["variants"])
    for k in range(0,len(variants),8):
        labels,batch=run_series(t,h,delta,layout,variants[k:k+8])
        for (model,tag),row in zip(labels,batch):
            section=row[:len(t)*5].reshape(-1,5)
            front,tail,qe,qw,qi=section.T
            q=dict(zip(INDEX,row[-len(INDEX):]))
            q["valid"]=bool(q["relative_work"]<1.e-6 and q["minimum_volume"]>=0. and
                q["worst_step_m3"]<=1.01e-6 and q["peak_head_equation"]<1.e-7 and
                max(q["relative_global"],q["relative_front"],q["relative_rear"])<=1.e-6 and
                min(q["velocity_damping"],q["storage_damping"],q["dissipation"])>=-1.e-5)
            assert abs(tail[0]/FT-h[0])<1.e-9
            if model.startswith("original_") or model=="archive":assert min(qe)>=0.
            if model in ref and tag=="zero":
                comparison[model]=1000.*np.sqrt(np.mean((ref[model]-tail)**2))
                assert comparison[model]<1.e-5
            levels[model,tag]=tail/FT
            if tag=="primary" and "_two_" in model:levels[model,"front"]=front/FT
            receipts.setdefault(model,{})[tag]=q
    for name in variants:
        for variant in ("fine","coarse"):
            diff=(levels[name,variant]-levels[name,"primary"])*FT*1000.
            receipts[name][variant]["rms_mm"]=float(np.mean(diff**2)**.5)
    return levels,dict(repeated_mm=comparison,inputs=inputs,records=receipts)


def process(c):
    info=read("discovery-arm-build.json")
    assert sha(EXE)==info["binary"] and sha(SRC)==info["source"]
    site,layout=choices()
    t,h,y,hours=dt.verify(site,c)
    def seconds():
        r=resource.getrusage(resource.RUSAGE_CHILDREN)
        return time.process_time()+r.ru_utime+r.ru_stime
    then=seconds()
    m,logs=simulate(c,t,h,layout)
    logs["cost"]=seconds()-then
    # No observed DBD or DBD error enters the scenarios above.
    scores={}
    for band,(a,b) in BANDS.items():
        keep=np.isfinite(y)&(hours>a)&(hours<=b)
        if band=="hourly":keep&=t%3600==0
        total=int(keep.sum())
        if total < (96 if band=="hourly" else 400):
            scores[band]=dict(n=total,usable=False)
            continue
        items={}
        for q in CONFIG if band=="whole" else ("primary",):
            record={}
            for model in layout["variants"]:
                group=model.split("_")[0]
                static=group+"_static" if group in ("all","pair") else group if group in ("total","open") else "archive"
                x=dt.analyze(t[keep],h[keep],y[keep],m[model,q][keep],m[static,q][keep],m["archive",q][keep])
                if "_two_" in model and q=="primary":
                    early=m[model,"front"][keep]
                    x["front"] = dt.analyze(t[keep],h[keep],y[keep],early,m[static,q][keep],m["archive",q][keep])
                    x["between_rmse"]=np.std(early-m[model,q][keep])
                record[model]=x
            items[q]=record
        scores[band]=dict(n=total,usable=True,items=items)
    assert not scores["five"]["usable"] and scores["after_start"]["usable"]
    save("discovery-arm-"+c+"-meters.json",logs)
    save("discovery-arm-"+c+"-scores.json",dict(case=c,layout=layout,bands=scores))
    print(c,round(logs["cost"],3),"s, valid",
        sum(all(item["valid"] for item in q.values()) and q["fine"]["rms_mm"]<1. for q in logs["records"].values()))
    for key in ("archive","original_line_1","original_composite_1","pair_static","pair_mouth_1",
                "pair_plug_1","pair_two_half_1_1","all_two_half_1_1"):
        z=scores["whole"]["items"]["primary"][key]
        print(key,round(z["rmse"],5),round(z["lag"],2),round(z["ratio"],3))


if __name__=="__main__":
    if sys.argv[1]=="build":build()
    else:
        for c in sys.argv[1:]:
            assert c in CASES
            process(c)
