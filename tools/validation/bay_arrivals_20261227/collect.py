"""Collect only the previously open upper Sacramento discharge histories."""
from datetime import datetime
from pathlib import Path
import csv
import hashlib
import json
import math
import sqlite3
import sys

import numpy as np

HERE=Path(__file__).resolve().parent
CLOCK=HERE.parent/"bay_clock_20261227"
REFERENCE=HERE.parent/"river_operations/results/20260408-operations.json"
GEO=HERE.parents[2]/"regions/sf-bay-delta/river.json"
MAIN=("11370500","11377100","11389500","11390500")
TRIB=("11372000","11374000","11376000","11376550","11383500")
APRIL="april"
NOV="november"


def ts(s):
    return int(datetime.fromisoformat(s+"+00:00").timestamp())


START={APRIL:ts("2026-04-01T07:00"),NOV:ts("2026-11-01T00:00")}
STOP={APRIL:ts("2026-04-26T07:00")-1,NOV:ts("2026-12-03T08:00")}
ORIGINS={APRIL:[ts("2026-04-08T07:00"),ts("2026-04-20T07:00")],
         NOV:[ts("2026-11-19T12:00"),ts("2026-11-24T18:00")]}


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def source(base):
    earlier=CLOCK/"april.json"
    november=CLOCK/"history-source.json"
    raw,=(base/"research/river-components-20261204/jobs").glob("*/input/inputs/data/observations.sqlite")
    full=base/"salinity/nov19-frozen/gauges.sqlite"
    quality=raw.with_name("discharge.csv")
    saved=json.loads(earlier.read_bytes())["inputs"]
    expected={raw:saved["observations.sqlite"],quality:saved["discharge.csv"],
              full:json.loads(november.read_bytes())[NOV]["sha256"]}
    for path,digest in expected.items():
        assert sha(path)==digest,path.name
    estimated=set()
    with quality.open("r",encoding="utf8",newline="") as stream:
        for row in csv.DictReader(stream):
            if "ESTIMAT" in row["qualifier"].upper():
                date=datetime.fromisoformat(row["time_utc"].replace("Z","+00:00"))
                assert date.tzinfo is not None
                estimated.add((row["site"].removeprefix("USGS-"),int(date.timestamp())))
    counts={}
    data={}
    for period,path in [(APRIL,raw),(NOV,full)]:
        with sqlite3.connect(path.as_uri()+"?mode=ro&immutable=1",uri=True) as db:
            fields={r[1] for r in db.execute("PRAGMA table_info(obs)")}
            flags="o.qualifier" if "qualifier" in fields else "''"
            for site in MAIN+TRIB:
                rows=db.execute("SELECT o.t,o.value,s.unit,"+flags+" FROM obs o JOIN series s ON s.id=o.series_id "
                    "WHERE s.source='usgs' AND s.site=? AND s.parameter='discharge' AND o.t>=? "
                    "AND o.t<=? AND o.value IS NOT NULL ORDER BY o.t",
                    (site,START[period],STOP[period])).fetchall()
                assert all(u=="m3/s" and math.isfinite(q) for t,q,u,flag in rows)
                valid=[(t,q) for t,q,_,flag in rows if "ESTIMAT" not in str(flag).upper()
                       and not (period==APRIL and (site,t) in estimated)]
                name=period+"_"+site
                data[name]=np.array(valid,dtype=float).reshape(-1,2)
                assert np.all(np.diff(data[name][:,0])>0)
                counts[name]=[len(rows),len(valid)]
    for path,digest in expected.items():
        assert sha(path)==digest
    file=Path("arrivals.npz")
    np.savez_compressed(file,**data)
    hashes={p.name:sha(p) for p in (HERE/"collect.py",earlier,november,REFERENCE,GEO,file)}
    out=dict(inputs={p.name:h for p,h in expected.items()},sources=hashes,counts=counts,
             lower=START,upper=STOP)
    Path("arrivals.json").write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")
    print(counts)


if __name__=="__main__":
    source(Path(sys.argv[1]).resolve())
