"""Common clock for the gate trial, unaffected baseline and actual measurements."""
from pathlib import Path
import json
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
sys.path[:0]=[str(BASE/"bay_cross_channel_20261227"),str(BASE/"bay_fork_water_20261227")]
import clock_rule as gate
import hydrometry as hm
from hydrometry import hydro,sha

FIELDS=("control","brief","held")
SITES={"SUT":379,"SSS":383,"GES":423,"SDC":421,"GSS":366,"FPT":414,"DLC":365}
BANDS={"all":(0,332),"first8":(0,8),"day1":(0,24),"1-2":(0,48),"3-5":(48,120),
       "6-10":(120,240),"11-14":(240,332)}


def inputs():
    info,a,settings,t,reference=gate.sources()
    prior,obs=hydro.inputs()
    assert t[0]==info["origin"]==prior["origin"] and t[-1]==info["end"]
    selector=(prior["t"]>t[0])&(prior["t"]%900==0)
    assert np.array_equal(prior["t"][selector],t[1:])
    with np.load(gate.PREVIOUS,allow_pickle=False) as pairs:
        saved=dict(pairs)
    files=[Path(__file__),Path(gate.__file__),gate.FILE,gate.PREVIOUS,Path(hydro.__file__),
           Path(hm.__file__),hydro.GAUGES,hydro.HISTORY]
    solutions={}
    for key in FIELDS:
        p=HERE/("opening-"+key+".npz")
        report=json.loads(p.with_suffix(".json").read_bytes())
        sources=[HERE/"solve.py",Path(gate.__file__),gate.FILE,p,hydro.WATER,
                 BASE/"bay_fork_water_20261227/forkcase-original.npz",
                 BASE.parents[1]/"python/fdmr_plugins/dsm2/operate.py",BASE/"assimilation/forecast_origin.py"]
        assert report["digest"]=={z.name:sha(z) for z in sources}
        files.extend([*sources,p.with_suffix(".json")])
        assert report["issue"]==t[0] and report["end"]==t[-1] and report["estimate"]==[False,True]
        with np.load(p,allow_pickle=False) as f:
            data={name:(v.astype(float) if v.dtype.kind=="f" else v) for name,v in f.items()}
        assert np.array_equal(prior["t"],data["t"]) and np.array_equal(settings[:,0],data["position_t"])
        expect=settings[:,1].copy()
        if key!="control":
            cutoff=t[0]+8*3600 if key=="brief" else t[-1]
            expect[(settings[:,0]>t[0])&(settings[:,0]<=cutoff)]=info["rule"]["open"]
        assert np.array_equal(data["position"],expect)
        assert np.isfinite(data["z"]).all() and np.min(data["v"])>0
        pre=data["t"]<=t[0]
        assert np.array_equal(data["xnodes"],prior["xnodes"])
        if key=="control":
            assert np.array_equal(data["ids"][:len(prior["ids"])],prior["ids"])
            for attr in ("q","v"):
                assert np.array_equal(data[attr][:,:len(prior["ids"])],prior[attr])
            assert np.array_equal(data["step"],prior["step"])
        else:
            for attr in ("q","v","step","z"):
                assert np.array_equal(data[attr][pre],solutions["control"][attr][pre]),attr
        data["origin"]=t[0]
        solutions[key]=data
    return t[1:],saved,solutions,prior,obs,selector,{p.relative_to(BASE.parents[1]).as_posix():sha(p) for p in files}


def budget(v,control):
    fork=hydro.storage(v,False)
    j=list(v["ids"]).index(365)
    post=v["t"]>v["origin"]
    q=v["q"][post,j]
    storage=v["v"][:,j]
    diff=np.diff(storage)[post[1:]]
    residual=q[:,0]-q[:,1]-diff/300
    changed=np.flatnonzero(np.any(q!=control["q"][post,j],axis=1))
    flows={}
    for name,series in zip(("up","down","mid"),[q[:,0],q[:,1],q.mean(axis=1)],strict=True):
        flows[name]=dict(positive=float(series[series>0].sum()*300),
                         negative=float(series[series<0].sum()*300),net=float(series.sum()*300))
    return dict(changed=int(len(changed)),first_change_s=int((changed[0]+1)*300) if len(changed) else None,
                local=fork,channel=hydro.stat(residual),volumes=flows,
                net_storage_change=float(diff.sum()),minimum=float(v["v"].min()),
                verified=int((~post).sum()))


