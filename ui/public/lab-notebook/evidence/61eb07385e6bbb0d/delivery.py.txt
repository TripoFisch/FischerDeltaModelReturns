"""Conservative delivery fractions over the forecast horizon, one source at a time."""

import json
import multiprocessing as mp
import re
import sys
from pathlib import Path

import numpy as np
from branches import KEYS, PULSE, cross, load
from memory import SITES, oq


def summary(c):
    hits = np.flatnonzero(c > 0.01)
    return {
        "peak": float(np.max(c)),
        "mean": float(np.mean(c)),
        "end": float(c[-1]),
        "first": float((hits[0] + 1) * 0.25) if len(hits) else None,
    }


def marker(day, case, mode, horizon):
    _, water, cfg, data, g, w, _, clock = case
    issue = data["issue"]
    at = int(np.searchsorted(clock, issue))
    end = at + int(horizon * 12)
    assert g.dt == 300 and clock[at] == issue and clock[end] == issue + horizon * 3600
    on = ((clock > issue) & (clock <= clock[end])).astype(float)
    off = np.zeros_like(on)
    names = [s for s in g.qext_names if any(re.fullmatch(p, s) for p in cfg["temperature"]["inflows"][mode])]
    assert names and (mode != "sjr" or names == ["vernalis"])
    volume = sum(
        float(np.maximum(w.qext[:, g.qext_names.index(s)], 0.0).astype(float) @ on) * 300 for s in names
    )
    assert volume > 0
    fields = {s: on if s in names else off for s in g.qext_names}
    src = oq.qd.Sources(fields, {b: off for b in g.net.boundary_nodes}, list(fields))
    sites = {s["site"]: g.channel_ids.index(s["channel"]) for s in cfg["temp_checks"]}
    cols = [sites[s] for s in SITES]
    channel = g.net.channel_of
    rows = []

    def capture(i, tr, *_):
        if i > at and (i - at) % 3 == 0:
            mass = np.bincount(channel, tr.c * tr.v)[cols]
            rows.append(mass / np.bincount(channel, tr.v)[cols])

    _, _, _, ledger = oq.qd.run(w, src, g, at, end, [], 0.0, every=w.records, tally=capture)
    relative = abs(ledger["unaccounted"]) / volume
    assert relative < 1.0e-7 and abs(ledger["in"] / volume - 1) < 1.0e-6, (
        day,
        mode,
        relative,
        ledger["in"] / volume,
    )
    x = np.asarray(rows)
    assert x.shape == (int(horizon * 4), 6) and np.isfinite(x).all()
    return {
        "water": water,
        "issue": issue,
        "hours": horizon,
        "ports": len(names),
        "volume_m3": volume,
        "ledger": {k: float(ledger[k]) for k in ("in", "out", "mass_start", "mass_end", "unaccounted")},
        "relative": float(relative),
        "stations": {s: summary(x[:, j]) for j, s in enumerate(SITES)},
    }


def one(job):
    d, mode, w, x, out = job
    case, _, _, _ = cross.prepare(d, w, x)
    h = load(PULSE / "pulses.json")[d]["meta"]["supported_h"]
    result = marker(d, case, mode, h)
    (out / (d + "-" + mode + ".json")).write_text(json.dumps(result, allow_nan=False) + "\n")
    print(d, mode, flush=True)


if __name__ == "__main__":
    args = tuple(map(Path, sys.argv[1:]))
    jobs = [(d, m, *args) for m in ("sjr", "drainage") for d in KEYS]
    with mp.get_context("spawn").Pool(3) as pool:
        list(pool.imap_unordered(one, jobs, chunksize=1))
