"""Carry four independent conservative thermal exposure markers through measured channels."""

import json
import multiprocessing as mp
import sys
from pathlib import Path

import numpy as np
from fdmr_plugins.river_routing import heat
from forcing import inputs
from memory import SITES, oq
from sky import prepare
from trace_heat import KEYS

NAMES = ("sun", "unit", "day", "clock")


def rate(kind, solar, mean, area, v):
    if kind == "clock":
        return (v > 0).astype(float)
    scale = {"sun": solar, "unit": 1.0, "day": mean}[kind]
    return scale * np.divide(area, v, out=np.zeros_like(area, dtype=float), where=v > 0.0)


def trace(kind, case, at, solar, mean, cols):
    _, _, _, _, g, w, geom, clock = case
    zeros = np.zeros(len(clock))
    names = {p: zeros for p in g.qext_names}
    sides = {n: zeros for n in g.net.boundary_nodes}
    src = oq.qd.Sources(names, sides, list(names))
    ch = g.net.channel_of
    n = g.net.n[ch]
    deposit = 0.0
    steps = 0
    rows = []

    def capture(i, tr, *_):
        nonlocal deposit, steps
        if i == at:
            return
        assert i == at + 1 + steps
        add = g.dt * rate(kind, solar[steps], mean[steps], geom.surface[i, ch] / n, tr.v)
        tr.c += add
        deposit += float(add @ tr.v)
        steps += 1
        if steps % 3 == 0:
            v = np.bincount(ch, tr.v)[cols]
            assert min(v) > 0.0
            rows.append(np.bincount(ch, tr.c * tr.v)[cols] / v)

    _, _, _, check = oq.qd.run(w, src, g, at, at + len(solar), [], 0.0, every=w.records, tally=capture)
    assert steps == len(solar) == 7 * 288
    residual = abs(check["unaccounted"] - deposit) / max(1.0, deposit)
    a = np.array(rows)
    assert residual < 1e-7 and np.isfinite(a).all() and a.shape == (7 * 96, len(cols))
    assert check["mass_start"] == 0.0 and check["in"] == 0.0
    return a, {
        "added": deposit,
        "relative": float(residual),
        "out": float(check["out"]),
        "end": float(check["mass_end"]),
        "minimum": float(a.min()),
        "maximum": float(a.max()),
    }


def launch(job):
    day, work, root, out = job
    case, packet, _prior, receipt = prepare(day, work, root)
    _, _, cfg, _, g, _, _, clock = case
    cut = int(np.searchsorted(clock, receipt["issue"]))
    assert clock[cut] == receipt["issue"] and g.dt == 300
    sites = {s["site"]: g.channel_ids.index(s["channel"]) for s in cfg["temp_checks"]}
    cols = [sites[s] for s in SITES]
    _, _, air = inputs(case, packet, "C")
    sun = air.sun[cut + 1 : cut + 1 + 7 * 288] * (1.0 - heat.ALBEDO)
    avg = np.repeat(sun.reshape(7, 288).mean(axis=1), 288)
    assert np.isfinite(sun).all() and sun.min() >= 0.0
    arrays = {}
    receipt["daily_sun"] = avg[::288].tolist()
    for marker in NAMES:
        arrays[marker], receipt["ledger"][marker] = trace(marker, case, cut, sun, avg, cols)
        print(day, marker, receipt["ledger"][marker]["relative"], flush=True)
    assert np.min(arrays["clock"][95::96]) > 0 and np.min(arrays["unit"][95::96]) > 0
    filepath = out / (day + ".npz")
    np.savez(filepath, sites=SITES, times=clock[cut + 3 : cut + 1 + 7 * 288 : 3], **arrays)
    (out / (day + ".json")).write_text(json.dumps(receipt, allow_nan=False) + "\n")
    return day


if __name__ == "__main__":
    args = tuple(map(Path, sys.argv[1:]))
    with mp.get_context("spawn").Pool(3) as pool:
        list(pool.imap_unordered(launch, [(d, *args) for d in KEYS], chunksize=1))
