"""Read the frozen replay's hydraulic fields before the conductivity warmup."""
from pathlib import Path
import json
import sys
from unittest.mock import patch

import h5py
import numpy as np

from fdmr_plugins.dsm2 import shadow_transport as shadow
from fdmr_plugins.dsm2 import qual_driver as qd
from fdmr_plugins.dsm2.network import CFS, FT
from fdmr_plugins.transport import state

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "assimilation"))
import forecast_origin as driver

PRIOR = HERE.parent / "bay_marsh_20261227/november.json"
CONTROL = json.loads(PRIOR.read_bytes())


class Captured(Exception):
    """Do not repeat the previously verified salt solution."""


def capture(tf, first, net, run, e, points, pool_sizes, qual_main, tool, *, rivers, gates):
    base = qd.grid(tf)
    joins = {r["reach"]: r["node"] for r in rivers}
    grid = shadow._solver_grid(base, net, run, joins, gates)
    water = state.from_solver(net, run, e, points, pool_sizes, qd.qext_pools(grid))
    hashes = {}
    for k in CONTROL["own_water_sha256"]:
        arr = getattr(water, k)
        hashes[k] = ([driver.array_digest(a) for a in arr] if k.startswith("basin")
                     else driver.array_digest(arr))
    assert hashes == CONTROL["own_water_sha256"]
    assert run.t0 == base.t0 + first*base.dt and run.dt == base.dt == 300
    t = run.t0 + np.arange(water.records)*300
    assert t[-1] == CONTROL["end"] and t[0] < CONTROL["origin"]
    ids = [379,383,*range(414,422),488,489,490,491]
    ix = [grid.channel_ids.index(c) for c in ids]
    iy = [base.channel_ids.index(c) for c in ids]
    edges = [(grid.node_ids[grid.net.up[i]],grid.node_ids[grid.net.down[i]]) for i in ix]
    assert edges == [(base.node_ids[base.net.up[j]],base.node_ids[base.net.down[j]]) for j in iy]
    nodes = sorted(set(sum(([int(u),int(v)] for u,v in edges), [])))
    incident = [[str(c),str(grid.node_ids[u]),str(grid.node_ids[d])] for c,u,d in
                zip(grid.channel_ids, grid.net.up, grid.net.down)
                if grid.node_ids[u] in nodes or grid.node_ids[d] in nodes]
    ext = [i for i,n in enumerate(grid.qext_at)
           if not grid.qext_pool[i] and grid.node_ids[n] in nodes]
    xnodes = [int(grid.node_ids[grid.qext_at[i]]) for i in ext]
    assert [grid.qext_names[i] for i in ext] == [base.qext_names[i] for i in ext]
    with h5py.File(tf,"r") as h:
        group = h["hydro/data"]
        ref = group["channel flow"][first:][:,iy].astype(float)*CFS
        vol = group["channel avg area"][first:][:,iy].astype(float)*(
            base.lengths_ft[iy]*FT**3)[None,:]
        lateral = group["qext flow"][first:][:,ext].astype(float)*CFS
    raw = np.stack([points.q[i][:,[0,-1]] for i in ix], axis=1)
    assert raw.shape == ref.shape == (len(t),len(ids),2)
    np.savez_compressed("water.npz",t=t, ids=ids, edges=np.array(edges,dtype=int),
                        xnodes=xnodes, q=water.flow[:,ix], v=water.volume[:,ix],
                        step=water.qext[:,ext], inst=raw, ref=ref, ref_v=vol, ref_step=lateral)
    receipt = {
        "origin": CONTROL["origin"], "end": CONTROL["end"], "first": int(first),
        "water_sha256": hashes, "incidence": incident, "theta": float(run.theta),
        "externals": [[j, str(grid.qext_names[i])] for j,i in zip(xnodes,ext)],
        "sha256": {p.name:driver.file_digest(p) for p in
                   [Path(__file__), PRIOR, Path(driver.__file__), Path("water.npz"),
                    Path(state.__file__), Path(shadow.__file__), tf]},
    }
    Path("hydro.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print("Verified and captured",len(t), "water records")
    raise Captured


def main(base):
    run = base/"20261119T1200Z-asof"
    with patch.object(shadow,"prepare",capture):
        try:
            driver.own_water(base/"region", run, run/"qual_ec.inp", 21,
                             CONTROL["origin"],dsstool=base/"runtime/dsstool")
        except Captured:
            return
        raise RuntimeError("water capture did not run")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
