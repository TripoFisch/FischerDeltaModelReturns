"""Run the prescribed six-hour issue grid at the inlet and independent interior sites."""
import json
from pathlib import Path
import tomllib
import numpy as np

import thermal_phase as fit
import sources
import stamps

HERE=sources.HERE


def sweep(interior):
    cfg=tomllib.loads(sources.CFG.read_text("utf8"))
    key="interior" if interior else "inputs"
    feeds=[dict(f,hold="mean_25h") for f in cfg["temp_checks"]] if interior else cfg["temperature"]["water"]
    path=HERE/("section-"+key+".npz")
    meta=json.loads(path.with_suffix(".json").read_bytes())
    assert meta["sha256"][path.name]==sources.digest(path)
    assert meta["sha256"][sources.CFG.name]==sources.digest(sources.CFG)
    assert len(feeds)==6
    with np.load(path,allow_pickle=False) as f:
        obs=dict(f)
    rows=[]
    missed=[]
    def summarize(pairs):
        sites={f["site"]:fit.summary([r for r in pairs if r["site"]==f["site"]]) for f in feeds}
        return dict(total=fit.summary(pairs),sites=sites)
    by={}
    for offset in ([0,6,12,18] if interior else [6,12,18]):
        items=[]
        for issue in range(meta["start"]+(168+offset)*3600,meta["end"]-86400+1,86400):
            for feed in feeds:
                r=fit.score(obs[feed["site"]],feed,issue,24)
                if r is not None:
                    items.append(r)
                else:
                    missed.append([feed["site"],issue])
        rows.extend(items)
        by[str((offset+12)%24)]=summarize(items)
    return dict(aggregate=summarize(rows),by_utc=by,missing=missed,rows=rows)


def evaluate():
    start=json.loads((HERE/"section-inputs.json").read_bytes())
    ref=json.loads((HERE/"section-interior.json").read_bytes())
    assert all(start[k]==ref[k] for k in ("start","end","store"))
    files=[Path(__file__),Path(fit.__file__),Path(fit.habitat.__file__),sources.CFG]
    for family in ["inputs","interior"]:
        files.extend(HERE/("section-"+family+ext) for ext in [".npz",".json"])
    return dict(other_clocks=sweep(False),interior=sweep(True),sha256={f.name:sources.digest(f) for f in files})


def coverage():
    raw=HERE/"section-receipts.json"
    receipt=json.loads(raw.read_bytes())
    meta=json.loads((HERE/"section-inputs.json").read_bytes())
    assert receipt["receipt"]==dict(database=meta["store"],code=sources.digest(Path(stamps.__file__)),config=sources.digest(sources.CFG))
    items=receipt["results"]
    assert [r["issue"] for r in items]==list(range(meta["start"]+168*3600,meta["end"]-86400+1,86400))
    out={}
    for i,key in enumerate(["time","receipt"]):
        def sites(r):
            return sum(v[i]["eligible"] for k,v in r["water"].items() if k in meta["fields"] and len(k)==3)
        def weather(r,n):
            return len(r["weather"])==4 and all(v[str(n)][i]==n for v in r["weather"].values())
        out[key]={"stations":[sites(r) for r in items],
                  "weather":{str(n):sum(weather(r,n) for r in items) for n in [24,72,168]},
                  "common":{str(n):sum(weather(r,n) and sites(r)>=4 for r in items) for n in [24,72,168]}}
    out["digest"]=sources.digest(raw)
    return out


if __name__=="__main__":
    print(json.dumps([evaluate(),coverage()],indent=2,allow_nan=False))
