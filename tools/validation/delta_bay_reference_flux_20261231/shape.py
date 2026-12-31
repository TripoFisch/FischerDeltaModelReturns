"""Direction-limited profiles at bridge and open faces."""

import numpy as np
from boundaries import lower
from bounded import branch
from bridges import inventory
from face import div
from graph import WetGraph
from inlet import install
from native import require


def prepare(g):
    inlet = install(g)
    require(not inlet["tapers"] and not inlet["failed"], "unverified inlet shape")
    _, cuts = inventory(g)
    inc, c0, _, free, _ = lower(g, cuts)
    limit = np.maximum(inc, free)
    phase = [{} for i in limit]
    bounds = {}
    for k, c in cuts.items():
        x = c.water
        q = x.net
        vel = np.column_stack((np.maximum(x.n.max(1), 0.0), np.maximum(-x.n.min(1), 0.0)))
        du = div(x.q, vel) * limit[:, None]
        _, lo, hi = branch(x)
        low = np.maximum(lo, -du).sum(1)
        high = np.minimum(hi, du).sum(1)
        below = c.forcing < low - 1e-9
        above = c.forcing > high + 1e-9
        switched = (q + c.forcing) * q < 0
        possible = div(abs(c.forcing) * vel.max(1), abs(q), np.inf) <= limit + 1e-10
        accepted = switched & (below | above) & possible & c.phase
        for i in np.flatnonzero(accepted):
            phase[i][k] = float(c.forcing[i])
            low[i] = high[i] = c.forcing[i]
            c.sign[i] = True
        bounds[k] = np.stack([low, high], axis=1)
    _, bound, links, _, _ = lower(g, cuts)
    return {
        "inlet": inlet,
        "cuts": cuts,
        "limit": limit,
        "phase": phase,
        "bounds": bounds,
        "initial": c0,
        "bound": np.maximum(inc, bound),
        "links": links,
    }


def exposures(prepared):
    for k, c in prepared["cuts"].items():
        lo, hi = prepared["bounds"][k].T
        excess = c.forcing - np.clip(c.forcing, lo, hi)
        for i in np.flatnonzero(abs(excess) > 1e-7):
            yield {
                "at": int(i),
                "edge": k,
                "side": int(c.incidence),
                "excess": float(excess[i]),
                "area": float(c.water.area[i]),
                "cells": len(c.cells),
                "derivative": float(abs(c.water.n[i]).max()),
                "phase": bool(c.phase[i]),
            }


if __name__ == "__main__":
    import argparse
    from pathlib import Path

    from audit import save

    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    study = prepare(WetGraph(a.source))
    save(
        a.output,
        {
            "inlet": study["inlet"],
            "max_required_before": float(study["initial"].max()),
            "max_required_after": float(study["bound"].max()),
            "max_geometric": float(study["limit"].max()),
            "phase": sum(len(x) for x in study["phase"]),
            "remaining": list(exposures(study)),
        },
    )
