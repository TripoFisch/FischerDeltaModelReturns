"""Blind-clock input tests at the bridge and all six configured temperature boundaries."""
from pathlib import Path
from types import SimpleNamespace
import json
import tomllib
import numpy as np

import section
import sources
from fdmr_runner import delta
from fdmr_runner import forecast

HERE=sources.HERE
HOUR=3600
GROUPS={"all":(0,332),"1-2":(0,48),"3-5":(48,120),"6-10":(120,240),"11-14":(240,332)}
NAMES=("control","last","trial")


class Prior:
    """An in-memory read-only gauge store that cannot supply a later measurement."""
    def __init__(self, readings, origin):
        self.readings=readings
        self.origin=origin
        for a in readings.values():
            assert np.all((origin-7*86400<a[:,0])&(a[:,0]<=origin))

    def values(self, source, site, parameter, start, end, present):
        assert present and end<=self.origin+1
        return [SimpleNamespace(t=int(t),value=float(v))
                for t,v in self.readings[source,site,parameter] if start<=t<end]


def input_mean(f, prior, origin, ssc=False):
    store=Prior(prior,origin)
    # Ask the actual input assembler for a continuation over the full 332 hours.
    args=(store,f,origin-167*HOUR,499*4+1,origin)
    series,how=delta.ssc_series(*args) if ssc else delta.carried_on(*args,use_river_forecasts=False)
    assert how.startswith("held at its 25 h mean") and len(set(series[-332*4:]))==1
    return float(series[-1])


def waves(h, periods):
    x=2*np.pi*h[:,None]/np.array(periods)
    return np.column_stack((np.cos(x),np.sin(x)))


def predict(h, x, target, field, mean):
    assert np.all(h<=0) and np.all(target>0) and np.all(np.diff(h)>0)
    if field=="contrast":
        return section.contrast(h,x,target,"section-tide")
    # Remove the slow component for fit only, never carry its slope into the forecast.
    periods=[12.4206,23.9345,6.2103] if field=="suspended_sediment" else [12.4206,24.]
    mat=np.column_stack((np.ones(len(h)),h/168.,waves(h,periods)))
    coef,_,rank,_=np.linalg.lstsq(mat,x,rcond=None)
    assert rank==mat.shape[1]
    return np.clip(mean+waves(target,periods)@coef[2:],x.min(),x.max())


def score(pred, truth):
    err=pred-truth
    return {"mae":float(np.mean(abs(err))),"rms":float(np.mean(err**2)**.5),"bias":float(np.mean(err))}


def assess(t, y, field, baseline=None):
    assert np.isfinite(y).all() and np.all(np.diff(t)>0)
    past=t<=0
    h,x=t[past],y[past]
    future=t[~past]
    assert h[0]>-168 and h[-1]>=-2 and future[-1]<=332
    if field=="contrast":
        baseline=float(x.mean())
    elif baseline is None:
        baseline=float(x[h>h[-1]-25].mean())
    trial=predict(h,x,future,field,baseline)
    pred=[np.full(len(future),baseline),np.full(len(future),x[-1]),trial]
    # The observed targets enter only here.
    truth=y[~past]
    out={"training":len(x),"prior_age":-float(h[-1]),"last":float(x[-1]),"control":baseline,"scores":{}}
    for key,(a,b) in GROUPS.items():
        take=(future>a)&(future<=b)
        if not take.any():
            out["scores"][key]={"n":0}
            continue
        item={"n":int(take.sum()),"measured_mean":float(truth[take].mean())}
        for name,v in zip(NAMES,pred,strict=True):
            item[name]=score(v[take],truth[take])
        out["scores"][key]=item
    return out


def equal_sites(items):
    report={}
    for name in GROUPS:
        sites=[row["scores"][name] for row in items.values() if "scores" in row and row["scores"][name]["n"]]
        row={"sites":len(sites),"observations":sum(r["n"] for r in sites)}
        if sites:
            for k in NAMES:
                row[k]={metric:float(np.mean([s[k][metric] for s in sites])) for metric in ["mae","bias"]}
                row[k]["rms"]=float(np.sqrt(np.mean([s[k]["rms"]**2 for s in sites])))
        report[name]=row
    return report


def evaluate():
    cfg=tomllib.loads(sources.CFG.read_text("utf8"))
    receipt=HERE/"section-inputs.json"
    data=HERE/"section-inputs.npz"
    summary=json.loads(receipt.read_bytes())
    paths=[sources.CFG,Path(sources.__file__),sources.FLOOD/"mrz-depth.json",data]
    assert {f.name:sources.digest(f) for f in paths}==summary["sha256"]
    files=[*paths,receipt,Path(__file__),Path(section.__file__),section.BRIDGE,
           Path(delta.__file__),Path(forecast.__file__)]
    reference=json.loads(paths[2].read_bytes())
    assert all(summary[k]==reference[k] for k in ("start","end","store"))
    origin=summary["start"]+7*86400
    assert origin+332*HOUR==summary["end"]
    with np.load(data,allow_pickle=False) as source:
        obs=dict(source)
    with np.load(section.BRIDGE,allow_pickle=False) as bridge:
        cond=dict(bridge)
    out={}
    for field in ("contrast","suspended_sediment","water_temperature"):
        obs_pair=cond if field=="contrast" else {k:obs[field+"_"+k] for k in ("upper","lower")}
        a,b=obs_pair["upper"],obs_pair["lower"]
        ticks,i,j=np.intersect1d(a[:,0],b[:,0],return_indices=True)
        assert len(dict(a))==len(a) and len(dict(b))==len(b) and np.all(ticks%900==0)
        t=(ticks-origin)/HOUR
        assert np.sum(t<=0)>=.9*168*4 and np.sum(t>0)>=.9*332*4
        hi,lo=a[i,1],b[j,1]
        if field=="contrast":
            out[field]=assess(t,lo-hi,field)
            continue
        mean=None
        if field=="suspended_sediment":
            feed=next(f for f in cfg["sediment"]["water"] if f["name"]=="sea")
            assert feed["site"]=="11455780" and feed["parameter"]==field+"_upper" and feed["mean_with"]==field+"_lower"
            entries={("usgs","11455780",field+"_"+k):v[v[:,0]<=origin] for k,v in obs_pair.items()}
            mean=input_mean(feed,entries,origin,True)
            assert np.isclose(mean,.5*(hi+lo)[(t<=0)&(t>-25)].mean())
        out[field]=dict(average=assess(t,(hi+lo)*.5,field,mean),
                        upper=assess(t,hi,field),lower=assess(t,lo,field))
    results={}
    for f in cfg["temperature"]["water"]:
        site=f["site"]
        if site not in obs:
            results[site]={"missing":summary["fields"][site]}
            continue
        raw=obs[site]
        t=(raw[:,0]-origin)/HOUR
        training=raw[t<=0]
        before=len(set(np.ceil(t[t<=0])))
        after=len(set(np.ceil(t[t>0])))
        counts={"prior_hours":before,"later_hours":after}
        if before<.75*168 or after<.75*332 or t[t<=0][-1]<-2:
            results[site]={**counts,"reason":"support"}
            continue
        key=(f["source"],site,f["parameter"])
        mean=input_mean(f,{key:training},origin)
        results[site]={**counts,**assess(t,raw[:,1],"water_temperature",mean)}
    return dict(out,stations=results,network=equal_sites(results),
                sha256={f.name:sources.digest(f) for f in files})


if __name__=="__main__":
    print(json.dumps(evaluate(),allow_nan=False,indent=2))
