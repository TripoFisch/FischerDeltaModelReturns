"""Continuous opening tests reuse the original wave budgets and clock."""
from pathlib import Path
import sys
import json
import numpy as np

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
sys.path.insert(0,str(BASE/"bay_gate_wave_20261227"))
import opening
from opening import SITES, BANDS, budget, compare, observed, gate, hydro, hm, sha

FIELDS=("control","brief","continuous","expire")


def inputs():
    t,saved,solutions,prior,obs,sel,receipt=opening.inputs()
    del solutions["held"]
    info,a,settings,_,_=gate.sources()
    issue=info["origin"]
    high=a[(a[:,0]<=issue)&(abs(a[:,1])>=info["rule"]["open_above"]),0]
    last=int(high[-1])
    assert high[-1]-high[-2]<=8*3600 and issue-last<8*3600
    for key in ("continuous","expire"):
        p=HERE/("inertia-"+key+".npz")
        report=json.loads(p.with_suffix(".json").read_bytes())
        sources=[HERE/"solve.py",Path(gate.__file__),gate.FILE,p,hydro.WATER,
                 BASE/"bay_fork_water_20261227/forkcase-original.npz",
                 BASE.parents[1]/"python/fdmr_plugins/dsm2/operate.py",BASE/"assimilation/forecast_origin.py"]
        assert report["digest"]=={z.name:sha(z) for z in sources}
        assert report["last"]==last and report["issue"]==issue and report["end"]==t[-1]
        receipt.update({z.relative_to(BASE.parents[1]).as_posix():sha(z)
                        for z in [*sources,p.with_suffix(".json"),Path(__file__)]})
        with np.load(p,allow_pickle=False) as f:
            v={name:(x.astype(float) if x.dtype.kind=="f" else x) for name,x in f.items()}
        control=solutions["control"]
        for k in ("t","ids","position_t","xnodes"):
            assert np.array_equal(v[k],control[k])
        end=(issue if key=="continuous" else last)+8*3600
        expected=settings[:,1].copy()
        expected[(settings[:,0]>last)&(settings[:,0]<=end)]=info["rule"]["open"]
        assert np.array_equal(v["position"],expected) and report["cutoff"]==end
        assert np.isfinite(v["z"]).all() and v["v"].min()>0
        for k in ("q","v","z","step"):
            start=v["t"]<=last
            assert np.array_equal(v[k][start],control[k][start])
        v["origin"]=issue
        solutions[key]=v
    return t,saved,solutions,prior,obs,sel,receipt


def timing(data):
    control=data["control"]
    revised={}
    for key,v in data.items():
        qdiff=np.any(v["q"]!=control["q"],axis=(1,2))
        different=v["position"]!=control["position"]
        if qdiff.any():
            revised[key]=dict(position_s=int(v["position_t"][different][0]-v["origin"]),
                             last_position_s=int(v["position_t"][different][-1]-v["origin"]),
                             first_flow_s=int(v["t"][qdiff][0]-v["origin"]))
    return revised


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
    for case in FIELDS[2:]:
        for parent in FIELDS[:2]:
            rises=[]
            for unit,group in (("flow",overview),("stage",levels)):
                for station,sets in group.items():
                    for label,row in sets.items():
                        if not row["supported"] or label not in BANDS:
                            continue
                        baseline=row[parent]
                        d=row[case]
                        ratio=d["rms"]/baseline["rms"]
                        direction=(d.get("wrong",0)-baseline.get("wrong",0))/row["n"]
                        if ratio>1.05 or direction>.05:
                            rises.append([unit,station,label,ratio,direction])
            losses[case+" vs "+parent]=rises
    return dict(timing=timing(solutions),budgets={k:budget(v,solutions["control"]) for k,v in solutions.items()},
                discharge=overview,levels=levels,losses=losses,source=receipt)
