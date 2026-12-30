"""Run the offline point hypothesis after losing every donor in turn."""

import os
from pathlib import Path

import numpy as np
from campaign import LAYOUT, TARGETS, read, report
from clockgrid import donor_inputs, local_state
from coolorder import signed
from fdmr_plugins.river_routing.heat import RHO_CP
from networklag import SITES, setup, transferred
from point_shadow import Clock, Source, estimate

ROOT = Path(__file__).resolve().parent
MODES = ["daily", *[f"without_{s}" for s in SITES]]
METHODS = [
    "channel",
    "damped",
    "hold4",
    "local4",
    "previous",
    *[k + str(h) for h in (0, 4) for k in MODES],
]


def calculate(d, rolling=False):
    meta, x, data = setup(d)
    q = signed(d, x, meta)
    sky = read(ROOT / "skyspan.json")["issues"][d]
    assert sky["water"] == meta["water"] and sky["issue"] == meta["issue"]
    with np.load(Path(os.environ["T"]) / "matched" / (d + ".npz")) as arr:
        original = arr["pair"].astype(float)
    output = {}
    for h in (0, 4):
        cutoff = meta["issue"] - 3600 * h
        clock = Clock(
            meta["issue"],
            cutoff,
            meta["cycle"],
            meta["issue"] - sky["margin_s"],
            meta["issue"] + sky["common_s"],
        )
        groups, terms = donor_inputs(x, data, h)
        local = local_state(x, h)
        feeds = {
            LAYOUT[s]["channel"]: (
                Source(local[s][2]),
                terms[LAYOUT[s]["channel"]]["tendency"],
            )
            for s in SITES
            if LAYOUT[s]["channel"] in groups
        }
        record = meta[str(h)] = {
            "clock": vars(clock),
            "donors": {str(i): v[0].sampled for i, v in feeds.items()},
            "targets": {},
        }
        for j, s in enumerate(TARGETS):
            if s not in local:
                continue
            anchor, periodic, stamp = local[s]
            if periodic is None:
                continue
            base = x["temperature"][:, j]
            code = LAYOUT[s]["channel"]
            expected = [groups[c] for c in sorted(groups) if c != code]
            single, damped = transferred(base, anchor, x["remaining"][:, j], expected)
            out = output.setdefault(s, {})
            if h == 0:
                out.update(
                    channel=base,
                    damped=damped,
                    previous=original[:, SITES.index(s)] if s in SITES else damped,
                )
            else:
                out.update(hold4=np.full_like(base, anchor), local4=single)
            notes = {"last": stamp, "fallback": [], "min_count": len(feeds)}
            for omit, k in zip((None, *SITES), MODES, strict=True):
                peers = {
                    i: v
                    for i, v in feeds.items()
                    if omit is None or i != LAYOUT[omit]["channel"]
                }
                point, r = estimate(
                    clock,
                    x["times"],
                    code,
                    anchor,
                    Source(stamp),
                    peers,
                    base,
                    periodic,
                    q[:, j],
                    x["depth"][:, j],
                    x["derivative"][:, j],
                    RHO_CP,
                    rolling=rolling,
                )
                assert not r["issued"] and r["missing_thermometer_receipt"]
                assert r["donors"] == len(set(peers) - {code})
                if r["fallback"]:
                    notes["fallback"].append(k)
                notes["min_count"] = min(notes["min_count"], r["donors"])
                out[k + str(h)] = point
            record["targets"][s] = notes
    meta.update(rolling=rolling, issued=False, thermometer_receipts=False)
    return (
        {
            s: {k: v[k] for k in METHODS}
            for s, v in output.items()
            if set(v) == set(METHODS)
        },
        x["times"],
        meta,
    )


if __name__ == "__main__":
    report("cooldonors", METHODS, calculate)