def observed(t,records):
    prior=records[(records[:,0]<t[0])&(records[:,0]>=t[0]-900-21600)]
    hold=float(prior[-1,1]) if len(prior) else None
    y={s:v for s,v,*_ in records}
    return np.array([y.get(k,np.nan) for k in t]),hold


def compare(t,obs,methods,stage=False,extra=None):
    result={}
    hours=(t-(t[0]-900))/3600
    valid=np.isfinite(obs)
    panels={tag:(hours>lo)&(hours<=hi) for tag,(lo,hi) in BANDS.items()}
    if extra:
        panels.update(extra)
    for label,mask in panels.items():
        ix=mask&valid
        y=obs[ix]
        row=dict(n=len(y),supported=bool(len(y)>=24),missing=int(mask.sum()-len(y)))
        if len(y):
            row["negative"]=int((y<0).sum())
            for k,v in methods.items():
                data=v[ix]
                assert np.isfinite(data).all()
                error=data-y
                bias=float(error.mean())
                if stage:
                    error=error-bias
                row[k]=dict(bias=bias,rms=float(np.mean(error**2)**.5),
                            mae=float(abs(error).mean()))
                if not stage:
                    row[k].update(wrong=int(((data<0)!=(y<0)).sum()),
                         false_upstream=int(((data<0)&(y>=0)).sum()))
                if label=="all" and len(y)>=288 and np.ptp(t[ix])>=72*3600 and np.ptp(data)>0:
                    row[k]["cycle"]=hm.cycle(t[ix],data,y)["response"]
        result[label]=row
    return result


def evaluate():
    t,saved,solutions,prior,obs,sel,receipt=inputs()
    flow,measurements,levels={}, {}, {}
    for s,ch in {**SITES,"Mallard":489}.items():
        if s=="Mallard":
            ts,x,_=hydro.compare(prior,obs,s,ch)
            assert np.array_equal(ts,t)
            y,hold,ref=x[:,0],x[0,3],x[:,2]
        else:
            y,hold=observed(t,saved[s+"_discharge"])
            ref=saved[s+"_flow"][1:].mean(axis=1)
        measurements[s]=y
        methods={"DSM2":ref}
        if hold is not None:
            methods["hold"]=np.full(len(t),hold)
        for name,v in solutions.items():
            j=list(v["ids"]).index(ch)
            ends=v["q"][sel,j]
            methods[name]=ends.mean(axis=1)
            if s=="DLC":
                methods[name+"_up"],methods[name+"_down"]=ends.T
        flow[s]=methods
        if s in ("FPT","SDC","GSS","DLC"):
            y,hold=observed(t,saved[s+"_gage_height"])
            z={"DSM2":saved[s][1:].mean(axis=1)}
            if hold is not None:
                z["hold"]=np.full(len(t),hold)
            for name,v in solutions.items():
                z[name]=v["z"][sel,list(v["ids"]).index(ch)].mean(axis=1)
            levels[s]=compare(t,y,z,True)
    split=("SUT","SSS","SDC")
    flow["sum"]={k:sum(flow[s][k] for s in split) for k in flow["SUT"] if all(k in flow[s] for s in split)}
    measurements["sum"]=sum(measurements[s] for s in split)
    stamp=t[np.isfinite(measurements["DLC"])]
    gap=np.diff(stamp)
    assert max(gap)==98.5*3600
    quiet=(t>=stamp[np.argmax(gap)+1]) & (abs(measurements["DLC"])<30)
    panels=dict(large=abs(measurements["DLC"])>=30,late_quiet=quiet)
    overview={s:compare(t,measurements[s],v,extra=panels if s=="DLC" else None) for s,v in flow.items()}
    losses={}
    for case in FIELDS[1:]:
        rises=[]
        for unit,group in (("flow",overview),("stage",levels)):
            for station,sets in group.items():
                for label,row in sets.items():
                    if not row["supported"] or label not in BANDS:
                        continue
                    baseline=row["control"]
                    d=row[case]
                    ratio=d["rms"]/baseline["rms"]
                    direction=(d.get("wrong",0)-baseline.get("wrong",0))/row["n"]
                    if ratio>1.05 or direction>.05:
                        rises.append([unit,station,label,ratio,direction])
        losses[case]=rises
    return dict(budgets={k:budget(v,solutions["control"]) for k,v in solutions.items()},
                discharge=overview,levels=levels,losses=losses,source=receipt)
