"""Count support without interpreting any later weather update as a forecast."""
from datetime import datetime
from pathlib import Path
import json
import tomllib
import numpy as np
from extract_air import HERE,LO,HI,SITES,sha

DAY=86400
H=3600
CFG=HERE.parents[2]/"regions/sf-bay-delta/dsm2.toml"
CLOCK=HERE.parent/"bay_mallard_outlook_20261228/outlook.json"


def hours(a,t):
    return np.bincount(np.unique(np.ceil((a[:,0]-t)/H).astype(int)-1)//24,minlength=14)


def read():
    root=HERE/"thermallag.json"
    blob=root.with_suffix(".npz")
    report=json.loads(root.read_bytes())
    ref=HERE.parent/"bay_clock_20261227/history-source.json"
    assert report["database"]==json.loads(ref.read_bytes())["november"]["sha256"]
    assert report["source"]=={p.name:sha(p) for p in (ref,blob,HERE/"extract_air.py")}
    spec=tomllib.loads(CFG.read_text("utf8"))["temperature"]
    assert all(any(x in station.values()for station in spec["stations"]) for x in SITES[:3])
    assert spec["forecast"]==dict(office="MTR",x=116,y=114)
    starts=json.loads(CLOCK.read_bytes())["scores"]["FFFC1"]["water_temperature"]["support"]["used"]
    assert len(starts)==25 and starts[-1]+14*DAY==HI
    assert np.all(np.diff(starts)==DAY)
    with np.load(blob,allow_pickle=False)as f:
        data=dict(f)
    for k,v in data.items():
        record=report["fields"][k]
        assert record["unit"]=="degC" and record["archived"]==len(v)
        assert np.all(np.diff(v[:,0])>0)and v[0,0]>=LO and v[-1,0]<=HI
    return data,report,starts,{p.name:sha(p) for p in (CFG,CLOCK,root,blob,Path(__file__))}


def evaluate():
    data,report,starts,src=read()
    observed={}
    for k,v in data.items():
        site=report["fields"][k]["site"]
        if site==SITES[-1]:
            continue
        rows=[]
        for t in starts:
            history=v[(v[:,0]>t-14*DAY)&(v[:,0]<=t)]
            known=history[(history[:,2]>=history[:,0])&(history[:,2]<=t)]
            actual=v[(v[:,0]>t)&(v[:,0]<=t+14*DAY)]
            row=dict(t=t)
            for label,a,time in (("prior",history,t-14*DAY),("received",known,t-14*DAY),
                                 ("verification",actual,t)):
                count=hours(a,time)
                assert len(count)==14
                row[label]=dict(hours=count.tolist(),days=int((count>=18).sum()))
            rows.append(row)
        observed[site]=dict(rows=rows,full={tag:sum(r[tag]["days"]==14 for r in rows)
                                            for tag in ("prior","received","verification")},
                            both=sum(r["prior"]["days"]==r["verification"]["days"]==14 for r in rows))
    fc=report["fields"]["nws-forecast_MTR/116,114_air_temperature"]
    stamps=[int(datetime.fromisoformat(k).timestamp())for k in fc["flags"]]
    assert min(stamps)>max(starts)and fc["before_target"]==0
    return dict(scores=observed,starts=starts,forecast=dict(first_update=min(stamps),last_update=max(stamps),
                n=fc["n"],issued_by_start=0),source=src)
