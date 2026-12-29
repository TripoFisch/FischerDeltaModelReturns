"""Trace a candidate route through the dated overview and test timing clues."""

from __future__ import annotations

import numpy as np

from ox_map import inspect, load, location, read, save

# Overview pixel coordinates (x from left, y from top), chosen before scoring.
KNOTS = [
    (723, 382),
    (673, 355),
    (608, 337),
    (525, 327),
    (454, 305),
    (392, 279),
    (345, 244),
    (319, 236),
    (289, 249),
    (275, 279),
    (272, 365),
    (276, 449),
    (274, 516),
    (273, 591),
]
SPEED = (0.03, 0.10, 0.25)


def path():
    source = inspect()
    _, t = load("pool")
    traced = [location("WQ5"), *[t * xy for xy in KNOTS], location("WQ4")]
    d = float(np.linalg.norm(np.diff(traced, axis=0), axis=1).sum())
    dist = {"straight": source["separation_m"], "curve": d}
    assert dist["straight"] < d < 5100
    lags = {
        k + "_" + str(int(100 * v)): round(length / v / 3600)
        for k, length in dist.items()
        for v in SPEED
    }
    assert min(lags.values()) > 0 and max(lags.values()) < 47
    return {"path": traced, "distance_m": dist, "lag_hours": lags}


def association(x, y, lags):
    rows = {}
    for h in lags:
        if h < 0:
            a, b = x[-h:], y[:h]
        elif h == 0:
            a, b = x, y
        else:
            a, b = x[:-h], y[h:]
        v = np.isfinite(a + b)
        z = None
        if v.sum() > 20 and a[v].std() > 0 and b[v].std() > 0:
            z = np.corrcoef(a[v], b[v])[0, 1]
        rows[str(h)] = {"n": int(v.sum()), "rho": z}
    keys = [k for k, r in rows.items() if r["rho"] is not None]
    return {
        "peak": int(max(keys, key=lambda k: rows[k]["rho"])) if keys else None,
        "lags": rows,
    }


def lag_table(values):
    out = {}
    for j, s in enumerate(("temperature", "oxygen")):
        v = values[:, j]
        out[s] = {}
        for lag in (0, 1, 6, 24):
            u = v[:, lag:] - v[:, :-lag] if lag else v
            out[s][str(lag)] = association(u[1], u[0], range(-48, 49))
    return out


if __name__ == "__main__":
    save("path", path())
    print(read("path")["lag_hours"])
