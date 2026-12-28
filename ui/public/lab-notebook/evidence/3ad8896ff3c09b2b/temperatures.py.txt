"""Observed temperature changes travelling down the Feather. No fitted delay."""
import csv
import datetime as dt
import hashlib
import json
from pathlib import Path

import numpy as np

HERE=Path(__file__).resolve().parent
PERIOD=1800


def summary(x):
    if not len(x):
        return {"n":0}
    return {"n":len(x),"mean":float(x.mean()),"rms":float(np.mean(x*x)**0.5),
            "min":float(x.min()),"max":float(x.max())}


def evaluate():
    path=HERE/"thermometers.csv"
    data={k:{} for k in ("FTA","FOW","GRL")}
    with path.open() as f:
        for r in csv.DictReader(f):
            t=int(r["time"])
            x=float(r["temperature"])
            assert r["unit"]=="degC" and np.isfinite(x) and t not in data[r["site"]]
            data[r["site"]][t]=x
    result={"sha256":{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                      [path,HERE/"temperature_source.py",Path(__file__)]}}
    # Fixed clock split: 08–20 PST in November (16 UTC through 04 UTC).
    def daytime(t):
        return 8 <= (t//3600-8)%24 < 20
    for site,readings in data.items():
        result[site]={"all":summary(np.array(list(readings.values()))),
                      "day":summary(np.array([v for t,v in readings.items() if daytime(t)])),
                      "night":summary(np.array([v for t,v in readings.items() if not daytime(t)]))}
    start=int(dt.datetime(2026,11,1,tzinfo=dt.UTC).timestamp())
    split=int(dt.datetime(2026,11,17,tzinfo=dt.UTC).timestamp())
    end=int(dt.datetime(2026,12,3,8,tzinfo=dt.UTC).timestamp())
    for lead in (2,4,6,8,9):
        rows=[]
        for t in range(start,end-lead*PERIOD+1,PERIOD):
            target=t+lead*PERIOD
            prior=t-9*PERIOD
            arriving=target-9*PERIOD
            assert arriving<=t and target-86400<=t
            try:
                change=data["FTA"][arriving]-data["FTA"][prior]
                local=data["GRL"][t]
                rows.append([target,data["GRL"][target],local,data["GRL"][target-86400],local+change])
            except KeyError:
                continue
        a=np.array(rows,dtype=float)
        target=a[:,0].astype(int)
        day=np.array([daytime(t) for t in target])
        groups=result[str(lead*0.5)]={}
        for name,ix in [("all",target>=start),("first",target<split),
                        ("second",target>=split),("day",day),("night",~day)]:
            groups[name]={k:summary(a[ix,i]-a[ix,1]) for i,k in
                          enumerate(("last","yesterday","upstream"),2)}
    return result


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
