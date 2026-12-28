"""Collect only the thermometers in the three previously studied seasonal windows."""
from pathlib import Path
import hashlib
import json
import sqlite3
import sys
import tomllib
import numpy as np

HERE=Path(__file__).resolve().parent
CFG=HERE.parents[2]/"regions/sf-bay-delta/dsm2.toml"
CASES=("sep03","oct03","nov02")


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def extract(path):
    store=digest(path)
    cfg=tomllib.loads(CFG.read_text("utf8"))
    feeds=cfg["temperature"]["water"]+cfg["temp_checks"]
    assert len(set(f["site"] for f in feeds))==len(feeds)==12
    with sqlite3.connect(path.as_uri()+"?mode=ro&immutable=1",uri=True) as db:
        for name in CASES:
            case=HERE.parent/"bay_seasons_20261227"/(name+".json")
            meta=json.loads(case.read_bytes())
            storm=HERE.parent/"bay_marsh_20261227/november.json"
            assert json.loads(storm.read_bytes())["observation_store_sha256"]==store
            origin,end=meta["origin"],meta["end"]
            assert end-origin==336*3600 and end<1795089600
            data={}
            counts={}
            for f in feeds:
                assert f["source"]=="cdec" and f["parameter"]=="water_temperature"
                site=f["site"]
                rows=db.execute("SELECT o.t,o.value,s.unit,o.fetched_at FROM obs o JOIN series s ON s.id=o.series_id "
                                "WHERE s.source=? AND s.site=? AND s.parameter=? AND o.t>? AND o.t<=? "
                                "AND o.value IS NOT NULL ORDER BY o.t",
                                (f["source"],site,f["parameter"],origin-7*86400,end)).fetchall()
                assert all(u=="degC" for t,v,u,r in rows)
                a=np.array([(t,v,r or 0) for t,v,u,r in rows],dtype=float).reshape(-1,3)
                assert np.all(np.diff(a[:,0])>0) and np.isfinite(a).all()
                data[site]=a
                counts[site]=len(a)
            out=Path("water-"+name+".npz")
            np.savez_compressed(out,**data)
            receipt=dict(start=origin-7*86400,origin=origin,end=end,counts=counts,store=store,
                         sha256={f.name:digest(f) for f in [Path(__file__),case,out,CFG,storm]})
            out.with_suffix(".json").write_text(json.dumps(receipt,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":extract(Path(sys.argv[1]).resolve())
