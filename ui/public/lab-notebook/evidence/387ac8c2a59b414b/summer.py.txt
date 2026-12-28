"""Extract the two previously identified gauges for a fixed warm interval."""
from pathlib import Path
import hashlib
import json
import math
import sqlite3
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
REFERENCE=HERE.parent/"bay_arrivals_20261227/arrivals.json"
START=int(np.datetime64("2026-05-01T00:00:00").astype(int))
STOP=int(np.datetime64("2026-10-31T23:00:00").astype(int))
PAIR=("11389500","11390500")


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def extract(base):
    src=base/"salinity/nov19-frozen/gauges.sqlite"
    expected=json.loads(REFERENCE.read_bytes())["inputs"]["gauges.sqlite"]
    assert sha(src)==expected
    vals={}
    counts={}
    with sqlite3.connect(src.as_uri()+"?mode=ro&immutable=1",uri=True) as db:
        fields={r[1] for r in db.execute("PRAGMA table_info(obs)")}
        flags="o.qualifier" if "qualifier" in fields else "''"
        for site in PAIR:
            rows=db.execute("SELECT o.t,o.value,s.unit,"+flags+" FROM obs o JOIN series s ON s.id=o.series_id "
                "WHERE s.source='usgs' AND s.site=? AND s.parameter='discharge' AND o.t>=? "
                "AND o.t<=? AND o.value IS NOT NULL ORDER BY o.t",(site,START,STOP)).fetchall()
            assert all(u=="m3/s" and math.isfinite(q) and q>=0 for t,q,u,flag in rows)
            valid=[(t,q) for t,q,_,flag in rows if "ESTIMAT" not in str(flag).upper()]
            data=np.array(valid,dtype=float).reshape(-1,2)
            assert np.all(np.diff(data[:,0])>0)
            vals[site]=data
            counts[site]=[len(rows),len(valid)]
    assert sha(src)==expected
    file=Path("warmflow.npz")
    assert not file.exists() and not file.with_suffix(".json").exists()
    np.savez_compressed(file,**vals)
    receipt=dict(counts=counts,first=START,last=STOP,qualifier="qualifier" in fields,
                 sha256={p.name:sha(p) for p in (REFERENCE,src,Path(__file__),file)})
    file.with_suffix(".json").write_text(json.dumps(receipt,indent=2)+"\n")


if __name__=="__main__":
    extract(Path(sys.argv[1]).resolve())
