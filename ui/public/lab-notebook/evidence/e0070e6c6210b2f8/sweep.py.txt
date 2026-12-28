"""Evaluate the previously frozen one-day temperature law without changing controls."""
import json
from pathlib import Path
import sys
import tomllib

import numpy as np
import history

HERE=history.HERE
sys.path.insert(0,str(HERE.parent/"bay_section_20261227"))
import thermal_phase as phase
import habitat


def inputs():
    cfg=tomllib.loads(history.CFG.read_text("utf8"))
    sets={"rivers":cfg["temperature"]["water"],"interior":[dict(f,hold="mean_25h") for f in cfg["temp_checks"]]}
    receipts={}
    for name in history.CASES:
        ep=HERE/("thermo-"+name+".npz")
        receipt=ep.with_suffix(".json")
        meta=json.loads(receipt.read_bytes())
        old=HERE.parent/"bay_seasons_20261227"/(name+".json")
        controls=json.loads(old.read_bytes())
        paths=[Path(history.__file__),history.CFG,old,ep]
        assert meta["sha256"]=={p.name:history.digest(p) for p in paths}
        assert controls["observation_store_sha256"]==meta["store"]
        assert all(controls[k]==meta[k] for k in ("origin","end"))
        assert meta["start"]==meta["origin"]-168*3600
        with np.load(ep,allow_pickle=False) as f:
            data=dict(f)
        assert meta["counts"]=={k:len(v) for k,v in data.items()}
        for arr in data.values():
            times=arr[:,0]
            assert arr.shape[1]==3 and np.isfinite(arr).all()
            assert np.all(np.diff(times)>0) and np.all((times>meta["start"])&(times<=meta["end"]))
        receipts[name]=(meta,data,receipt)
    return sets,receipts


def available(a,issue,strict):
    if strict:
        # Apply write times only to training. Verification readings may arrive later.
        a=a[((a[:,2]>0)&(a[:,2]<=issue))|(a[:,0]>issue)]
    return a[:,:2]


def results(rows,sites,origins):
    times=sorted({(v//3600)%24 for v in origins})
    by_site={k:phase.summary([r for r in rows if r["site"]==k]) for k in sites}
    by_clock={str(k):phase.summary([r for r in rows if (r["issue"]//3600)%24==k]) for k in times}
    return dict(all=phase.summary(rows),sites=by_site,clocks=by_clock)


def report(feeds,cases,strict):
    sites=[f["site"] for f in feeds]
    assert len(set(sites))==6
    events={}
    supported=[]
    start_times=[]
    for name,(meta,obs,_) in cases.items():
        trials=range(meta["origin"],meta["end"]-86400+1,6*3600)
        assert len(trials)==53
        rows=[]
        misses=[]
        for t in trials:
            for f in feeds:
                raw=available(obs[f["site"]],t,strict)
                case=phase.score(raw,f,t,24)
                if case is not None:
                    rows.append(case)
                else:
                    misses.append([t,f["site"]])
        event=results(rows,sites,trials)
        assert len(rows)+len(misses)==len(trials)*6
        qualified=sum(z["starts"]>=8 for z in event["sites"].values())>=4
        event.update(qualified=qualified,missing=misses,rows=rows)
        events[name]=event
        if qualified:
            supported.extend(rows)
            start_times.extend(trials)
    total=results(supported,sites,start_times)
    gate=sum(e["qualified"] for e in events.values())>=2
    violations=[]
    if gate:
        for site,s in {**total["sites"],**{k:e["all"] for k,e in events.items() if e["qualified"]}}.items():
            if s["starts"] and s["trial"]["mae"]>1.05*s["last"]["mae"]:
                violations.append(site)
        group=total["all"]
        gate=not violations and all(group["trial"][m]<group[k][m] for m in ["mae","rms"] for k in ["control","last"])
    return dict(supported=total,cases=events,passes=gate,losses=violations)


def evaluate():
    selected,observed=inputs()
    out={}
    for strict,key in [(False,"time"),(True,"receipt")]:
        out[key]={name:report(cfg,observed,strict) for name,cfg in selected.items()}
    files=[Path(__file__),Path(phase.__file__),Path(habitat.__file__),Path(habitat.delta.__file__),
           Path(history.__file__),history.CFG,*[p for _,_,p in observed.values()]]
    out["sha256"]={p.name:history.digest(p) for p in files}
    return out


if __name__=="__main__":print(json.dumps(evaluate(),allow_nan=False,indent=2))
