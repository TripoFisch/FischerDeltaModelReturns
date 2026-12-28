"""Preserve the six temperature check series from the historical, pre-December-4 window."""
import json
from pathlib import Path
import sqlite3
import sys
import tomllib
import numpy as np

import sources


def extract(store):
    prior=json.loads((sources.FLOOD/"mrz-depth.json").read_bytes())
    assert sources.digest(store)==prior["store"]
    cfg=tomllib.loads(sources.CFG.read_text("utf8"))
    feeds=cfg["temp_checks"]
    assert len(feeds)==6
    got={}
    meta={}
    with sqlite3.connect(store.as_uri()+"?mode=ro&immutable=1",uri=True) as db:
        for feed in feeds:
            assert feed["source"]=="cdec" and feed["parameter"]=="water_temperature"
            site=feed["site"]
            rows=db.execute("SELECT o.t,o.value,s.unit FROM series s JOIN obs o ON o.series_id=s.id "
                            "WHERE s.source=? AND s.site=? AND s.parameter=? AND o.t>? AND o.t<=? "
                            "AND o.value IS NOT NULL ORDER BY o.t",
                            (feed["source"],site,feed["parameter"],prior["start"],prior["end"])).fetchall()
            assert all(u=="degC" for _,_,u in rows)
            a=np.array([(t,x) for t,x,u in rows],dtype=float).reshape(-1,2)
            assert len(a)==len(dict(a)) and np.isfinite(a).all()
            got[site]=a
            meta[site]=len(a)
    path=Path("section-interior.npz")
    np.savez_compressed(path,**got)
    inventory=dict(fields=meta,start=prior["start"],end=prior["end"],store=prior["store"],
                   sha256={p.name:sources.digest(p) for p in (sources.CFG,Path(__file__),path)})
    Path("section-interior.json").write_text(json.dumps(inventory,indent=2)+"\n")


if __name__=="__main__":extract(Path(sys.argv[1]).resolve())
