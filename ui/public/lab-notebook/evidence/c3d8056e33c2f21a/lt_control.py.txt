"""Compare stored water at measured flows, guarding the inversion of rating curves."""

from __future__ import annotations

import sys
from collections import Counter

import numpy as np
from fdmr_plugins.river_routing import channel
from fdmr_store import ChannelMeasurement
from flume_guarded_fit import fit as safeguarded

from lt_calibrate import estimate, reference
from lt_profiles import grid, levels, profile
from lt_score import correction, split, stage_keys, stats
from lt_sources import save

COMPARATORS = ("divided", "exchange", "velocity")


def rating(key, resolution=384):
    # The stage grid depends only on surveyed coordinates. Target flows
    # do not choose its domain. Sample both sides of each profile vertex
    # to isolate jumps associated with flooding a new connected pocket.
    x = profile(key)
    z = x.xy[:, 1]
    d = x.hi - x.lo
    regular = np.linspace(x.lo, x.hi, resolution + 1)
    offsets = np.array([-1.0e-7, 0.0, 1.0e-7]) * d
    levels = np.unique(np.r_[regular, (z[:, None] + offsets).ravel()])
    h = levels[(levels > x.lo + 1.0e-8 * d) & (levels <= x.hi)]
    p = grid(key)
    return p.wet(h)


def inverse(h, f, v):
    # More than one valid interval, extrapolation and a value trapped
    # inside an abrupt jump are different reasons for no prediction.
    l, r = f[:-1], f[1:]
    floors = np.minimum(l, r)
    ceilings = np.maximum(l, r)
    hits = np.flatnonzero((floors <= v) & (v <= ceilings))
    if not len(hits):
        return None, "outside"
    exact = np.flatnonzero(f == v)
    if len(exact) == 1 and np.all(abs(hits + 0.5 - exact[0]) < 1.0):
        return h[exact[0]], None
    if len(hits) != 1:
        return None, "ambiguous"
    k = hits[0]
    if l[k] >= r[k]:
        return None, "declining"
    if h[k + 1] - h[k] < 2.0e-7 * np.ptp(h) and abs(r[k] - l[k]) > 1.0e-4 * f.max():
        return None, "jump"
    return h[k] + (h[k + 1] - h[k]) * (v - l[k]) / (r[k] - l[k]), None


def measured(key):
    h, q = levels(key)
    w, _ = reference(key)
    z = split(h)
    ms = [
        ChannelMeasurement(i, float(v), float(a), float(b), None)
        for i, (v, a, b) in enumerate(zip(q[z], w.spaces[z], w.lengths[z], strict=True))
    ]
    state = {"n": len(ms), "held": int((~z).sum())}
    direct = True
    try:
        shape = channel.fit(ms)
    except ZeroDivisionError:
        state["guard"] = "ZeroDivisionError"
        direct = False
        shape = safeguarded(ms)
    if shape is None:
        state["supported"] = False
        return state, None
    state.update(supported=True, direct=direct)
    lookup = rating(key)
    areas = lookup.spaces
    y = lookup.stage
    assert np.all(np.diff(areas) >= -1.0e-9)
    estimates = {"sturgeon": (shape.area(q[~z]), shape.width(q[~z]))}
    for method in COMPARATORS:
        local = estimate(key, method, w)
        adjustment = np.exp(correction(np.log(local.discharge / q), z))
        output = estimate(key, method, lookup)
        estimates[method] = output.discharge
        estimates[method + "_adjusted"] = output.discharge * adjustment
    result = {}
    for name, record in estimates.items():
        faults = Counter()
        errors = []
        for j, (v, obs, area, width) in enumerate(
            zip(q[~z], h[~z], w.spaces[~z], w.lengths[~z], strict=True)
        ):
            if name == "sturgeon":
                a, b = record[0][j], record[1][j]
                stage, reason = inverse(y, areas, a)
            else:
                stage, reason = inverse(y, record, v)
                if stage is not None:
                    sec = grid(key).wet([stage])
                    a, b = sec.spaces[0], sec.lengths[0]
            if stage is None:
                faults[reason] += 1
                errors.append([np.nan] * 3)
            else:
                errors.append([stage - obs, np.log(a / area), np.log(b / width)])
        state[name] = dict(faults)
        result[name] = np.array(errors)
    mask = np.isfinite(np.stack(list(result.values()))).all(axis=(0, 2))
    state["common"] = int(mask.sum())
    return state, {k: v[mask] for k, v in result.items()}


def aggregate(rows):
    methods = {}
    good = [d for d in rows if d and len(d["sturgeon"])]
    if not good:
        return methods
    for name in good[0]:
        err = [d[name] for d in good]
        methods[name] = {
            "stage_rmse_m": np.sqrt(np.mean([np.mean(d[:, 0] ** 2) for d in err])),
            "stage_p50_m": np.median([np.median(abs(d[:, 0])) for d in err]),
            "area": stats([d[:, 1] for d in err]),
            "width": stats([d[:, 2] for d in err]),
        }
    return methods


def run(stage):
    g = stage_keys(stage)
    series = {}
    results = {}
    detail = {}
    for name, keys in g.items():
        rows = []
        guarded = []
        for key in keys:
            note, row = measured(key)
            series[key] = note
            detail[key] = aggregate([row])
            if row:
                group = rows if note["direct"] else guarded
                group.append(row)
        results[name] = {"stock": aggregate(rows), "guard": aggregate(guarded)}
    save("area-" + stage, {"support": series, "groups": results, "sites": detail})
    print(stage, len(series), sum(v.get("common", 0) for v in series.values()))


if __name__ == "__main__":
    run(sys.argv[1])
