"""Predict along-reach temperature changes from the previous solar day."""
import csv
import datetime as dt
import hashlib
import json
from pathlib import Path

import numpy as np
from temperatures import HERE, PERIOD, summary


def evaluate():
    path=HERE/"thermometers.csv"
    records={"FTA":{},"GRL":{},"FOW":{}}
    with path.open() as f:
        for r in csv.DictReader(f):
            assert r["unit"]=="degC"
            records[r["site"]][int(r["time"])]=float(r["temperature"])
    measured=records["GRL"]
    source=records["FTA"]
    delay=9*PERIOD
    day=86400
    split=int(dt.datetime(2026,11,17,tzinfo=dt.UTC).timestamp())
    result={"sha256":{p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                      for p in [path,Path(__file__),HERE/"temperatures.py"]}}
    for lead in (2,4,6,8,9):
        samples=[]
        omitted=[]
        for issue in sorted(measured):
            if issue%PERIOD:
                continue
            target=issue+lead*PERIOD
            assert max(target-delay,target-day)<=issue
            try:
                last=measured[issue]
                carried=last+source[target-delay]-source[issue-delay]
                actual=measured[target]
                previous_change=measured[target-day]-measured[issue-day]
                previous_carried=source[target-day-delay]-source[issue-day-delay]
            except KeyError:
                if target in measured:
                    omitted.append(measured[target]-measured[issue])
                continue
            samples.append([target,actual,last,carried,carried+previous_change-previous_carried])
        a=np.asarray(samples)
        t=a[:,0]
        daytime=(((t//3600-8)%24)>=8)&(((t//3600-8)%24)<20)
        groups=result[str(lead/2)]={"omitted_change":summary(np.asarray(omitted)),
                                   "matched_change":summary(a[:,1]-a[:,2])}
        for name,ok in (("all",t>0),("first",t<split),("second",t>=split),
                        ("day",daytime),("night",~daytime)):
            groups[name]={key:summary(a[ok,j]-a[ok,1]) for j,key in
                          enumerate(["last","carried","diurnal"],2)}
    return result


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
