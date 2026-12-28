"""Common-clock station scores and independent checks of the replay receipts."""
from pathlib import Path
import json
import sys
import numpy as np
from initialize import HERE,FILES,SPEC,ROOT,SITES,from_conductance

BASE=HERE.parent/"bay_mallard_sections_20261228"
sys.path.insert(0,str(BASE))
import sections
import gradient
from sections import sha,H


def summary(site,series,truth):
    if not len(truth):
        return dict(n=0)
    return dict(n=len(truth),**{k:sections.score(np.array(truth),np.array(v))for k,v in series.items()})


def verify_run(case,mode,history,control,t):
    p=HERE/("wetstart-"+case+"-"+mode+".npz")
    m=json.loads(p.with_suffix(".json").read_bytes())
    assert m["mode"]==mode and m["case"]==case and m["origin"]==history["origin"]
    assert m["end"]==history["end"] and m["water"]==history["own_water_sha256"]
    assert m["before"]==control["pairing"]["branch_state_sha256"]
    check=m["budget"]
    assert abs(check["unaccounted_over_mass"])<1.e-6
    scale=max(1.,abs(check["mass_start"]),abs(check["mass_end"]))
    balance=check["mass_end"]-check["mass_start"]-check["in"]+check["out"]-m["start"]["added"]
    assert abs(balance-check["unaccounted"])<1.e-11*scale
    assert abs(m["start"]["added"]-m["start"]["independent"])<1.e-11*scale
    package=ROOT/"python/fdmr_plugins"
    archive=HERE.parent/("bay_marsh_20261227/november.json" if case=="nov19" else "bay_seasons_20261227/nov02.json")
    sources=[p,HERE/"solve.py",HERE/"initialize.py",SPEC,*FILES,archive,BASE/("branchsalt-"+case+".json"),
             HERE.parent/"assimilation/forecast_origin.py",package/"dsm2/qual_driver.py",
             *(package/"transport"/k for k in ["salt_restart.py","salt_approach.py","tidal_return.py"])]
    assert m["sources"]=={x.name:sha(x)for x in sources}
    with np.load(p,allow_pickle=False) as a:
        assert np.array_equal(a["t"],t)
        y=from_conductance(a["profiles"])
        assert y.shape==(len(t),12) and np.isfinite(y).all()
    return m,y,{f.name:sha(f)for f in [p,p.with_suffix(".json")]}


def evaluate():
    outputs={}
    hashes={}
    obs,_=sections.readings()
    for case in sections.CASES:
        t,h,values,src=sections.inputs(case)
        hashes.update(src)
        history=json.loads((HERE.parent/("bay_marsh_20261227/november.json" if case=="nov19"
                                        else "bay_seasons_20261227/nov02.json")).read_bytes())
        control=history.get("control",history)
        issue=history["origin"]
        trials={}
        for s in SITES:
            _,methods,_,_=values[s]
            a=obs[s]
            recent=a[(a[:,0]<=issue)&(a[:,0]>issue-25*H)&(a[:,0]%H==0)]
            assert len(recent)>=23 and issue-recent[-1,0]<=3*H
            methods["mean"]=np.full(len(t),recent[:,1].mean())
        for mode in (["usgs"] if case=="nov19" else [])+["reserve","double"]:
            meta,y,files=verify_run(case,mode,history,control,t)
            trials[mode]=meta
            hashes.update(files)
            for i,s in enumerate(SITES):
                values[s][1][mode]=y[:,6*i]
        neighbors={}
        for s in history["held_out"]:
            rows=[r for r in control["rows"]if r["group"]=="held_out" and r["gauge"]==s]
            y=[r["measured"] for r in rows]
            methods={"free":[r["free"]for r in rows],"analysis":[r["assimilated"]for r in rows]}
            for mode,m in trials.items():
                candidate=m["held"][s]
                assert [r["actual"]for r in candidate]==y
                assert [r["day"]for r in candidate]==[r["lead_day"]+1 for r in rows]
                methods[mode]=[r["predicted"] for r in candidate]
            neighbors[s]=summary(s,methods,y)
        scores={s:sections.stats(t,h,*values[s][:2])for s in SITES}
        outputs[case]=dict(stations=scores,contrast=gradient.contrasts(t,h,values),held=neighbors,
            applied={k:m["start"]for k,m in trials.items()},
            residual={k:m["budget"]["unaccounted_over_mass"]for k,m in trials.items()})
    for f in [Path(__file__),BASE/"gradient.py"]:
        hashes[f.name]=sha(f)
    return dict(scores=outputs,source=hashes)
