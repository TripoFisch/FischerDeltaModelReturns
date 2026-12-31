"""Retest the same sealed histories with a constrained nonlinear response and centered analogs."""
from contextlib import closing
import gzip
from pathlib import Path
import sys
import time

import numpy as np

from analog import HOUR, STEPS, TIDE_FREQUENCIES, bracket, center, forecasts, previous
from analog import record, supply, supply_mesh
from grid import check, db, digest, iso, save
from verify import support


TRIAL = ("issued", "regular", "curvature", "centered", "matched", "weighted", "holding")


def matrix(t):
    w = t[:, None]*TIDE_FREQUENCIES
    return np.column_stack([np.ones(len(t)), np.cos(w), np.sin(w)])


def response(t, y, origin, valid):
    design = matrix(t-origin)
    future = matrix(valid-origin)
    base = np.linalg.lstsq(design, y, rcond=None)[0]
    past = design@base
    recent = t >= origin-25*HOUR
    supported = recent.sum() >= 12 and np.ptp(t[recent]) >= 16*HOUR
    local = (y-past)[recent].mean() if supported else 0.
    basic = future@base+local

    velocity = np.r_[0., base[5:]*TIDE_FREQUENCIES, -base[1:5]*TIDE_FREQUENCIES]
    z = design@base-base[0]
    v = design@velocity
    if z.std() <= 1.e-12 or v.std() <= 1.e-12:
        return basic, y-past, basic, True

    def curvature(x):
        a = (x@base-base[0])/z.std()
        b = x@velocity/v.std()
        return np.column_stack([a*a, a*b])

    extra = curvature(design)
    extended = np.column_stack([design, extra-extra.mean(0)])
    extension = np.column_stack([future, curvature(future)-extra.mean(0)])
    fit, _, rank, _ = np.linalg.lstsq(extended, y, rcond=None)
    if rank != extended.shape[1]:
        return basic, y-past, basic, True
    shift = (y-extended@fit)[recent].mean() if supported else 0.
    return basic, y-past, extension@fit+shift, False


def centered(t, residual, valid, basic, distance):
    past = valid[:, None]-STEPS
    observed = bracket(t, residual, past, 75*60)
    half = 12.5*HOUR
    output = np.full((len(valid), 3), np.nan)
    for i, times in enumerate(past):
        shape = np.full(len(times), np.nan)
        for j, a in enumerate(times):
            if a+half > t[-1] or a-half < t[0] or not np.isfinite(observed[i, j]):
                continue
            earlier = np.abs(t-a) <= half
            if earlier.sum() >= 12 and np.ptp(t[earlier]) >= 16*HOUR:
                shape[j] = observed[i, j]-residual[earlier].mean()
        mask = np.isfinite(shape)
        if mask.sum() >= 3:
            output[i, 0] = basic[i]+np.median(shape[mask])
        same = mask & np.isfinite(distance)
        if same.sum() >= 3:
            output[i, 1] = basic[i]+np.median(shape[same])
            output[i, 2] = basic[i]+center(shape[same], distance[same])
    return output


def rows(base, dest, status):
    old, predictions = support(dest)
    # Verify the entire original calculation, including histories that failed screening.
    rebuilt = {}
    fresh = {(r["site"], r["minute"], r["issue"]):r for r in forecasts(base, rebuilt)}
    check(predictions == fresh and rebuilt["cases"] == old["cases"], "original reconstruction")
    status.update(parent=old["digest"], methods=TRIAL, checked=len(predictions), rank_fallback=0)
    with closing(db(base.parent/"scoring219/ledger/sf-bay-delta.sqlite")) as conn:
        geom = supply_mesh(base, conn)
        for (name, offset, issue), row in predictions.items():
            info = old["cases"][name][iso(issue)]
            data, detail = previous(conn, name, issue, info["issue"]["element"])
            check(info["past"] == detail, "input receipt changed")
            t, y = data
            distance = np.full(len(STEPS), np.nan)
            if name == "ANH":
                used = {}
                distance = supply(conn, issue, geom, t[-1], used)
                check(used == info["delta"], "different donor set")
            valid = np.array(row["t"])
            basic, residual, nonlinear, fallback = response(t, y, issue, valid)
            status["rank_fallback"] += int(fallback)
            shape = centered(t, residual, valid, basic, distance)
            start = np.array(row["values"], dtype=float)
            check(np.allclose(np.clip(basic, y.min(), y.max()), start[:, 1], rtol=0., atol=1.e-12),
                  "different control")
            proposals = np.column_stack((nonlinear, shape))
            bounded = np.clip(proposals, y.min(), y.max())
            values = np.column_stack((start[:, :2], bounded, start[:, -1]))
            yield {**row, "clipped":(np.isfinite(proposals) & (bounded != proposals)).sum(0).tolist(),
                   "values":[[float(v) if np.isfinite(v) else None for v in line] for line in values]}


def seal(base, dest):
    out = dest/"shaped.jsonl.gz"
    receipt = {}
    with out.open("xb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as stream:
        for row in rows(base, dest, receipt):
            record(stream, row)
    receipt.update(digest=digest(out), sealed=iso(time.time()))
    save(dest/"shape.json", receipt)
    print(receipt)


if __name__ == "__main__":
    seal(*map(Path, sys.argv[1:3]))
