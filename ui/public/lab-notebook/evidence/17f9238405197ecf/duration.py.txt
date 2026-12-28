"""Frozen-issue fortnight and first-day tide ablation on the recovered temperature series."""
import json
from pathlib import Path
import numpy as np

import recovered
import sweep
from sweep import phase, habitat

H=3600
HERE=sweep.HERE


def daily(h,x,v):
    """Daily-only change from the latest thermometer observation."""
    assert h[-1]<=0 and np.min(v)>0
    def solar(hours):
        return habitat.waves(hours,[24.])
    a=np.column_stack((np.ones(len(h)),h/168.,solar(h)))
    coef,_,rank,_=np.linalg.lstsq(a,x,rcond=None)
    assert rank==4
    return x[-1]+(solar(v)-solar(h[-1:]))@coef[2:]


def summarize(rows,methods):
    report={"starts":len(rows),"n":sum(r["n"] for r in rows)}
    if not rows:
        return report
    for k in methods:
        report[k]=dict(mae=float(np.mean([x[k]["mae"] for x in rows])),
                       rms=float(np.mean([x[k]["rms"]**2 for x in rows])**.5),
                       bias=float(np.mean([x[k]["bias"] for x in rows])))
    return report


def groups(rows,sites,methods):
    def key(field,value):
        return summarize([r for r in rows if r[field]==value],methods)
    return dict(all=summarize(rows,methods),
                cases={q:key("event",q) for q in sweep.history.CASES},
                sites={k:key("site",k) for k in sites})


def evaluate():
    selected,events=recovered.inputs()
    base=HERE/"recovered.json"
    old=json.loads(base.read_bytes())
    files=[Path(__file__),Path(phase.__file__),Path(habitat.__file__),base,Path(recovered.__file__)]
    out={}
    for area,feeds in selected.items():
        cfg={f["site"]:f for f in feeds}
        daily_rows={j:[] for j in range(1,15)}
        tide_rows=[]
        for name,(meta,obs,_) in events.items():
            # Each daily number uses a single issue for that event, without restarting.
            for site,feed in cfg.items():
                a=obs[site]
                origin=meta["origin"]
                fit=a[a[:,0]<=origin,:2]
                h=(fit[:,0]-origin)/H
                if len(set(np.ceil(h)))<126 or h[-1]<-2:
                    continue
                mean=habitat.input_mean(feed,{(feed["source"],site,feed["parameter"]):fit},origin)
                later=a[a[:,0]>origin,:2]
                at=(later[:,0]-origin)/H
                pred=phase.adjusted(h,fit[:,1],at)
                for j in daily_rows:
                    keep=(at>24*(j-1))&(at<=j*24)
                    if len(set(np.ceil(at[keep])))<18:
                        continue
                    y=later[keep,1]
                    row=dict(site=site,n=len(y),event=name,day=j,trial=habitat.score(pred[keep],y),
                             control=habitat.score(mean,y),last=habitat.score(fit[-1,1],y))
                    daily_rows[j].append(row)
            # To isolate M2 removal, reuse exactly the original eligible rolling first-day pairs.
            for r in old["time"][area]["cases"][name]["rows"]:
                site=r["site"]
                a=obs[site]
                h=(a[:,0]-r["issue"])/H
                before=(h>-168)&(h<=0)
                after=(h>0)&(h<=24)
                assert int(after.sum())==r["n"]
                history=h[before],a[before,1],h[after]
                trial=habitat.score(phase.adjusted(*history),a[after,1])
                assert all(abs(trial[k]-r["trial"][k])<1.e-7 for k in trial)
                solar=habitat.score(daily(*history),a[after,1])
                tide_rows.append(dict(r,solar=solar,event=name))
        results={}
        for day,rows in daily_rows.items():
            case=groups(rows,cfg,habitat.NAMES)
            y=case["all"]
            enough=sum(v["starts"]>=4 for v in case["cases"].values())>=2
            better=enough and all(y["trial"][m]<y[k][m] for m in ("mae","rms") for k in ("control","last"))
            case.update(qualified=enough,better=better)
            results[str(day)]=case
        late=[r for j,v in daily_rows.items() if j>7 for r in v]
        out[area]=dict(days=results,late=groups(late,cfg,habitat.NAMES),
                       lunar=groups(tide_rows,cfg,(*habitat.NAMES,"solar")))
    out["sha256"]={p.name:recovered.recover.digest(p) for p in files}
    return out


if __name__=="__main__":print(json.dumps(evaluate(),indent=2,allow_nan=False))
