"""Read a single three-gauge historical verification period from the local study."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib
import json
import math
import sqlite3
import sys
import tomllib

HERE=Path(__file__).resolve().parent
CFG=HERE.parents[2]/"regions/sf-bay-delta/region.toml"
START=int(datetime(2026,11,24,18,tzinfo=timezone.utc).timestamp())
END=int(datetime(2026,12,3,8,tzinfo=timezone.utc).timestamp())
SITES={"BDBC1":"11377100","CLUC1":"11389500","WLKC1":"11390500"}


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def extract(path):
    cfg=tomllib.loads(CFG.read_text("utf8"))
    observations={}
    with sqlite3.connect(path.as_uri()+"?mode=ro&immutable=1",uri=True) as db:
        for point,site in SITES.items():
            g,=[g for g in cfg["gauges"] if g["site"]==site and g["reach"]=="river"]
            assert g["forecast"]==dict(source="cnrfc",group="UpperSacramento",point=point)
            rows=db.execute("SELECT o.t,o.value,s.unit,o.fetched_at FROM obs o JOIN series s ON s.id=o.series_id "
                    "WHERE s.source='usgs' AND s.site=? AND s.parameter='discharge' AND o.t>=? AND o.t<=? "
                    "AND o.value IS NOT NULL ORDER BY o.t",(site,START-7*86400,END)).fetchall()
            assert all(u=="m3/s" and math.isfinite(v) for t,v,u,ts in rows)
            assert len(set(t for t,*rest in rows))==len(rows)
            observations[site]=[[t,v,ts] for t,v,u,ts in rows]
    results=dict(issue=START,stop=END,sites=SITES,observations=observations,
                 sha256={p.name:digest(p) for p in (CFG,path,Path(__file__))})
    Path("sacriver.json").write_text(json.dumps(results,allow_nan=False)+"\n")
    print({s:len(rows) for s,rows in observations.items()})


if __name__=="__main__":
    extract(Path(sys.argv[1]).resolve())
