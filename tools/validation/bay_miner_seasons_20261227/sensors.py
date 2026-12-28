"""Only pull the 14 declared series within these historical windows."""
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
import numpy as np

BASE=Path(__file__).resolve().parent.parent
STATIONS=("SUT","SSS","FPT","SDC","GSS","GES","DLC")
CASES=("sep03","oct03","nov02")


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def extract(path):
    target=Path("seasonbend-sensors.npz")
    assert not target.exists() and not target.with_suffix(".json").exists()
    prior=BASE/"bay_clock_20261227/history-source.json"
    receipt=json.loads(prior.read_bytes())["november"]["sha256"]
    assert sha(path)==receipt
    files=[prior,Path(__file__)]
    arrays,summary={},{}
    with sqlite3.connect(path.as_uri()+"?mode=ro&immutable=1",uri=True) as db:
        for case in CASES:
            file=BASE/"bay_seasons_20261227"/(case+".json")
            data=json.loads(file.read_bytes())
            files.append(file)
            start,end=data["origin"],data["end"]
            for site in STATIONS:
                for field,unit in (("discharge","m3/s"),("gage_height","m")):
                    name=case+"_"+site+"_"+field
                    rows=db.execute("SELECT t,value,unit,qualifier,fetched_at FROM obs o JOIN series s ON o.series_id=s.id "
                                "WHERE s.source='cdec' AND s.site=? AND s.parameter=? AND o.t>=? AND o.t<=? "
                                "AND o.value IS NOT NULL ORDER BY t",(site,field,start-21600,end)).fetchall()
                    assert all(u==unit for t,v,u,f,r in rows)
                    a=np.array([[t,v,r or 0] for t,v,u,f,r in rows if f is None or not str(f).strip()],float).reshape(-1,3)
                    assert (np.diff(a[:,0])>0).all() and np.isfinite(a).all()
                    arrays[name]=a
                    summary[name]=dict(rows=len(rows),kept=len(a),qualifiers=sorted(set(str(row[3])for row in rows)),unit=unit)
    assert sha(path)==receipt
    np.savez_compressed(target,**arrays)
    target.with_suffix(".json").write_text(json.dumps(dict(database=receipt,summary=summary,
                   hashes={p.name:sha(p) for p in files+[target]}),indent=2)+"\n")


if __name__=="__main__":
    extract(Path(sys.argv[1]).resolve())
