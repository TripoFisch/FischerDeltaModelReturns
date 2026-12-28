"""Record two upper and lower Benicia EC readings on each original clock instant."""
from pathlib import Path
import sqlite3
import json
import sys
import numpy as np

from depth import inventory


def extract(store):
    receipt = inventory(store)
    assert receipt == json.loads(Path("mrz-depth.json").read_bytes())
    series = {s["parameter"]:s for s in receipt["series"] if s["units"]=="uS/cm"}
    table = {}
    with sqlite3.connect(store.as_uri()+"?mode=ro&immutable=1",uri=True) as db:
        for layer in ("upper","lower"):
            meta = series["specific_conductance_"+layer]
            assert meta["site"]=="11455780" and meta["source"]=="usgs"
            pairs = db.execute("SELECT t,value FROM obs WHERE series_id=? AND t>? AND t<=? "
                             "AND value IS NOT NULL ORDER BY t",(meta["id"],receipt["start"],receipt["end"])).fetchall()
            assert len(pairs)==len(dict(pairs))==meta["n"]
            table[layer]=np.array(pairs,dtype=float)
    np.savez_compressed("bridge.npz",**table)


if __name__=="__main__":
    extract(Path(sys.argv[1]).resolve())
