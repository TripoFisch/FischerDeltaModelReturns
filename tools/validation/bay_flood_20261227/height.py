"""Verify Martinez stage and transport-flow sign on the immutable 19 November replay."""
from pathlib import Path
import sys
import sqlite3
import hashlib
import json

import h5py
import numpy as np
from fdmr_plugins.dsm2 import output, qual_driver as qd
from fdmr_plugins.dsm2.network import CFS, FT


def extract(base):
    folder = Path(__file__).resolve().parent
    control = json.loads((folder.parent/"bay_november_20261227/hydro.json").read_bytes())
    store = base/"gauges.sqlite"
    tf = output.tidefile(base/"20261119T1200Z-asof")
    with tf.open("rb") as f:
        assert hashlib.file_digest(f,"sha256").hexdigest()==control["sha256"][tf.name]
    grid = qd.grid(tf)
    first = control["first"]
    node = grid.node_ids.index(361)
    up = np.flatnonzero(grid.net.up==node)
    down = np.flatnonzero(grid.net.down==node)
    inward = [grid.channel_ids[i] for i in up]
    outward = [grid.channel_ids[i] for i in down]
    assert 441 in outward and node in grid.net.boundary_nodes and grid.dt==300
    ext = np.flatnonzero((~grid.qext_pool)&(grid.qext_at==node))
    openings = np.flatnonzero(np.asarray(grid.net.open_node)==node)
    print("ports",inward,outward,ext,openings)
    with h5py.File(tf,"r") as f:
        ds = f["hydro/data"]
        flow = ds["channel flow"][first:]
        i = grid.channel_ids.index(441)
        bed = float(f["hydro/geometry/channel_bottom"][1,i])
        z = (ds["channel stage"][first:,i,1].astype(float)+bed)*FT
        q = (flow[:,up,0].astype(float).sum(axis=1)-flow[:,down,1].astype(float).sum(axis=1))*CFS
        if len(ext):
            q -= ds["qext flow"][first:][:,ext].astype(float).sum(axis=1)*CFS
        if len(openings):
            q -= ds["reservoir flow"][first:][:,openings].astype(float).sum(axis=1)*CFS
    t = grid.t0+300*(first+np.arange(len(q)))
    assert t[-1]==control["end"] and len(z)==len(q)
    with sqlite3.connect(store.as_uri()+"?mode=ro&immutable=1",uri=True) as db:
        obs = db.execute("SELECT o.t,o.value,s.unit FROM obs o JOIN series s ON o.series_id=s.id "
                         "WHERE s.source='cdec' AND s.site='MRZ' AND s.parameter='gage_height' "
                         "AND o.t>=? AND o.t<=? AND o.value IS NOT NULL ORDER BY o.t",
                         (int(t[0]),int(t[-1]))).fetchall()
    print("gauge",len(obs),{row[2] for row in obs})
    assert all(row[2]=="m" for row in obs) and len({row[0] for row in obs})==len(obs)
    np.savez_compressed("mrz-field.npz",t=t,ref=q,z=z,gauge=np.array([row[:2] for row in obs]).reshape(-1,2),
                        inward=inward,outward=outward,externals=ext,openings=openings,
                        raw_sha256=control["sha256"][tf.name],
                        source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())


if __name__=="__main__":
    extract(Path(sys.argv[1]).resolve())
