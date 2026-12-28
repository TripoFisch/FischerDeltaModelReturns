"""Test whether retaining the latest water temperature removes avoidable lag."""
from pathlib import Path
import json
import tomllib

import numpy as np

import habitat
import sources

H=3600
HERE=sources.HERE


def adjusted(h,x,target):
    assert np.all(h<=0) and np.all(target>0) and np.all(np.diff(h)>0)
    def cycle(v):
        return habitat.waves(v,[12.4206,24.])
    m=np.column_stack((np.ones(len(h)),h/168.,cycle(h)))
    w,_,rank,_=np.linalg.lstsq(m,x,rcond=None)
    assert rank==6
    return x[-1]+(cycle(target)-cycle(h[-1:]))@w[2:]


def score(raw,feed,origin,lead):
    a=raw[(raw[:,0]>origin-168*H)&(raw[:,0]<=origin)]
    b=raw[(raw[:,0]>origin)&(raw[:,0]<=origin+lead*H)]
    t=(a[:,0]-origin)/H
    u=(b[:,0]-origin)/H
    if len(set(np.ceil(t)))<.75*168 or len(set(np.ceil(u)))<.75*lead or t[-1]<-2:
        return None
    x=a[:,1]
    k=(feed["source"],feed["site"],feed["parameter"])
    mean=habitat.input_mean(feed,{k:a},origin)
    pred=[np.full(len(u),mean),np.full(len(u),x[-1]),adjusted(t,x,u)]
    out={label:habitat.score(p,b[:,1]) for label,p in zip(habitat.NAMES,pred,strict=True)}
    out.update(n=len(b),issue=origin,site=feed["site"])
    return out


def summary(rows):
    s={"starts":len(rows),"observations":sum(r["n"] for r in rows)}
    if rows:
        for key in habitat.NAMES:
            s[key]=dict(mae=float(np.mean([r[key]["mae"] for r in rows])),
                        rms=float(np.mean([r[key]["rms"]**2 for r in rows])**.5),
                        bias=float(np.mean([r[key]["bias"] for r in rows])))
    return s


def evaluate():
    cfg=tomllib.loads(sources.CFG.read_text("utf8"))["temperature"]["water"]
    path=HERE/"section-inputs.npz"
    source=HERE/"section-inputs.json"
    meta=json.loads(source.read_bytes())
    assert meta["sha256"][path.name]==sources.digest(path)
    with np.load(path,allow_pickle=False) as f:
        obs=dict(f)
    results={}
    for lead in (24,48,72,120,332):
        rows=[]
        attempts=[]
        for origin in range(meta["start"]+168*H,meta["end"]-lead*H+1,24*H):
            for f in cfg:
                r=score(obs[f["site"]],f,origin,lead)
                if r is None:
                    attempts.append([origin,f["site"]])
                else:
                    rows.append(r)
        sites={f["site"]:summary([r for r in rows if r["site"]==f["site"]]) for f in cfg}
        results[str(lead)]=dict(all=summary(rows),sites=sites,missing=attempts,rows=rows)
    files=[Path(__file__),Path(habitat.__file__),path,source,sources.CFG,Path(habitat.delta.__file__)]
    return dict(leads=results,sha256={p.name:sources.digest(p) for p in files})


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
