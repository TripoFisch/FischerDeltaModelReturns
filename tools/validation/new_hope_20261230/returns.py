"""Check what the adjacent agricultural returns can and cannot tell us."""
from pathlib import Path
import hashlib
import json
import pickle
import sys

import numpy as np

from archive import EXPECTED
from stages import REGION, digest
from fdmr_plugins.flooded import ground


def examine(cache):
    with cache.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != EXPECTED:
            raise ValueError("unknown cache")
        stream.seek(0)
        g, w, *_ = pickle.load(stream)
    directory = Path(__file__).parent
    units = REGION / "land_units.json"
    farms = json.loads(units.read_bytes())["units"]
    out = dict(cache=EXPECTED, land_sha256=digest(units), unit="m3 per second unless otherwise shown",
               start=w.t0, end=w.t0+w.dt*(w.records-1), steps=w.records-1)
    stage = json.loads((directory / "stages.json").read_bytes())
    out["blocks"] = {}
    for j, (name, b) in enumerate(ground.load(REGION)):
        nids = sorted(set(n for n, *_ in b.breaches))
        streams = [(c, n, g.node_ids[g.qext_at[c]]) for c, n in enumerate(g.qext_names)
                   if not g.qext_pool[c] and g.node_ids[g.qext_at[c]] in nids and n.startswith("dicu_drain_")]
        held = stage[name]["overtop"]["final_m3"]
        report = dict(nodes=nids, farm_ports={}, controlled_end_m3=held, hypothetical_1d_m3s=held/86400,
                      hypothetical_14d_m3s=held/(14*86400), maximum_ground_storage_m3=float(w.basin_volume[j].sum(axis=1).max()))
        out["blocks"][name] = report
        for c, label, node in streams:
            flows = w.qext[1:, c].astype(float)
            report["farm_ports"][label] = dict(node=node, land_m2=farms.get(str(node)),
                                                maximum=float(flows.max()), minimum=float(flows.min()),
                                                mean=float(flows.mean()), nonzero=int(np.count_nonzero(flows)))
        net = w.qext[1:, [i for i, *_ in streams]].astype(float).sum(axis=1)
        report["combined_mean_m3s"] = float(net.mean())
        report["combined_volume_m3"] = float(net.sum()*w.dt)
    return out


if __name__ == "__main__":
    report = examine(Path(sys.argv[1]))
    Path(__file__).with_name("return-flows.json").write_text(json.dumps(report, indent=2, allow_nan=False)+"\n")
    for name, x in report["blocks"].items():
        print(name, list(x["farm_ports"]), x["combined_mean_m3s"], x["combined_volume_m3"],
              x["hypothetical_1d_m3s"], x["hypothetical_14d_m3s"])
