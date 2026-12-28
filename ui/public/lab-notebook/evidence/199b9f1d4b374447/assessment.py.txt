"""Score confluence tests with identical support per panel."""
from collections import Counter
from pathlib import Path
import json
import numpy as np
import network as n

PANELS={"upper":("verona",("held","wilkins","colusa")),
        "tributaries":("verona",("held","wilkins","feather","all")),
        "relay":("verona",("held","wilkins","all","combined")),
        "local":("freeport",("held","raw","verona","american")),
        "full":("freeport",("held","raw","verona","american","all","combined"))}


def panel(rows,key):
    station,methods=PANELS[key]
    chosen=[]
    for row in rows:
        case=row["panels"].get(station)
        if case and all(k in case["pred"] for k in methods):
            chosen.append((row,case))
    out=dict(starts=len(rows),used=len(chosen),missing=len(rows)-len(chosen))
    if not chosen:
        return out
    h=np.concatenate([case["lead"] for _,case in chosen])
    q={k:np.concatenate([case["pred"][k] for _,case in chosen]) for k in methods}
    obs=np.concatenate([case["obs"] for _,case in chosen])
    issue=np.concatenate([np.full(len(case["lead"]),r["issue"]) for r,case in chosen])
    full=np.concatenate([np.full(len(case["lead"]),r["full"]) for r,case in chosen])
    masks=dict(all=h>0)
    if station=="verona":
        first=np.concatenate([case["lead"]*n.H<=r["lag"][n.W] for r,case in chosen])
        masks.update(first=first,first12=h<=12)
        if key in ("upper","relay"):
            moving=np.concatenate([case["lead"]*n.H<=r["lag"][n.W]+r["lag"][n.C] for r,case in chosen])
            masks.update(second=(~first)&moving,late=~moving)
        groups=n.rolling.BANDS
    else:
        groups=((1,1),(2,3),(4,6),(7,13))
    for a,b in groups:
        masks[f"{a}-{b}"]=(h>=a)&(h<=b)
    out["bands"]={prefix+k:n.rolling.summarize(q,obs,mask&sub,issue)
                  for k,mask in masks.items() for prefix,sub in (("",h>0),("full_",full))}
    out["negative"]={k:int((v<0).sum()) for k,v in q.items()}
    out["missing_steps"]={k:int((~np.isfinite(v)).sum()) for k,v in q.items()}
    return out


def period(key,raw,geometry):
    start,stop=n.BOUNDS[key]
    rows=[n.evaluate_start(raw[key],t,stop,geometry) for t in range(start+7*24*n.H,stop,6*n.H)
          if t+n.H<=stop]
    lags={}
    for k in (n.C,n.W,n.V,n.L,n.R,n.A):
        h=[float(r["lag"][k]/n.H) for r in rows if k in r["lag"]]
        if h:
            lags[k]=dict(n=len(h),low=min(h),high=max(h))
    extrap=Counter(k for r in rows for k in r["extrapolated"])
    flags={k:sum(k in r["lag"] for r in rows) for k in (n.C,n.W,n.V,n.L,n.R,n.A)}
    return dict(starts=len(rows),full=sum(r["full"] for r in rows),extrapolations=dict(extrap),
                delays=lags,available=flags,panels={label:panel(rows,label) for label in PANELS})


def evaluate():
    raw,geometry=n.inputs()
    reports={p:period(p,raw,geometry) for p in n.BOUNDS}
    files=[Path(__file__),Path(n.__file__),Path(n.signals.__file__),Path(n.rolling.__file__),
           Path(n.incoming.__file__),Path(n.transit.__file__),Path(n.transfer.__file__),
           Path(n.signals.model.__file__),Path(n.signals.model.__file__).parent/"causal.py",
           n.PLAN,n.SECTIONS,n.BUNDLE.with_suffix(".json"),n.WILKINS/"warmflow.json",
           n.signals.HERE/"arrivals.json"]
    return dict(periods=reports,sha256={p.name:n.digest(p) for p in files})


if __name__=="__main__":
    print(json.dumps(evaluate(),allow_nan=False,indent=2))
