"""Freeze just the configured temperature and sediment observations on their own clocks."""
from pathlib import Path
import hashlib
import sqlite3
import json
import sys
import tomllib

import numpy as np

HERE=Path(__file__).resolve().parent
FLOOD=HERE.parent/"bay_flood_20261227"
CFG=HERE.parents[2]/"regions/sf-bay-delta/dsm2.toml"
sys.path.insert(0,str(FLOOD))
from depth import inventory


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def extract(store):
    receipt=inventory(store)
    assert receipt==json.loads((FLOOD/"mrz-depth.json").read_bytes())
    cfg=tomllib.loads(CFG.read_text("utf8"))
    assert len(cfg["temperature"]["water"])==6
    got={}
    metadata={}
    def read(key,source,site,parameter,unit):
        pick=db.execute("SELECT id,unit FROM series WHERE source=? AND site=? AND parameter=?",
                        (source,site,parameter)).fetchall()
        assert len(pick)<=1
        metadata[key]=dict(source=source,site=site,parameter=parameter,series=pick)
        if not pick:
            return
        i,u=pick[0]
        if u!=unit:
            metadata[key]["reason"]="unit mismatch"
            return
        rows=db.execute("SELECT t,value FROM obs WHERE series_id=? AND t>? AND t<=? "
                        "AND value IS NOT NULL ORDER BY t",(i,receipt["start"],receipt["end"])).fetchall()
        assert len(rows)==len(dict(rows))
        a=np.array(rows,dtype=float).reshape(-1,2)
        assert np.isfinite(a).all()
        metadata[key]["n"]=len(rows)
        got[key]=a
    with sqlite3.connect(store.as_uri()+"?mode=ro&immutable=1",uri=True) as db:
        for layer in ("upper","lower"):
            for parameter,unit in [("water_temperature","degC"),("suspended_sediment","mg/L")]:
                key=parameter+"_"+layer
                read(key,"usgs","11455780",key,unit)
                assert len(got[key])==next(s["n"] for s in receipt["series"] if s["parameter"]==key)
        for f in cfg["temperature"]["water"]:
            assert f["hold"]=="mean_25h" and f["parameter"]=="water_temperature"
            read(f["site"],f["source"],f["site"],f["parameter"],"degC")
    np.savez_compressed("section-inputs.npz",**got)
    out=dict(fields=metadata,start=receipt["start"],end=receipt["end"],store=receipt["store"],
             sha256={p.name:digest(p) for p in [CFG,Path(__file__),FLOOD/"mrz-depth.json",Path("section-inputs.npz")]})
    Path("section-inputs.json").write_text(json.dumps(out,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":extract(Path(sys.argv[1]).resolve())
