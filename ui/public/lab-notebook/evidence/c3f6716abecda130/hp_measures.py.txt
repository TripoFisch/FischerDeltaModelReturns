"""Thermal errors, crossings, duration and six-hour warning support."""

from __future__ import annotations

import numpy as np

from hp_sources import COLD, DISJOINT, PAIRS, SITES, WARM, read

LIMITS = {"warm": (17.5, 1), "hot": (20.5, 1), "cold": (11.0, -1)}
PAIR = {j: (k, u) for u, (j, k, _) in enumerate(PAIRS)}
GROUPS = {
    "all": tuple(range(9)),
    "paired": tuple(PAIR),
    "feather": WARM,
    "sacramento": COLD,
    **{k: (i,) for i, k in enumerate(SITES)},
}


def metric(x, v):
    z = x[v].reshape(-1)
    if not len(z):
        return None
    assert np.isfinite(z).all()
    return {
        "n": len(z),
        "rmse": np.sqrt(np.mean(z * z)),
        "mae": np.mean(abs(z)),
        "bias": np.mean(z),
        "p90": np.quantile(abs(z), 0.9),
    }


def event(p, a, v):
    z = p[v]
    y = a[v]
    if not len(z):
        return None
    assert np.isfinite(z).all()
    alert = z >= 0.5
    return {
        "n": len(z),
        "observed": int(y.sum()),
        "hit": int((alert & y).sum()),
        "miss": int((~alert & y).sum()),
        "false": int((alert & ~y).sum()),
        "brier": np.mean((z.astype(float) - y) ** 2),
    }


def longest(mask):
    n = np.zeros(mask.shape[:-1], dtype=int)
    maxrun = n.copy()
    for i in range(mask.shape[-1]):
        n = (n + 1) * mask[..., i]
        maxrun = np.maximum(n, maxrun)
    return maxrun


def periods(a, b, v):
    yes = event(a, b, v)
    ok = v.all(-1)
    return {
        "daily": yes,
        "day14": event(a[..., -1], b[..., -1], v[..., -1]),
        "duration": metric(a.sum(-1) - b.sum(-1), ok),
        "run": metric(longest(a) - longest(b), ok),
        "three_days": event(longest(a) >= 3, longest(b) >= 3, ok),
    }


def screen(y, z, v, limits=LIMITS):
    d = {}
    for k, (cut, sg) in limits.items():
        hot = (z - cut) * sg > 0
        obs = (y - cut) * sg > 0
        d[k] = periods(hot, obs, v)
    return d


def scores(obs, pred):
    valid = np.isfinite(obs["temp"])
    for x in pred.values():
        valid &= np.isfinite(x)
    groups = {}
    for loc, ids in GROUPS.items():
        y = obs["temp"][:, ids]
        v = valid[:, ids]
        rows = {}
        for k, z in pred.items():
            a = z[:, ids]
            err = a - y
            rows[k] = {
                "all": metric(err, v),
                "day14": metric(err[..., -1], v[..., -1]),
                "week2": metric(err[..., 7:], v[..., 7:]),
                "clean": metric(err, v & obs["clean"][:, ids]),
                "crossings": screen(y, a, v),
            }
        groups[loc] = rows
    return groups, valid


def cycles(obs, pred, daily):
    valid = np.isfinite(obs["hourly"]).all(-1) & daily
    for x in pred.values():
        valid &= np.isfinite(x).all(-1)
    groups = {}
    for loc, ids in GROUPS.items():
        y = obs["hourly"][:, ids]
        v = valid[:, ids]
        rows = {}
        for k, z in pred.items():
            a = z[:, ids]
            rows[k] = {
                "hourly": metric(a - y, v),
                "peak": metric(a.max(-1) - y.max(-1), v),
            }
            for name, (cut, sg) in LIMITS.items():
                p = (a - cut) * sg > 0
                t = (y - cut) * sg > 0
                issued = p.sum(-1) >= 6
                seen = t.sum(-1) >= 6
                rows[k][name] = {
                    "six": event(issued, seen, v),
                    "below_daily": event(
                        issued, seen, v & ((y.mean(-1) - cut) * sg <= 0)
                    ),
                    "day14": event(issued[..., -1], seen[..., -1], v[..., -1]),
                    "hours": metric(p.sum(-1) - t.sum(-1), v),
                    "longest": metric(longest(p) - longest(t), v),
                    "degree_hours": metric(
                        np.maximum((a - cut) * sg, 0).sum(-1)
                        - np.maximum((y - cut) * sg, 0).sum(-1),
                        v,
                    ),
                }
        groups[loc] = rows
    return groups


def quartiles(j):
    _, u = PAIR[j]
    q = np.asarray(read("seasonal")["cut"])
    return q[1, u], q[3, u]


def joint(j, y, t, v, flow, rate, clean):
    lo, hi = quartiles(j)
    out = {}
    for key, s, bound in (("low", -1, lo), ("high", 1, hi)):
        true = (flow - bound) * s > 0
        predicted = (rate - bound) * s > 0
        ok = v & np.isfinite(flow) & np.isfinite(rate)
        sample = {
            "cut": bound,
            "flow_event": event(predicted, true, ok),
            "temperature_rmse_when_observed": metric(t - y, ok & true),
            "flow_rmse": metric(rate - flow, ok),
        }
        for name, (cut, sign) in LIMITS.items():
            a = ((t - cut) * sign > 0) & predicted
            b = ((y - cut) * sign > 0) & true
            far = (abs(y - cut) > 0.3) & (abs(flow - bound) > 0.05 * bound)
            sample[name] = periods(a, b, ok)
            sample[name]["clean"] = event(a, b, ok & clean)
            sample[name]["far"] = event(a, b, ok & far)
            sample[name]["stress"] = [
                event(
                    a,
                    ((y + 0.3 * i - cut) * sign > 0)
                    & ((flow * (1 + 0.05 * k) - bound) * s > 0),
                    ok,
                )
                for i in (-1, 1)
                for k in (-1, 1)
            ]
        out[key] = sample
    return out


def coupled(f, obs, pred, v):
    out = {}
    for j, (k, _) in PAIR.items():
        y = obs["temp"][:, j]
        flow = obs["flow"][:, k]
        clean = obs["clean"][:, j] & obs["clean_flow"][:, k]
        ok = v[:, j].copy()
        for q in ("hold", "mean", "prior"):
            ok &= np.isfinite(f["flow_" + q][:, k])
        rows = {}
        for key, x in pred.items():
            q = {"hold": "hold", "daily": "mean"}.get(key, "prior")
            rows[key] = joint(j, y, x[:, j], ok, flow, f["flow_" + q][:, k], clean)
        out[SITES[j]] = rows
    return out


def issued(pred, obs):
    ids = list(DISJOINT)
    y = obs["temp"][ids, 7]
    flow = obs["flow"][ids, 3]
    clean = obs["clean"][ids, 7] & obs["clean_flow"][ids, 3]
    v = np.isfinite(y) & np.isfinite(flow)
    for t, q in pred.values():
        v &= np.isfinite(t) & np.isfinite(q)
    out = {}
    for key, (t, q) in pred.items():
        out[key] = {
            "all": metric(t - y, v),
            "flow": metric(q - flow, v),
            "day14": metric((t - y)[:, -1], v[:, -1]),
            "issues": [metric(t[i] - y[i], v[i]) for i in range(len(y))],
            "both": joint(7, y, t, v, flow, q, clean),
            "temperature": screen(y, t, v),
        }
    return out
