"""Independently recompute the original matched Gridley cohorts, then add path sunlight."""
import csv
import datetime as dt
from pathlib import Path
import json
import tomllib

import numpy as np

from fdmr_plugins.river_routing import heat
import feather
from feather import DAY,DELAY,habitat
from history import digest

HERE=Path(__file__).resolve().parent
REGION=HERE.parents[2]/"regions/sf-bay-delta/region.toml"


def irradiance(times,lat,lon):
    midpoint=times[:,None]-(np.arange(9)+.5)*1800
    flux=heat.sunlight(midpoint.ravel(),lat,lon,0.,np.zeros(midpoint.size))
    return flux.reshape(midpoint.shape).mean(axis=1)


def slope(sun,change):
    x=sun-sun.mean()
    return max(0.,float((x@(change-change.mean()))/(x@x))) if x@x>0 else 0.


def evaluate():
    station=next(z for z in tomllib.loads(REGION.read_text("utf8"))["stations"] if z["site"]=="GRL" and z["reach"]=="feather")
    path=feather.SOURCE/"thermometers.csv"
    with path.open() as f:
        records=list(csv.DictReader(f))
    def series(site):
        return {int(r["time"]):float(r["temperature"]) for r in records if r["site"]==site}
    obs=series("GRL")
    upstream=series("FTA")
    residual={t:v-upstream[t-DELAY] for t,v in obs.items() if t-DELAY in upstream}
    times=np.array(sorted(residual))
    index={t:i for i,t in enumerate(times)}
    extra=np.array([residual[t] for t in times])
    incoming=irradiance(times,station["lat"],station["lon"])
    ref=HERE/"feather.json"
    source=json.loads(ref.read_bytes())
    assert source["sha256"][path.name]==digest(path)
    beta=[]
    leads=np.array([3600,7200,10800,14400,16200])
    by={t:[] for t in leads}
    for i,issue in enumerate(times):
        if issue%1800 or issue-DAY not in residual:
            continue
        sl=slice(np.searchsorted(times,issue-7*DAY,side="right"),i+1)
        past=(times[sl]-issue)/3600
        if past[0]>-144 or len(set(np.ceil(past)))<126:
            continue
        coef=slope(incoming[sl],extra[sl])
        beta.append(coef)
        harmonic=feather.duration.daily(past,extra[sl],leads/3600.)
        for lead,change in zip(leads,harmonic,strict=True):
            target=issue+lead
            assert target-DELAY<=issue
            if target not in index or target-DAY not in index:
                continue
            u=upstream[target-DELAY]
            carry=u+residual[issue]
            predicted=carry+coef*(incoming[index[target]]-incoming[i])
            old=carry+residual[target-DAY]-residual[issue-DAY]
            by[lead].append([target,obs[target],obs[issue],carry,old,u+change,predicted])
    results={}
    cutoff=dt.datetime(2026,11,17,tzinfo=dt.UTC).timestamp()
    for lead,samples in by.items():
        a=np.asarray(samples)
        t=a[:,0]
        daytime=(((t//3600-8)%24)>=8)&(((t//3600-8)%24)<20)
        k=str(lead/3600)
        scores=results[k]={}
        for z,keep in (("all",t>0),("first",t<cutoff),("second",t>=cutoff),("day",daytime),("night",~daytime)):
            b=a[keep]
            old=feather.assess(b)
            prev=source["scores"][k][z]
            assert old["n"]==prev["n"]
            for field in feather.COLUMNS:
                assert all(abs(v-prev[field][u])<1.e-8 for u,v in old[field].items())
            scores[z]=dict(old,sun=habitat.score(b[:,6],b[:,1]))
    files=[path,REGION,Path(__file__),Path(heat.__file__),Path(feather.__file__),ref]
    return dict(scores=results,n=len(beta),zero=beta.count(0.),quartiles=np.quantile(beta,[.25,.5,.75]).tolist(),
                sha256={p.name:digest(p) for p in files})


if __name__=="__main__":print(json.dumps(evaluate(),indent=2,allow_nan=False))
