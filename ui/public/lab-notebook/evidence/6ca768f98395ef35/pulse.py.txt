"""Day-one Freeport dye and heat response with the original flow field."""

import json
import multiprocessing as mp
import sys
from pathlib import Path
from unittest.mock import patch

import cross
import numpy as np
from memory import RHO_CP, SITES, oq
from trace_heat import KEYS

MODES = ("warm", "cold", "tracer")


def pulse(clock, issue):
    return ((clock > issue) & (clock <= issue + 86400)).astype(float)


def inject(source, delta, issue, clock):
    original = source.conc["sac"]
    assert np.all(delta[clock <= issue] == 0.0)
    fresh = original + delta
    assert np.isfinite(fresh).all() and np.min(fresh) >= -2 and np.max(fresh) <= 45
    source.conc["sac"] = fresh


def passive(d, work, root, out):
    case, _, _, meta = cross.prepare(d, work, root)
    _, _, cfg, data, g, w, _, clock = case
    issue = data["issue"]
    at = int(np.searchsorted(clock, issue))
    assert g.dt == 300 and clock[at] == issue and g.qext_names.count("sac") == 1
    use = pulse(clock, issue)
    value = np.maximum(w.qext[:, g.qext_names.index("sac")], 0.0).astype(float)
    volume = float(value @ use * g.dt)
    assert use.sum() == 288 and volume > 0.0
    zeros = np.zeros_like(use)
    fields = {k: use if k == "sac" else zeros for k in g.qext_names}
    src = oq.qd.Sources(fields, {b: zeros for b in g.net.boundary_nodes}, list(fields))
    sites = {s["site"]: g.channel_ids.index(s["channel"]) for s in cfg["temp_checks"]}
    cols = [sites[s] for s in SITES]
    ch = g.net.channel_of
    rows = []

    def capture(i, tr, *_):
        if i > at and (i - at) % 3 == 0:
            mass = np.bincount(ch, tr.c * tr.v)[cols]
            rows.append(mass / np.bincount(ch, tr.v)[cols])

    _, _, _, budget = oq.qd.run(w, src, g, at, w.records - 1, [], 0.0, every=w.records, tally=capture)
    ratio = abs(budget["unaccounted"]) / volume
    assert ratio < 1e-7 and abs(budget["in"] / volume - 1) < 1e-6
    a = np.array(rows)
    t = clock[at + 3 :: 3]
    assert a.shape == (len(t), 6) and np.isfinite(a).all()
    np.savez(out / (d + ".npz"), times=t, tracer=a, sites=SITES)
    meta["ledger"] = {k: float(budget[k]) for k in ("mass_start", "mass_end", "in", "out", "unaccounted")}
    meta.update(relative=float(ratio), positive_volume=volume, heat_J=volume * RHO_CP)
    (out / (d + ".json")).write_text(json.dumps(meta, allow_nan=False) + "\n")


def trial(job):
    day, mode, work, root, db, folder = job
    out = folder / mode
    if mode == "tracer":
        passive(day, work, root, out)
    else:
        original = cross.inputs

        def alter(case, packet, name):
            src, t0, heat = original(case, packet, name)
            delta = pulse(case[-1], packet["issue"]) * (1.0 if mode == "warm" else -1.0)
            inject(src, delta, packet["issue"], case[-1])
            return src, t0, heat

        with patch.object(cross, "inputs", alter):
            cross.run((day, ("C",), work, root, db, out))
    print(day, mode, flush=True)


if __name__ == "__main__":
    args = tuple(map(Path, sys.argv[1:]))
    for name in MODES:
        (args[-1] / name).mkdir(exist_ok=True)
    jobs = [(k, m, *args) for m in MODES for k in KEYS]
    with mp.get_context("spawn").Pool(3) as pool:
        list(pool.imap_unordered(trial, jobs, chunksize=1))
