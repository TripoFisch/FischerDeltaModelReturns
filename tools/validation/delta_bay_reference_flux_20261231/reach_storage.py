"""Collective wet-area storage in an isolated connected reach, with explicit repayment."""

import argparse
from copy import copy
from pathlib import Path

import numpy as np
from boundaries import lower
from defer import geometry
from graph import WetGraph
from native import require, utc
from shape import exposures, prepare

from audit import save


def schedule(g, study, transient):
    n = len(g.case.clock)
    weights = np.full(n, 3600.0)
    weights[[0, -1]] *= 0.5
    wet = geometry(g)
    stage = np.zeros((n, g.count))
    valid = []
    misses = []
    cuts = study["cuts"]
    # Nested waters share one stage-rate ledger. Later decisions use the actual
    # residual including every storage contribution already allocated.
    for rec in sorted(exposures(study), key=lambda x: (x["at"], x["cells"])):
        t, k = rec["at"], rec["edge"]
        c = cuts[k]
        q = c.water.net[t]
        unsupported = q * (q + c.forcing[t]) < 0 and not c.phase[t]
        if transient and not unsupported:
            continue
        rows = c.cells
        amount = c.forcing[t] - c.incidence * stage[t, rows].sum()
        low, high = study["bounds"][k][t]
        if transient:
            if q > 0:
                low = max(low, -q * (1.0 - 1.0e-6))
            else:
                high = min(high, -q * (1.0 - 1.0e-6))
        extra = amount - np.clip(amount, low, high)
        if abs(extra) < 1.0e-8:
            continue
        ready = None
        for j in range(t + 1, min(n, t + 4)):
            after = (
                c.forcing[j] - c.incidence * stage[j, rows].sum() + extra * weights[t] / weights[j]
            )
            lo, hi = study["bounds"][k][j]
            if lo <= after <= hi and (c.water.net[j] + after) * c.water.net[j] >= 0:
                ready = j
                break
        if ready is None:
            misses.append({"at": t, "edge": k})
            continue
        area = wet[rows].sum()
        spread = c.incidence * extra * wet[rows] / area
        stage[t, rows] += spread
        stage[ready, rows] -= spread * weights[t] / weights[ready]
        valid.append(
            {
                "edge": k,
                "at": t,
                "utc": utc(g.case.clock[t]),
                "resume": ready,
                "cells": len(rows),
                "area_m2": float(area),
                "volume_m3": float(c.incidence * extra * weights[t]),
                "isolated_head_m": float(c.incidence * extra * weights[t] / area),
            }
        )
    changes = np.cumsum(stage * weights[:, None], axis=0)
    active = np.flatnonzero(abs(changes).max(0) > 1e-7)
    require(len(active) > 0 and np.all(active < g.bay.count), "missing active storage")
    eta = g.bay.state[:, 2, g.bay.mesh.tri[active]].mean(2)
    bed = g.bay.mesh.depth[g.bay.mesh.tri[active]].mean(1)
    head = changes[:, active] / wet[active]
    depth = eta + bed + head
    swing = np.abs(np.diff(eta, axis=0))
    over = abs(head[:-1]) > swing + 1.0e-8
    up = {}
    bad = conflicts = 0
    for k, tide in cuts.items():
        current = copy(tide)
        current.forcing = tide.forcing - tide.incidence * stage[:, tide.cells].sum(1)
        lo, hi = study["bounds"][k].T
        bad += int(((current.forcing < lo - 1e-7) | (current.forcing > hi + 1e-7)).sum())
        actual = current.water.net + current.forcing
        required = current.sign
        impossible = (current.water.q.min(1) == 0) & (current.water.net * actual < 0)
        conflicts += int((impossible & ~required).sum())
        require(
            np.all((current.water.net[required] * actual[required]) < 0), "phase no longer required"
        )
        up[k] = current
    ok = (
        not misses
        and depth.min() > 0
        and not over.any()
        and abs(changes[-1]).max() < 1.0e-6
        and not conflicts
    )
    note = {
        "events": len(valid),
        "withheld": misses,
        "wet_cells": len(active),
        "over_excursion": int(over.sum()),
        "new_sign_conflicts": conflicts,
        "geometric_exceedances": bad,
        "peak_stage_m": float(abs(head).max()),
        "peak_volume_m3": float(abs(changes).sum(1).max()),
        "ending_m3": float(abs(changes[-1]).max()),
        "minimum_wet_depth_m": float(depth.min()),
        "capacity_pass": bool(ok and (transient or not bad)),
        "examples": valid[:5],
    }
    return stage, note, up


def transient_plan(g):
    data = prepare(g)
    stage, result, cuts = schedule(g, data, True)
    inc, need, links, free, _ = lower(g, cuts)
    limit = np.maximum(inc, need)
    events = [{} for _ in limit]
    for k, c in cuts.items():
        for i in np.flatnonzero(c.sign):
            events[i][k] = float(c.forcing[i])
    result.update(
        min_bound_max_m_s=float(limit.max()),
        max_unrestricted_m_s=float(free.max()),
        max_bottleneck=int(links[np.argmax(limit)]),
    )
    return stage, events, limit, result


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    g = WetGraph(args.source)
    all_cuts = prepare(g)
    full = schedule(g, all_cuts, False)[1]
    reduced = transient_plan(WetGraph(args.source))[3]
    save(args.output, {"full": full, "transient": reduced})
