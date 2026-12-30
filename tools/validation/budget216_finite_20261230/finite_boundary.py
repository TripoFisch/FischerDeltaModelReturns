"""Finite upstream impulses with explicit changed boundary volumes."""

from __future__ import annotations

import sys
from dataclasses import replace

import numpy as np
from arrival_cases import (
    BEYOND,
    END,
    HORIZON,
    HOUR,
    Missing,
    evaluate,
    package,
    paired,
    routed,
)
from ledger_cases import transit
from receipts import compress, save, short
from split_paths import SPEEDS, estimate, mixture

NOMINAL = np.array([0.0, 1.0, 0.0])
MODES = ("stop", "transit", "daily")


def delays(p):
    return [{k: d / (v * HOUR) for k, d in p.route["dist_m"].items()} for v in SPEEDS]


def paths(p, w, clocks):
    # Omit truly unsupported zero-weight routes from both flux and inventory.
    parts = [(routed(p, c), v) for c, v in zip(clocks, w, strict=True) if v > 0]
    return mixture([a for a, _ in parts], np.array([v for _, v in parts]))


def weights(p, clocks):
    try:
        flights = [routed(p, c) for c in clocks]
        w, meta = estimate(p, flights)
        paired(p, mixture(flights, w))
    except Missing as exc:
        paired(p, routed(p))
        return NOMINAL.copy(), {"one_path": str(exc)}
    return w, meta


def future(q, last, delivery, tau, mode):
    """One-sided experiment. Only q through the cutoff may enter."""
    u = q[: last + 1]
    periods = np.arange(1, END - last)
    if mode == "stop":
        return np.r_[u, np.full(len(periods), delivery)]
    if mode == "daily":
        recent = u[-72:]
        delivery = (
            float(np.nanmean(recent)) if np.isfinite(recent).sum() >= 48 else u[-1]
        )
        tau = 24.0
    elif mode != "transit":
        raise ValueError("Unrecognized continuation")
    return np.r_[u, delivery + (u[-1] - delivery) * np.exp(-periods / max(1.0, tau))]


def continued(p, w, clocks, mode):
    u = {}
    for k, q in p.u.items():
        delays = [d[k] for d in clocks]
        arrival = sum(
            v * transit(q, lag)[0][p.cutoff]
            for lag, v in zip(delays, w, strict=True)
            if v > 0
        )
        if not np.isfinite(arrival):
            raise Missing("missing feeder anchor")
        u[k] = future(q, p.cutoff, arrival, np.dot(delays, w), mode)
    return replace(p, u=u)


def chain(p, w, clocks, meta):
    a = paths(p, w, clocks)
    x, y = paired(p, a)
    balance = y[-1] - x[-1]
    results = {
        "hold": package(p, a, np.full(HORIZON, y[-1])),
        "persistent": package(
            p, a, a.a[BEYOND:] + balance, {"weights": w.tolist(), **meta}
        ),
    }
    for name in MODES:
        alt = continued(p, w, clocks, name)
        b = paths(alt, w, clocks)
        if not np.isclose(b.a[p.cutoff], x[-1], rtol=1.0e-12, atol=1.0e-12):
            raise ValueError("Boundary change altered the anchor")
        results[name] = package(alt, b, b.a[BEYOND:] + balance)
    return results


def trial(p):
    clocks = delays(p)
    w, meta = weights(p, clocks)
    return chain(p, w, clocks, meta)


def gates(d):
    # Equal site weight after pooling readings at each station.
    s = d["stats"]
    g = d["groups"]
    out = {}
    for mode in g["primary"]["full"]["gain_pct"]:
        if mode == "hold":
            continue
        gains = {
            k: g[k][span]["gain_pct"][mode]
            for k in ("primary", "transfer")
            for span in ["full"]
        }
        core = g["primary"]["full"]["sites"]
        full = {k: s[k]["slices"]["full"] for k in core}
        data = {k: full[k][mode]["rmse"] / full[k]["hold"]["rmse"] for k in core}
        ok = (
            sum(v["starts"] for v in s.values()) == 105
            and all(
                g["primary"][x]["gain_pct"][mode] >= 1
                and g["primary"][x]["sites_ahead"][mode] >= 3
                and g["transfer"][x]["gain_pct"][mode] >= 0
                for x in ("first", "full")
            )
            and max(data.values()) <= 1.05
        )
        out[mode] = {"pass": bool(ok), "relative": data, "gains": gains}
    return out


if __name__ == "__main__":
    results = evaluate(sys.argv[1], trial)
    results["gate"] = gates(results)
    out = compress(results)
    save(out, sys.argv[2])
    short(out)
    print("passed", [k for k, v in out["gate"].items() if v["pass"]])
    print(
        "fallback",
        [
            (k, d)
            for k, r in out["rows"].items()
            for d, v in r.items()
            if "methods" in v and "one_path" in v["methods"]["persistent"]["details"]
        ],
    )
