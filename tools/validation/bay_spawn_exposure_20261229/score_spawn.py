"""Matched-temperature, flow and event errors with explicit support."""

import numpy as np
from score_source import safety, stats

from prepare_spawn import SITES

SCREENS = {"warm": (17.5, 1), "high": (20.5, 1), "cool": (11.0, -1)}
MANAGED = {
    "clear": (1, (53.5 - 32) * 5 / 9),
    "balls": (2, (56 - 32) * 5 / 9),
    "robinson": (8, (65 - 32) * 5 / 9),
}


def point(a, b, sites, labels=SITES):
    e = a[:, sites] - b[:, sites]
    return {
        "possible": e.size,
        "all": stats(e),
        "week2": stats(e[:, :, 7:]),
        "day14": stats(e[:, :, -1]),
        "gauges": {labels[s]: stats(e[:, k]) for k, s in enumerate(sites)},
    }


def yesno(p, y, ok):
    p = np.broadcast_to(p, y.shape)
    valid = np.isfinite(p) & ok
    truth = y[valid].astype(bool)
    alert = p[valid] >= 0.5
    return {
        "n": int(valid.sum()),
        "hits": int((truth & alert).sum()),
        "miss": int((truth & ~alert).sum()),
        "false": int((~truth & alert).sum()),
        "clear": int((~truth & ~alert).sum()),
        "brier": float(np.mean((truth.astype(float) - p[valid]) ** 2))
        if valid.any()
        else None,
    }


def longest(a):
    n = np.zeros(a.shape[:-1], int)
    best = n.copy()
    for t in range(a.shape[-1]):
        n = np.where(a[..., t], n + 1, 0)
        best = np.maximum(n, best)
    return best


def duration(pred, obs, mask):
    complete = mask.all(-1)
    d = pred.sum(-1) - obs.sum(-1)
    lp = longest(pred)
    lt = longest(obs)
    return {
        "day": yesno(pred, obs, mask),
        "last": yesno(pred[..., -1], obs[..., -1], mask[..., -1]),
        "days": stats(d[complete]),
        "run": stats((lp - lt)[complete]),
        "three": yesno(lp >= 3, lt >= 3, complete),
    }


def expose(a, b, threshold=17.5, sign=1, extra=None, full=False):
    e = (a - threshold) * sign
    observed = (b - threshold) * sign
    valid = np.isfinite(e) & np.isfinite(observed)
    future = e > 0
    wet = observed > 0
    if extra is not None:
        q, r, cut = extra
        valid &= np.isfinite(q) & np.isfinite(r)
        future &= q < cut
        wet &= r < cut
    out = duration(future, wet, valid)
    complete = valid.all(-1)
    load = (np.where(future, e, 0) - np.where(wet, observed, 0)).sum(-1)
    out["degree"] = stats(load[complete])
    if full:
        out["clear_margin"] = yesno(future, wet, valid & (abs(observed) > 0.3))
        for j, key in enumerate(("first", "second")):
            sl = slice(7 * j, 7 * (j + 1))
            ok = valid[..., sl]
            diff = (future[..., sl].sum(-1) - wet[..., sl].sum(-1))[ok.all(-1)]
            out[key] = {
                "count": stats(diff),
                "daily": yesno(future[..., sl], wet[..., sl], ok),
            }
    return out


def lost_event(entry, control):
    failures = []
    for name in ("day", "last", "three"):
        d = control[name]
        if d["n"] == 0 or d["hits"] + d["miss"] == 0 or d["clear"] + d["false"] == 0:
            failures.append(name + "-untested")
        for field in ("false", "miss", "brier"):
            if d[field] is not None and entry[name][field] > d[field]:
                failures.append(name + "-" + field)
    for name in ("days", "degree", "run"):
        if (
            not entry[name]
            or not control[name]
            or entry[name]["mae"] > control[name]["mae"]
        ):
            failures.append(name + "-mae")
    for name in ("first", "second"):
        if (
            not entry[name]["count"]
            or not control[name]["count"]
            or entry[name]["count"]["mae"] >= control[name]["count"]["mae"]
        ):
            failures.append(name + "-count")
    return failures


def score(t, y, sites, names, controls):
    z = {}
    for name in names:
        a = t[name]
        info = z[name] = {
            "point": point(a, y, sites),
            "warm": expose(a[:, sites], y[:, sites], full=True),
        }
        if name in controls:
            continue
        info["missed"] = {}
        for control in controls:
            ref = z[control]
            info["missed"][control] = safety(info["point"], ref["point"]) + lost_event(
                info["warm"], ref["warm"]
            )
        info["passed"] = not any(info["missed"].values())
    return z


def pick(t, y, sites, candidates):
    # Reject a change in support before allowing a development selection.
    n = None
    values = {}
    for k in candidates:
        outcome = point(t[k], y, sites)["all"]
        if n is None:
            n = outcome["n"]
        assert n == outcome["n"] and n > 0
        values[k] = outcome["rmse"]
    return min(values, key=values.get), values
