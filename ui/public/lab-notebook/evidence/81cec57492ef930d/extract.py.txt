"""Preserve provisional USGS qualifiers in a separate local diagnostic."""
import sqlite3
from pathlib import Path
import hashlib
import json
import sys
import numpy as np

def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def collect(path):
    prior=Path(__file__).resolve().parent.parent/"bay_clock_20261227/history-source.json"
    h=json.loads(prior.read_bytes())["november"]["sha256"]
    assert sha(path)==h
    summary={}
    data={}
    with sqlite3.connect(path.as_uri()+"?mode=ro&immutable=1",uri=True) as db:
        for source,s in [("usgs","381142122015801")]:
            query="SELECT parameter,unit,t,value,qualifier,fetched_at FROM obs o JOIN series s ON o.series_id=s.id WHERE s.source=? AND s.site=? AND t BETWEEN ? AND ? AND value IS NOT NULL ORDER BY t"
            for name,unit,t,value,flag,receipt in db.execute(query,(source,s,1775026800,1796284800)):
                key=s+"_"+name
                row=summary.setdefault(key,dict(site=s,source=source,unit=unit,parameter=name,flags={}))
                assert unit==row["unit"]
                flags=row["flags"]
                flags[str(flag)]=flags.get(str(flag),0)+1
                if flag=="Provisional" and name in ("discharge","specific_conductance","water_temperature"):
                    data.setdefault(key,[]).append([t,value,receipt or 0])
    assert sha(path)==h
    a={k:np.asarray(v,float) for k,v in data.items()}
    for k,v in a.items():
        assert np.isfinite(v).all() and (np.diff(v[:,0])>0).all()
        summary[k].update(n=len(v),first=int(v[0,0]),last=int(v[-1,0]),
                      recent=int(((v[:,2]>=v[:,0])&(v[:,2]<=v[:,0]+3600)).sum()))
    original=prior.parent.parent/"bay_mallard_sensors_20261228/rushgauge.json"
    expected=json.loads(original.read_bytes())
    assert expected["database"]==h and len(a)==3
    for k,v in a.items():
        assert expected["summary"][k]["flags"]=={"Provisional":len(v)}
    out=Path("provisional.npz")
    assert not out.exists() and not out.with_suffix(".json").exists()
    np.savez_compressed(out,**a)
    out.with_suffix(".json").write_text(json.dumps(dict(database=h,summary=summary,
        hashes={p.name:sha(p)for p in (prior,out,original,Path(__file__))}),indent=2)+"\n")


if __name__=="__main__":
    collect(Path(sys.argv[1]).resolve())
