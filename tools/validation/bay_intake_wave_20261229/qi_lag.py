"""A positive offset means the upstream signal led the downstream signal."""

import numpy as np

from qi_data import describe

PAIRS = (
    ("WQ5", "WQ4", 7),
    ("WQ5", "ORF", 9),
    ("WQ4", "ORF", 2),
    ("WQ4", "FRA", 5),
    ("ORF", "FRA", 3),
)


def signal(series, interval):
    return series[interval:] - series[:-interval]


def compare(x, y, hour):
    i = slice(None, -hour) if hour > 0 else slice(-hour, None)
    j = slice(hour, None) if hour >= 0 else slice(None, hour)
    a, b = x[i], y[j]
    mask = np.isfinite(a + b)
    u, v = a[mask], b[mask]
    return {
        "lag": hour,
        "n": len(u),
        "r": np.corrcoef(u, v)[0, 1]
        if len(u) >= 120 and np.ptp(u) > 1e-8 and np.ptp(v) > 1e-8
        else None,
    }


def scan(x, y, spacing, nominal, lo=-24, hi=36):
    first = signal(x, spacing)
    second = signal(y, spacing)
    values = [compare(first, second, h) for h in range(lo, hi + 1)]
    peak = max(
        (v for v in values if v["r"] is not None), key=lambda a: a["r"], default=None
    )
    return {
        "peak": peak,
        "nominal": values[nominal - lo],
        "zero": values[-lo],
        "curve": values,
    }


def choose(values):
    chosen = {}
    for dest, n in (("ORF", 2), ("FRA", 5)):
        best = scan(values["WQ4"], values[dest], 24, n, 0, 12)["peak"]
        chosen[dest] = best["lag"] if best and best["r"] > 0 else 0
    return chosen


def timing(values, flags):
    results = {}
    for origin, dest, n in PAIRS:
        a, b = values[origin], values[dest]
        matched = np.isfinite(a + b)
        delta = b[matched] - a[matched]
        paired = (
            {
                "n": len(delta),
                "same": (abs(delta) < 1e-9).sum(),
                "difference": delta.mean(),
                "rmse": np.sqrt((delta**2).mean()),
            }
            if len(delta) >= 120
            else {"n": len(delta)}
        )
        signed = {str(k): scan(a, b, k, n) for k in (1, 6, 24)}
        weeks = []
        for first in range(0, len(a) - 167, 168):
            w = slice(first, first + 168)
            t = scan(a[w], b[w], 24, n)
            weeks.append(
                {"start_hour": first, "peak": t["peak"], "nominal": t["nominal"]}
            )
        supported = [v["peak"] for v in weeks if v["peak"]]
        heard = [v["nominal"]["r"] for v in weeks if v["nominal"]["r"] is not None]
        results[origin + "_" + dest] = {
            "aligned": paired,
            "changes": signed,
            "weeks": weeks,
            "supported": len(supported),
            "positive_lag": sum(v["lag"] > 0 for v in supported),
            "bracket": [min(heard), max(heard)] if heard else None,
        }
    return {"stations": describe(values, flags), "pairs": results}
