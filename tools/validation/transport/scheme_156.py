"""#156: the transport block's schemes and cell lengths on the Delta's own
flows, off the runner.

A week of a HYDRO tidefile (the first 2,017 records of a live run's, such as
tools/validation/solver's 126_sample_run.py cuts) is repeated for WEEKS weeks
and carried by our transport block with fixed sources: the sea at Martinez
20,000 uS/cm, the Sacramento 150, the San Joaquin at Vernalis 700, every land
drain 600, every other inflow 300, everything starting at 0. These are not
the Delta's real sources; the study compares the block with itself, scheme
against scheme and cell length against cell length, on the same water. The
last week's mean at each of QUAL's EC stations is printed and written.

usage (from python/):
  python ../tools/validation/transport/scheme_156.py TIDEFILE CELL_M SCHEME WEEKS OUT.json [variance]
  SCHEME: one of fdmr_plugins.transport.SCHEMES. With `variance`, the last week's variance budget
  (Burchard and Rennau 2008, online as Schlichting et al. 2023): the scheme's own mixing against
  dispersion's and the junctions', where in the channels the scheme's is (their end cells or the
  rest), and the channels where it is largest.
"""

import json
import sys
import time
from pathlib import Path

import h5py
import numpy as np

# This checkout's own code first, whatever else the interpreter has installed.
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "python"))

from fdmr_plugins.dsm2 import qual_driver  # noqa: E402
from fdmr_plugins.dsm2.network import CFS, FT  # noqa: E402
from fdmr_plugins.transport import Transport, Water  # noqa: E402

# QUAL's EC output stations (output_ec_calib*.inp): DWR's channel and the distance along it, ft.
STATIONS = {"RSAC064": (438, 9532), "RSAC081": (436, 3967), "RSAC092": (495, 4177), "RSAN007": (51, 11789),
            "RSAN018": (83, 3790), "RVB": (430, 8399), "SSI": (434, 7624), "TWI": (47, 7762), "BLP": (49, 9784),
            "DSJ": (274, 7729), "FAL2": (279, 5553), "FCT": (280, 6248), "FRK": (121, 4649), "HOL": (117, 3747),
            "OSJ2": (124, 3676), "BAC": (106, 2265), "MDM": (144, 829), "BET2": (268, 6822)}
RECORDS = 2016  # a week of 5-minute records after the first


def variance_summary(tr: Transport, g) -> dict:
    """The variance budget's totals, where the scheme's mixing is, and the channels with most of it."""
    net = tr.net
    scheme, disp, junction = float(tr.mix_scheme.sum()), float(tr.mix_dispersion.sum()), float(tr.mix_junction.sum())
    ends = np.zeros(net.cells, dtype=bool)
    ends[net.first], ends[net.last] = True, True
    per = tr.channel_mixing()
    top = np.argsort(per["scheme"])[::-1][:15]
    return {
        "unit": "conc^2 m3 over the last week",
        "scheme": scheme, "dispersion": disp, "junctions": junction,
        "scheme_share_of_cells": scheme / (scheme + disp),
        "scheme_in_end_cells": float(tr.mix_scheme[ends].sum()) / scheme,
        "end_cells_share_of_cells": float(ends.mean()),
        "channels_most_scheme": [{"channel": g.channel_ids[c], "scheme": float(per["scheme"][c]),
                                  "scheme_share": round(float(per["scheme_share"][c]), 3),
                                  "length_m": round(float(net.length[c]))} for c in top],
        "channels": {str(g.channel_ids[c]): [float(per["scheme"][c]), float(per["dispersion"][c])]
                     for c in range(len(net.n))},
    }


def main() -> None:
    tf, cell, scheme, weeks, out = Path(sys.argv[1]), float(sys.argv[2]), sys.argv[3], int(sys.argv[4]), Path(sys.argv[5])
    budget = len(sys.argv) > 6 and sys.argv[6] == "variance"
    g = qual_driver.grid(tf, cell)
    net = g.net
    sts = [(k, g.channel_ids.index(c), x * FT) for k, (c, x) in STATIONS.items()]
    with h5py.File(tf, "r") as f:
        d = f["hydro/data"]
        flow = d["channel flow"][: RECORDS + 1].astype(float) * CFS
        vol = d["channel avg area"][: RECORDS + 1].astype(float) * (g.lengths_ft * FT ** 3)[None, :]
        hp = d["reservoir height"][: RECORDS + 1].astype(float)
        rf = -d["reservoir flow"][: RECORDS + 1].astype(float) * CFS
        qx = d["qext flow"][: RECORDS + 1].astype(float) * CFS
    pv = np.array([qual_driver.pool_volume(g.vol_tables, h) for h in hp])
    cq = np.full(len(g.qext_names), 300.0)
    for j, n in enumerate(g.qext_names):
        cq[j] = 600.0 if n.startswith("dicu_drain") else 150.0 if n == "sac" else 700.0 if n == "vernalis" else 300.0
    cb = np.zeros(net.nodes)
    cb[net.boundary_nodes] = 20_000.0
    nq, pq = g.qext_at[~g.qext_pool], g.qext_at[g.qext_pool]
    tr = Transport(net, vol[0], pv[0], 0.0, scheme, variance=budget)
    t0 = time.time()
    samples = []
    for w in range(weeks):
        if w == weeks - 1:  # the budget over the last week alone
            tr.mix_scheme[:], tr.mix_dispersion[:], tr.mix_junction[:] = 0.0, 0.0, 0.0
        for r in range(1, RECORDS + 1):
            qn, qp = qx[r, ~g.qext_pool], qx[r, g.qext_pool]
            cn, cp = cq[~g.qext_pool], cq[g.qext_pool]
            tr.step(Water(float(g.dt), vol[r], flow[r], pool_volume=pv[r], opening_flow=rf[r],
                          node_inflow=np.bincount(nq, np.maximum(qn, 0), net.nodes),
                          node_load=np.bincount(nq, np.maximum(qn, 0) * cn, net.nodes),
                          pool_inflow=np.bincount(pq, np.maximum(qp, 0), net.pools),
                          pool_load=np.bincount(pq, np.maximum(qp, 0) * cp, net.pools),
                          node_outflow=np.bincount(nq, np.maximum(-qn, 0), net.nodes),
                          pool_outflow=np.bincount(pq, np.maximum(-qp, 0), net.pools), boundary_conc=cb))
            if w == weeks - 1 and r % 3 == 0:
                samples.append([tr.at(c, x) for _, c, x in sts])
        print(w, round(time.time() - t0), flush=True)
    mean = np.array(samples).mean(axis=0)
    res = {"tidefile": tf.name, "cell_m": cell, "scheme": scheme, "weeks": weeks, "seconds": round(time.time() - t0),
           "cells": int(net.cells), "substeps_most": tr.substeps,
           "mean_last_week": {s[0]: round(float(v), 1) for s, v in zip(sts, mean)}}
    if budget:
        res["variance"] = variance_summary(tr, g)
    out.write_text(json.dumps(res, indent=1))
    print(json.dumps(res["mean_last_week"]))


if __name__ == "__main__":
    main()
