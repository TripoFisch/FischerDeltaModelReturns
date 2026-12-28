"""Independent comparisons at exactly shared hours, keeping the quality flags."""
from pathlib import Path
import json
from datetime import datetime, timezone
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
sys.path[:0]=[str(BASE/"bay_mallard_sensors_20261228"),str(BASE/"bay_november_20261227")]
import salt_clock as sc
from salt_clock import H,M2 as M2,SITES,sha
import hydro as hydro


def load():
    values,meta=sc.observations()
    receipt=HERE/"provisional.json"
    desc=json.loads(receipt.read_bytes())
    raw=receipt.with_suffix(".npz")
    files=[raw,HERE/"extract.py",sc.HERE/"rushgauge.json",BASE/"bay_clock_20261227/history-source.json"]
    assert desc["hashes"]=={p.name:sha(p) for p in files}
    assert desc["database"]==json.loads(files[-1].read_bytes())["november"]["sha256"]
    with np.load(raw,allow_pickle=False)as f:
        for name,rows in f.items():
            assert desc["summary"][name]["flags"]==meta[name]["flags"]=={"Provisional":len(rows)}
            values[name]=rows
    files.extend([receipt,sc.HERE/"rushgauge.npz",Path(sc.__file__),Path(__file__)])
    hourly={k:{int(t):v for t,v,_ in x if t%H==0}for k,x in values.items()}
    return hourly,meta,{p.relative_to(BASE).as_posix():sha(p)for p in files}


def gradient(x,y):
    keys=sorted(set(x)&set(y))
    result={}
    for m in range(4,13):
        t=np.array([k for k in keys if datetime.fromtimestamp(k,timezone.utc).month==m])
        a,b=(np.array([d[k]for k in t])for d in (x,y))
        row=sc.pair(t,a,b)
        if len(t):
            delta=b-a
            row.update(mean=float(delta.mean()),median=float(np.median(delta)),
                       positive=int((delta>0).sum()),negative=int((delta<0).sum()),
                       rms=float(np.mean(delta**2)**.5))
        if "usgs" in row:
            row["first_sensor"]=row.pop("usgs")
            row["second_sensor"]=row.pop("reserve")
        result[str(m)]=row
    return result


def evaluate():
    raw,meta,files=load()
    results={}
    for name,keys,units in (("temperature",["water_temperature"]*3,["degC"]*3),
                             ("salt",["specific_conductance","salinity","salinity"],["uS/cm","psu","psu"])):
        data={}
        for site,key,unit in zip(SITES,keys,units,strict=True):
            tag=site+"_"+key
            assert meta[tag]["unit"]==unit
            data[site]=raw[tag]
        results[name]=dict(available={k:len(v)for k,v in data.items()},units=units,
                 usgs=sc.compare(data),gradient=gradient(data[SITES[1]],data[SITES[2]]))
    return dict(results=results,source=files)
