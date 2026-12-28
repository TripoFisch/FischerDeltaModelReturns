"""Compare unchanged and bend-loss water on common gauge clocks."""
import json
from pathlib import Path
import sys
import numpy as np

import bends

HERE=bends.HERE
BASE=HERE.parent
sys.path[:0]=[str(BASE/"bay_slough_energy_20261227"),str(BASE/"bay_gate_wave_20261227")]
from bridge import resolve
import opening
from opening import SITES, BANDS, compare, observed, hydro, sha

FIELDS=("control",*bends.MODES)


def inputs():
    t,saved,sol,prior,obs,quarter,receipt=opening.inputs()
    issue=int(t[0]-900)
    ctrl=sol["control"]
    post=ctrl["t"]>=issue
    solutions={"control":dict(ids=ctrl["ids"],q=ctrl["q"][post],z=ctrl["z"][post])}
    sel=quarter[post]
    assert np.array_equal(ctrl["t"][post][sel],t)
    budgets={}
    source=[Path(__file__),HERE/"solve.py",Path(bends.__file__),bends.LINES,HERE/"lines.py",
            BASE/"bay_slough_energy_20261227/heads.npz",BASE/"bay_gate_wave_20261227/opening-control.npz",
            BASE/"assimilation/forecast_origin.py",BASE.parents[1]/"python/fdmr_plugins/dsm2/network.py",
            BASE/"bay_november_20261227/capture.py"]
    assert json.loads(bends.LINES.read_bytes())["archive"]==json.loads(
        (BASE/"bay_marsh_20261227/extract.json").read_bytes())["sha256"]["amber24/extract.zip"]
    lines=json.loads(bends.LINES.read_bytes())["channels"]
    for mode in bends.MODES:
        p=HERE/("curves-"+mode+".npz")
        report=json.loads(p.with_suffix(".json").read_bytes())
        assert report["mode"]==mode and report["origin"]==issue and report["last"]==t[-1]
        assert report["hashes"]=={a.name:sha(a)for a in [*source[1:],p]}
        for c,details in report["changes"].items():
            if "skipped" in details:
                assert not details["enabled"]
                continue
            shape=bends.measured(lines[c],5 if mode.endswith("5") else 10)
            assert np.isclose(shape["loss"],details["loss"],rtol=1e-10)
            drag=2*9.80665*details["length"]*(details["computed"]**2-details["n"]**2)
            assert np.isclose(drag,details["loss"]*details["radius"]**(4/3),atol=1e-9)
            assert details["enabled"]==((int(c)>=388 or mode.startswith("slough"))and details["computed"]>details["n"])
        with np.load(p,allow_pickle=False) as f:
            v={k:(a.astype(float) if a.dtype.kind=="f" else a)for k,a in f.items()}
        assert np.array_equal(v["t"],ctrl["t"][post])
        v["origin"]=issue
        assert v["v"].min()>0 and np.isfinite(v["z"]).all() and np.isfinite(v["q"]).all()
        branch=hydro.storage(v,False)["unclosed"]
        _,parts=resolve(v,False)
        bridge=hydro.stat(parts["residual"])
        budgets[mode]=dict(local=branch,inner=bridge,minimum=report["minimum"],
                           closed=all(s["rms"]<.01 and s["peak"]<1 for s in (branch,bridge)))
        solutions[mode]=v
        for a in [p,p.with_suffix(".json")]:
            receipt[a.relative_to(BASE.parents[1]).as_posix()]=sha(a)
    for a in [*source,BASE/"bay_slough_energy_20261227/bridge.py",Path(opening.__file__)]:
        receipt[a.relative_to(BASE.parents[1]).as_posix()]=sha(a)
    return t,saved,solutions,prior,obs,sel,receipt,budgets


def evaluate():
    t,saved,solutions,prior,obs,sel,receipt,budgets=inputs()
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
                    if not row["supported"] or label not in ("all","1-2","3-5","6-10","11-14"):
                        continue
                    baseline=row["control"]
                    d=row[case]
                    ratio=d["rms"]/baseline["rms"]
                    direction=(d.get("wrong",0)-baseline.get("wrong",0))/row["n"]
                    if ratio>1.05 or direction>.05:
                        rises.append([unit,station,label,ratio,direction])
        losses[case]=rises
    return dict(budgets=budgets,
                discharge=overview,levels=levels,losses=losses,source=receipt)
