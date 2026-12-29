"""Trace-by-trace routing and independent explicit spill control reaches."""

from __future__ import annotations

from functools import lru_cache

import numpy as np
from ph_model import translate
from ph_sources import pars

from hx_sources import ANCHORS, read

SPREAD = ("direct", "member", "front", "wide", "parallel", "distributed")
ACTIVE = SPREAD[1:] + (
    "no_exports",
    "explicit",
    "spread",
    "advance",
    "retard",
    "fast",
    "slow",
)
ALL = ("hold", "direct", "prior") + ACTIVE


def close(x, a):
    error = max(abs(t) for t in a["residual"])
    assert error < 0.04
    return {
        "max_residual_m3": error,
        "paths": len(x),
        **{k: np.mean(v) for k, v in a.items() if k != "residual"},
    }


def route(hist, x, up, down):
    init = np.broadcast_to(hist[:, 0], (len(x), len(hist)))
    blend = np.concatenate((init, x), axis=1)
    a, v = translate(blend, 0, "registered/" + up)
    b, v2 = translate(
        np.concatenate(
            (np.broadcast_to(hist[:, 1], init.shape), a[:, len(hist) :]), axis=1
        ),
        1,
        "registered/" + down,
    )
    y = np.stack((a, b), axis=2)[:, len(hist) + 20 :]
    return y, {"upper": close(x, v), "lower": close(x, v2)}


def traces(hist, q):
    x = q[:, 0].T
    y = {"direct": np.moveaxis(q[20:, 1:3], 2, 0)}
    meta = {}
    choices = {
        "prior": ("cascade", "cascade"),
        "member": ("cascade", "cascade"),
        "front": ("cascade", "front"),
        "wide": ("cascade", "wide"),
        "parallel": ("parallel", "cascade"),
        "distributed": ("weights", "weights"),
    }
    for label, (up, down) in choices.items():
        z = x.mean(axis=0, keepdims=True) if label == "prior" else x
        y[label], meta[label] = route(hist, z, up, down)
    return y, meta


@lru_cache
def lengths(mode):
    path = read("stations")
    pos = np.array([path[k]["chainage_m"] for k in ANCHORS])
    pos[0] += 1000 if mode == "advance" else -1000 if mode == "retard" else 0
    v = pars()["historical"]["routes"]
    speed = np.array(
        [v["COL"]["daily_velocity"]] * 3 + [v["WLK"]["daily_velocity"]] * 2
    )
    speed *= 1.25 if mode == "fast" else 0.8 if mode == "slow" else 1.0
    return np.diff(pos) / (speed * 3600)


def lag(x, tau, start=None):
    # Nonnegative fractional delay conserves each rectangular hourly pulse.
    m = int(tau)
    f = tau - m
    assert 0 <= m < len(x) - 1
    first = x[0] if start is None else start
    y = np.concatenate((np.full(m + 1, first), x))
    a = y[1 : 1 + len(x)]
    b = y[: len(x)]
    last = np.sum(x[len(x) - m :]) + f * x[len(x) - m - 1]
    return (1 - f) * a + f * b, tau * first, last


def series(x, tau, spread, empty=False):
    times = (0.5 * tau, tau, 1.5 * tau) if spread else (tau,)
    weights = (0.25, 0.5, 0.25) if spread else (1.0,)
    q = np.zeros_like(x)
    u = v = 0.0
    for d, c in zip(times, weights, strict=True):
        y, a, b = lag(x, d, 0.0 if empty else None)
        q += c * y
        u += c * a
        v += c * b
    assert abs(u + x.sum() - v - q.sum()) < 1.0e-6
    return q, u, v


def weirs(q, mode, empty=False):
    # Only pointwise means from different products enter this path.
    x = q[:, 6].mean(axis=1)
    init = x.copy()
    flux = q[:, 3:6].mean(axis=2)
    out = []
    steps = []
    budget = np.zeros(4)
    for k, tau, w in zip(
        ANCHORS[1:], lengths(mode), (0, 1, None, 2, None), strict=True
    ):
        x, a, b = series(x, tau, mode == "spread", empty)
        req = flux[:, w] if w is not None and mode != "no_exports" else np.zeros_like(x)
        actual = np.minimum(x, req)
        excess = req - actual
        x = x - actual
        if w is None:
            out.append(x.copy())
        steps.append(
            {
                "to": k,
                "hours": tau,
                "requested_m3": 3600 * req.sum(),
                "unavailable_m3": 3600 * excess.sum(),
                "short_hours": int(np.sum(excess > 0)),
            }
        )
        budget += np.array([a, b, actual.sum(), excess.sum()])
    a, b, total, unavailable = budget
    balance = init.sum() + a - b - total - x.sum()
    assert abs(balance) < 1.0e-6 and x.min() >= 0
    meta = {
        "segments": steps,
        "input_m3": 3600 * init.sum(),
        "initial_m3": 3600 * a,
        "final_m3": 3600 * b,
        "export_m3": 3600 * total,
        "unmet_export_m3": 3600 * unavailable,
        "delivered_m3": 3600 * x.sum(),
        "residual_m3": 3600 * balance,
    }
    return np.column_stack(out)[20:], meta


def estimates(q, hist):
    draws, ledger = traces(hist, q)
    y = {k: v.mean(axis=0) for k, v in draws.items()}
    y["hold"] = np.tile(hist[-1, 1:3], (len(q) - 20, 1))
    for k in ACTIVE:
        if k in y:
            continue
        y[k], v = weirs(q, k)
        # Conditional on an extreme, initially empty channel. This is
        # a sensitivity diagnostic, never an eligible alternate forecast.
        empty, _ = weirs(q, k, True)
        spread = np.max(abs(y[k] - empty), axis=1)
        idx = np.flatnonzero(spread > 1.0e-6)
        v.update(
            {
                "startup_max": float(spread.max()),
                "startup_hours": len(idx),
                "startup_last": int(idx[-1]) if len(idx) else None,
            }
        )
        ledger[k] = v
    assert set(y) == set(ALL)
    if q.shape[2] == 1:
        assert np.array_equal(y["prior"], y["member"])
    for z in y.values():
        assert z.shape == (len(q) - 20, 2) and np.isfinite(z).all() and z.min() >= 0
    return y, draws, ledger
