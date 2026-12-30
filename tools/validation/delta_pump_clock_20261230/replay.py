"""Compare known unit water and a Clifton Court pulse, with unchanged archived hydraulics."""

import json
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
from archive import read
from fdmr_plugins.dsm2 import qual_driver
from fdmr_plugins.transport import Transport


def trial(g, w, cuts, pulse):
    first, last = int(cuts[0]), int(cuts[-1])
    init = 0.0 if pulse else 1.0
    source = np.full(w.records, init)
    src = qual_driver.Sources(
        dict.fromkeys(g.qext_names, source),
        dict.fromkeys(g.net.boundary_nodes, source),
        [],
    )
    start = None
    if pulse:
        start = Transport(
            g.net,
            w.volume[first],
            w.pool_volume[first],
            scheme="tvd-van-leer",
            basin_volume=[v[first] for v in w.basin_volume],
        )
        start.cp[0] = 1.0
    sites = [(name, "pool", i) for i, name in enumerate(g.pool_names)]
    sites += [
        (str(cid), j, float(g.net.length[j]) / 2) for j, cid in enumerate(g.channel_ids)
    ]
    _, x, _, ledger = qual_driver.run(
        w, src, g, first, last, sites, init, every=3, start=start
    )
    assert np.isfinite(x).all() and x.shape[1] == 563
    row = {
        "num_quarters": len(x),
        "balance": float(ledger["unaccounted"] / (ledger["mass_start"] + ledger["in"])),
        "pool_peak": float(abs(x[:, 0] - init).max()),
        "pool_last": float(x[-1, 0]),
        "pool_rms": float(np.mean((x[:, 0] - init) ** 2) ** 0.5),
        "outside_peak": float(abs(x[:, 1:] - init).max()),
        "outside_rms": float(np.mean((x[:, 1:] - init) ** 2) ** 0.5),
        "minimum": float(x.min()),
        "maximum": float(x.max()),
    }
    return x, row


def run(root, day):
    g, w, cuts = read(root, day)
    assert g.pool_names[0] == "clifton_court"
    cols = g.qext_pool
    raw = w.qext[:, cols].astype(float)
    prepared = w.qext.copy()
    prepared[1:, cols] = 0.6 * raw[1:] + 0.4 * raw[:-1]
    corrected = replace(w, qext=prepared)
    out = {}
    for label in ("constant", "pulse"):
        a, b = trial(g, w, cuts, label == "pulse")
        x, y = trial(g, corrected, cuts, label == "pulse")
        dif = abs(a - x)
        out[label] = {
            "original": b,
            "weighted": y,
            "largest_change": float(dif.max()),
            "largest_other_change": float(dif[:, 1:].max()),
            "other_locations_above_1e-7": int((dif[:, 1:].max(axis=0) > 1e-7).sum()),
            "other_mean_change": float(dif[:, 1:].mean()),
        }
        print(
            day,
            label,
            b["pool_rms"],
            y["pool_rms"],
            b["balance"],
            y["balance"],
            out[label]["largest_other_change"],
            flush=True,
        )
    return out


if __name__ == "__main__":
    day = sys.argv[3]
    results = run(Path(sys.argv[1]), day)
    (Path(sys.argv[2]) / (day + ".json")).write_text(
        json.dumps(results, indent=2, allow_nan=False) + "\n"
    )
