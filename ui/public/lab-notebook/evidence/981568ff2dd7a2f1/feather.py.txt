"""Estimate Gridley heating from past daily cycles of observed reach differences."""
import csv
import datetime as dt
import json
from pathlib import Path
import numpy as np

import duration
from duration import habitat
from history import digest

SOURCE=Path(__file__).resolve().parent.parent/"bay_seasons_20261227"
DAY=86400
DELAY=16200
COLUMNS=("last","carried","previous","solar")


def assess(a):
    return dict(n=len(a),**{name:habitat.score(a[:,j],a[:,1]) for j,name in enumerate(COLUMNS,2)})


def evaluate():
    path=SOURCE/"thermometers.csv"
    assert digest(path)==json.loads((SOURCE/"diurnal.json").read_bytes())["sha256"][path.name]
    series={"FTA":{},"GRL":{},"FOW":{}}
    with path.open() as data:
        for r in csv.DictReader(data):
            assert r["unit"]=="degC"
            t=int(r["time"])
            assert t not in series[r["site"]]
            series[r["site"]][t]=float(r["temperature"])
    obs=series["GRL"]
    release=series["FTA"]
    x={t:obs[t]-release[t-DELAY] for t in obs if t-DELAY in release}
    ticks=np.array(sorted(x))
    excess=np.array([x[t] for t in ticks])
    leads=[3600,7200,10800,14400,16200]
    rows={d:[] for d in leads}
    for issue in ticks:
        if issue%1800 or issue-DAY not in x:
            continue
        in_history=(ticks<=issue)&(ticks>issue-7*DAY)
        h=(ticks[in_history]-issue)/3600
        if len(set(np.ceil(h)))<126 or h[0]>-144:
            continue
        projection=duration.daily(h,excess[in_history],np.array(leads)/3600)
        for d,estimate in zip(leads,projection,strict=True):
            target=issue+d
            assert target-DELAY<=issue and target-DAY<=issue
            if target not in obs or target-DAY not in x or target-DELAY not in release:
                continue
            last=obs[issue]
            carried=last+release[target-DELAY]-release[issue-DELAY]
            previous=carried+x[target-DAY]-x[issue-DAY]
            rows[d].append([target,obs[target],last,carried,previous,release[target-DELAY]+estimate])
    cutoff=int(dt.datetime(2026,11,17,tzinfo=dt.UTC).timestamp())
    scores={}
    for d,samples in rows.items():
        a=np.asarray(samples)
        t=a[:,0]
        hour=(t//3600-8)%24
        light=(hour>=8)&(hour<20)
        scores[str(d/3600)]={k:assess(a[keep]) for k,keep in (
            ("all",t>0),("first",t<cutoff),("second",t>=cutoff),("day",light),("night",~light))}
    paths=[Path(__file__),path,SOURCE/"diurnal.json",Path(duration.__file__),Path(habitat.__file__)]
    return dict(scores=scores,sha256={p.name:digest(p) for p in paths})


if __name__=="__main__":print(json.dumps(evaluate(),indent=2,allow_nan=False))
