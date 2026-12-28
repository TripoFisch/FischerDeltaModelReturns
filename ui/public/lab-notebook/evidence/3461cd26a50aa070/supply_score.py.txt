"""Registry of checks for treatments on the supply path from node 425."""
from pathlib import Path
import sys
import numpy as np
import json
from path_start import PRIOR,HERE

sys.path.insert(0,str(PRIOR))
from branch_score import sections,gradient,SITES,sha,from_conductance,summary,verify_run


def read(case,arm,t):
    p=HERE/("supply-"+case+"-"+arm+".npz")
    prior=PRIOR/("wetstart-"+case+"-double.json")
    ref=json.loads(prior.read_bytes())
    name=p.with_suffix(".json")
    r=json.loads(name.read_bytes())
    assert r["arm"]==arm and r["case"]==case and r["mode"]=="double"
    for k in ("origin","end","station","water","before","approach"):
        assert r[k]==ref[k]
    sources=ref["sources"].copy()
    sources.pop(prior.with_suffix(".npz").name)
    sources.update({f.name:sha(f)for f in (prior,p,HERE/"path_start.py")})
    assert sources==r["sources"]
    a=r["start"]
    budget=r["budget"]
    assert a["gauges"]==ref["start"]["gauges"] and a["second"]==ref["start"]["second"]
    assert a["received_checks"]==ref["start"]["received_checks"]
    scale=max(abs(budget["mass_start"]),abs(budget["mass_end"]),1.)
    assert abs(budget["unaccounted_over_mass"])<1e-6
    assert abs(a["added"]-a["independent"])<1.e-11*scale
    assert abs(a["added"]-sum(a["path_delta"].values())-ref["start"]["added"])<1.e-11*scale
    assert abs(budget["assimilated"]-a["added"])<1.e-11*scale
    with np.load(p,allow_pickle=False)as f:
        assert np.array_equal(t,f["t"])
        y=from_conductance(f["profiles"])
        assert y.shape==(len(t),12)and np.isfinite(y).all()
    return y,r,{f.name:sha(f)for f in (name,p)}


def evaluate():
    scores={}
    files={}
    prev=PRIOR/"branch_score.json"
    previous=json.loads(prev.read_bytes())["scores"]
    obs,_=sections.readings()
    for case in sections.CASES:
        t,h,values,d=sections.inputs(case)
        files.update(d)
        rec=json.loads((HERE.parent/("bay_marsh_20261227/november.json"if case=="nov19"
                              else "bay_seasons_20261227/nov02.json")).read_bytes())
        control=rec.get("control",rec)
        trials={}
        for m in (["usgs"]if case=="nov19"else[])+["reserve","double","short","long"]:
            if m in ("short","long"):
                y,r,d=read(case,m,t)
            else:
                r,y,d=verify_run(case,m,rec,control,t)
            files.update(d)
            trials[m]=r
            for i,site in enumerate(SITES):
                values[site][1][m]=y[:,i*6]
        for s in SITES:
            x=obs[s]
            sel=(x[:,0]<=rec["origin"])&(x[:,0]>rec["origin"]-25*3600)&(x[:,0]%3600==0)
            values[s][1]["mean"]=np.full(len(t),x[sel,1].mean())
        held={}
        for name in rec["held_out"]:
            rows=[r for r in control["rows"]if r["group"]=="held_out"and r["gauge"]==name]
            actual=[r["measured"]for r in rows]
            methods={"free":[r["free"]for r in rows]}
            for m,r in trials.items():
                x=r["held"][name]
                assert [v["actual"]for v in x]==actual
                assert [v["day"]for v in x]==[v["lead_day"]+1 for v in rows]
                methods[m]=[v["predicted"] for v in x]
            held[name]=summary(name,methods,actual)
        stations={s:sections.stats(t,h,*values[s][:2])for s in SITES}
        for s,rows in stations.items():
            for b,model in rows.items():
                for k,d in previous[case]["stations"][s][b].items():
                    if isinstance(d,dict):
                        for metric,value in d.items():
                            assert np.isclose(value,model[k][metric],atol=1e-6,rtol=1e-9)
                    else:
                        assert model[k]==d
        scores[case]=dict(stations=stations,contrast=gradient.contrasts(t,h,values),held=held,
                         added={m:v["start"]["added"]for m,v in trials.items()},
                         fraction={m:v["budget"]["unaccounted_over_mass"]for m,v in trials.items()})
    for path in (Path(__file__),HERE/"path_start.py",prev,PRIOR/"branch_score.py"):
        files[path.name]=sha(path)
    return dict(scores=scores,source=files)
