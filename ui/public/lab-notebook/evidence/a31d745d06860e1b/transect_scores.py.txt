"""Score the four replays on the original quarter-hour gauge records."""
from pathlib import Path
import hashlib
import json

import numpy as np

HERE=Path(__file__).resolve().parent
CASES=("sep03","oct03","nov02","nov19")
SITES=("ANH","JER","EMM","PCT","CSE")
BANDS={"all":(1,14),"early":(1,7),"late":(8,14),"1-2":(1,2),"3-5":(3,5),"6-10":(6,10),"11-14":(11,14)}


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load(name):
    meta=HERE/("transect-"+name+".json")
    info=json.loads(meta.read_bytes())
    path=meta.with_suffix(".npz")
    baseline=HERE.parent/("bay_marsh_20261227/november.json" if name=="nov19" else "bay_seasons_20261227/"+name+".json")
    stored=json.loads(baseline.read_bytes())
    ref=stored.get("control",stored)
    assert info["case"]==name and info["control"]==ref["prediction_sha256"]
    assert info["water"]==stored["own_water_sha256"]
    for p in [HERE/"transect.py",path,baseline,HERE.parent/"assimilation/forecast_origin.py"]:
        assert info["sha256"][p.name]==digest(p)
    for branch in ("analysis","free"):
        assert abs(ref[branch+"_mass_check"]["unaccounted_over_mass"])<1e-6
    with np.load(path,allow_pickle=False) as raw:
        data=dict(raw)
    assert np.array_equal(data["t"],np.arange(info["origin"]+900,info["end"]+1,900))
    return info,data,ref["rows"],digest(meta)


def supported(info,data,rows,site):
    a=data[site]
    raw=data[site+"_raw"]
    origin=info["origin"]
    days=(data["t"]-origin-1)//86400+1
    assert a.shape==(len(days),8) and np.isfinite(a[:,1:]).all()
    ref={r["lead_day"]+1:r for r in rows if r["gauge"]==info["stations"][site]["name"] and r["group"]=="held_out"}
    keep=np.zeros(len(days),dtype=bool)
    for j in range(1,15):
        selected=(j==days)&np.isfinite(a[:,0])
        assert (selected.sum()>=48)==(j in ref)
        if j not in ref:
            continue
        keep|=selected
        assert int(selected.sum())==ref[j]["samples"]
        for idx,k in enumerate(("measured","free","assimilated")):
            assert abs(a[selected,idx].mean()-ref[j][k])<1e-6
    x=raw[(raw[:,0]<=origin)&(raw[:,0]>=origin-21600)]
    held=float(x[-1,1]) if len(x) else None
    return days,keep,held


def metrics(d):
    return {"mae":float(abs(d).mean()),"rms":float(np.mean(d**2)**.5),"bias":float(d.mean())}


def components(days,error):
    bins=np.unique(days)
    mean=np.array([error[days==j].mean() for j in bins])
    daily=np.array([mean[j] for j in np.searchsorted(bins,days)])
    total=error@error
    residual=error-daily
    assert np.isclose(total,daily@daily+residual@residual,rtol=1.e-11)
    return dict(sample=metrics(error),daily=metrics(mean),within_day_rms=float(np.mean(residual**2)**.5),
                fraction_daily=float((daily@daily)/total) if total else None)


def distance(x,y):
    return np.maximum(0.,np.maximum(x.min(axis=1)-y,y-x.max(axis=1)))


def envelope(days,x):
    def group(a):
        # The station itself and the five additional same-channel samples.
        d=distance(a[:,2:],a[:,0])
        return dict(n=len(a),inside=int((d==0).sum()),outside_mae=float(d.mean()),
                    original_mae=float(np.abs(a[:,2]-a[:,0]).mean()),
                    mean_range=float(np.ptp(a[:,2:],axis=1).mean()))
    by_day=np.stack([x[days==j].mean(axis=0) for j in np.unique(days)])
    return dict(sample=group(x),daily=group(by_day))


def evaluate():
    scores={}
    for name in CASES:
        info,data,rows,receipt=load(name)
        sites={}
        for site in SITES:
            days,ok,held=supported(info,data,rows,site)
            detail={}
            for band,(lo,hi) in BANDS.items():
                m=ok&(days>=lo)&(days<=hi)
                if not m.any():
                    detail[band]=dict(n=0,days=0)
                    continue
                x=data[site][m]
                z=days[m]
                detail[band]=dict(n=len(x),days=len(np.unique(z)),
                    free=components(z,x[:,1]-x[:,0]),analysis=components(z,x[:,2]-x[:,0]),
                    hold=components(z,held-x[:,0]) if held is not None else None,
                    increment=metrics(x[:,2]-x[:,1]),envelope=envelope(z,x))
            sites[site]=dict(held=held,bands=detail)
        scores[name]=dict(sites=sites,receipt=receipt)
    return dict(events=scores,sha256=digest(Path(__file__)))


if __name__=="__main__":print(json.dumps(evaluate(),indent=2,allow_nan=False))
