"""Collect one matched USGS thermometer from the prior read-only archive."""
from collections import Counter
import json
from pathlib import Path
import sqlite3
import sys

import numpy as np
HERE=Path(__file__).resolve().parent
THERM=HERE.parent/"bay_thermal_year_20261227"
sys.path.insert(0,str(THERM))
from thermometers import sha

LO=1775026800
HI=1796284800
UP="11447650"


def extract(path):
    reference=THERM/"annualheat.json"
    expected=json.loads(reference.read_bytes())["database"]
    assert sha(path)==expected
    with sqlite3.connect(path.as_uri()+"?mode=ro&immutable=1",uri=True) as db:
        series=db.execute("SELECT id,unit FROM series WHERE source='usgs' AND site=? AND parameter='water_temperature'",
                          (UP,)).fetchall()
        assert len(series)<=1 and all(u=="degC" for k,u in series),series
        rows=[]
        if series:
            rows=db.execute("SELECT t,value,fetched_at,qualifier FROM obs WHERE series_id=? "
                  "AND t>=? AND t<=? AND value IS NOT NULL ORDER BY t",(series[0][0],LO,HI)).fetchall()
    assert sha(path)==expected
    good=[(t,x,r or 0) for t,x,r,f in rows if "ESTIMAT" not in str(f).upper()]
    q=np.array(good,float).reshape(-1,3)
    assert np.isfinite(q).all() and np.all(np.diff(q[:,0])>0)
    p=Path("freeheat.npz")
    assert not p.exists() and not p.with_suffix(".json").exists()
    np.savez_compressed(p,usgs=q)
    meta=dict(site=UP,unit=series[0][1] if series else None,observations=len(rows),used=len(q),
              qualifiers=dict(Counter(str(f) for _,_,_,f in rows)),database=expected,
              inputs={f.name:sha(f) for f in (p,reference,Path(__file__))})
    p.with_suffix(".json").write_text(json.dumps(meta,indent=2)+"\n")
    print(len(rows),len(q),series)


if __name__=="__main__":
    extract(Path(sys.argv[1]).resolve())
