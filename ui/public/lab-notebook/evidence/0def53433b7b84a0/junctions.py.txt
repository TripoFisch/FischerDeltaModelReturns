"""Freeze the remaining exact gauge rows for the two Sacramento junctions."""
import csv
from datetime import datetime
import hashlib
import json
import math
from pathlib import Path
import sqlite3
import sys

import numpy as np

HERE=Path(__file__).resolve().parent
CLOCK=HERE.parent/"bay_clock_20261227"
APR=CLOCK/"april.json"
NOV=CLOCK/"history-source.json"
BOUNDS={"april":(1775026800,1777186800-1),
        "warm":(1777593600,1793487600),
        "november":(1793491200,1796284800)}
FEATHER="FSB"
BEAR="11424000"
AMERICAN="11446500"
VERONA="11425500"
FREEPORT="11447650"
ALL=(FEATHER,BEAR,AMERICAN,VERONA,FREEPORT)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def collect(base):
    first,=(base/"research/river-components-20261204/jobs").glob("*/input/inputs/data/observations.sqlite")
    folder=first.parent
    later=base/"salinity/nov19-frozen/gauges.sqlite"
    inputs=json.loads(APR.read_bytes())["inputs"]
    sources={folder/k:v for k,v in inputs.items() if k in
             ("observations.sqlite","bear/observations.sqlite","cdec_observations.sqlite",
              "discharge.csv","bear/discharge.csv")}
    assert len(sources)==5
    sources[later]=json.loads(NOV.read_bytes())["november"]["sha256"]
    assert all(digest(p)==v for p,v in sources.items())
    ignore=set()
    for path in sources:
        if path.suffix==".csv":
            with path.open("r",encoding="utf8",newline="") as f:
                for row in csv.DictReader(f):
                    if "ESTIMAT" in row["qualifier"].upper():
                        t=datetime.fromisoformat(row["time_utc"].replace("Z","+00:00"))
                        assert t.tzinfo is not None
                        ignore.add((row["site"].removeprefix("USGS-"),int(t.timestamp())))
    arrays={}
    counts={}
    for period,times in BOUNDS.items():
        for site in ALL:
            if period=="april":
                path=folder/{FEATHER:"cdec_observations.sqlite",BEAR:"bear/observations.sqlite"}.get(site,"observations.sqlite")
            else:
                path=later
            assert path in sources
            source="cdec" if site==FEATHER else "usgs"
            with sqlite3.connect(path.as_uri()+"?mode=ro&immutable=1",uri=True) as db:
                fields={r[1] for r in db.execute("PRAGMA table_info(obs)")}
                flag="o.qualifier" if "qualifier" in fields else "''"
                rows=db.execute("SELECT o.t,o.value,s.unit,"+flag+" FROM obs o JOIN series s ON s.id=o.series_id "
                    "WHERE s.source=? AND s.site=? AND s.parameter='discharge' AND o.t>=? AND o.t<=? "
                    "AND o.value IS NOT NULL ORDER BY o.t",(source,site,*times)).fetchall()
            assert all(unit=="m3/s" and math.isfinite(q) for t,q,unit,f in rows)
            v=np.array([(t,q) for t,q,unit,f in rows if source=="cdec" or
                        ("ESTIMAT" not in str(f).upper() and (site,t) not in ignore)],float).reshape(-1,2)
            assert np.all(np.diff(v[:,0])>0)
            key=period+"_"+site
            arrays[key]=v
            counts[key]=[len(rows),len(v)]
    assert all(digest(p)==v for p,v in sources.items())
    out=Path("junctionflow.npz")
    assert not out.exists() and not out.with_suffix(".json").exists()
    np.savez_compressed(out,**arrays)
    receipt=dict(counts=counts,periods=BOUNDS,study={p.name:digest(p) for p in (out,APR,NOV,Path(__file__))},
                 data={str(p.relative_to(folder)) if p!=later else "gauges.sqlite":s for p,s in sources.items()})
    out.with_suffix(".json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(counts)


if __name__=="__main__":
    collect(Path(sys.argv[1]).resolve())
