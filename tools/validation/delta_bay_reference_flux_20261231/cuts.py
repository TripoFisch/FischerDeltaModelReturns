"""Independent capacity certificates on geometric sets of wet cells."""

import numpy as np
from graph import WetGraph
from native import require, utc
from primal import admissible, primal


def cut(g, b, lo, hi, p):
    """Scan nested cuts suggested by the dual and verify each certificate directly."""
    best = None
    first = g.owners
    second = np.where(g.neighbors >= 0, g.neighbors, g.count)
    for orientation in (-1, 1):
        order = np.argsort(orientation * np.array(p))
        index = np.r_[order.argsort(), g.count]
        i, j = index[first], index[second]
        a, z = np.minimum(i, j), np.maximum(i, j)
        for side in (-1, 1):
            value = np.where(side * (i - j) < 0, hi.sum(1), lo.sum(1))
            inc = np.where(i < j, value, -value)
            cumulative = np.cumsum(
                (
                    np.bincount(a, inc, minlength=g.count + 1)
                    - np.bincount(z, inc, minlength=g.count + 1)
                )[:-1]
            )
            deficit = side * (np.cumsum(b[order]) - cumulative)
            exceeds = np.flatnonzero(deficit > 1.0e-5)
            if not len(exceeds):
                continue
            n = int(exceeds[0]) + 1
            chosen = order[:n]
            if best is None or n < len(best[0]):
                best = chosen, side
    require(best is not None, "no verifiable cut")
    chosen, side = best
    exposed = np.asarray(g.B[chosen].sum(0))[0]
    limit = np.where(exposed * side > 0, hi.sum(1), lo.sum(1))
    capacity = float(exposed @ limit)
    need = float(b[chosen].sum())
    require(side * (need - capacity) > 1e-5, "no positive capacity deficit")
    affected = np.isin(g.inlet.owner, chosen)
    labels = sorted({g.case.labels[k] for k in g.case.ids[affected]})
    return {
        "cells": len(chosen),
        "sample_cells": sorted(map(int, chosen[:16])),
        "channels": labels,
        "positive_outward": bool(side > 0),
        "boundary_size": int(np.count_nonzero(exposed)),
        "outward_limit_m3_s": capacity,
        "prescribed_m3_s": need,
        "shortfall_m3_s": abs(need - capacity),
        "cut_faces": list(map(int, np.flatnonzero(exposed)[:24])),
    }


def test(g, i):
    x, z, _h, _c, b = g.read(i)
    k, lo, hi = admissible(g, x, z)
    evidence = []
    try:
        primal(g, b, k, lo, hi, evidence)
    except ValueError:
        require(len(evidence) == g.count, "missing dual")
    return dict(utc=utc(g.case.clock[i]), **cut(g, b, lo, hi, evidence))


if __name__ == "__main__":
    import argparse
    import json
    from pathlib import Path

    from audit import save

    p = argparse.ArgumentParser()
    for k in ("source", "prior", "output"):
        p.add_argument(k, type=Path)
    a = p.parse_args()
    g = WetGraph(a.source)
    records = json.loads(a.prior.read_text())
    save(
        a.output,
        {
            i: test(g, int(i))
            for i in records
            if records[i]["unrestricted"].get("withheld") == "PrimalInfeasible"
        },
    )
