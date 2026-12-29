"""Wet-season lateral gain and upper attenuation. Use no future gauge data."""

from datetime import timedelta

import numpy as np

from carry_route import lag
from route_gauges import observations


def fit_lateral(fit):
    r, _ = observations("fit")
    dates = [d for d in sorted(r) if d.month in (12, 1, 2, 3)]
    m = np.array(
        [
            [r.get(d - timedelta(days=k), np.full(11, np.nan))[5:8] for k in range(5)]
            for d in dates
        ]
    )
    result = {}
    for j, station in enumerate(["COL", "WLK"]):
        upstream = m[:, :, j] @ np.asarray(fit["routes"][station]["fitted_weights"])
        actual = m[:, 0, j + 1]
        good = np.isfinite(upstream) & np.isfinite(actual)
        z, y = upstream[good], actual[good]
        candidates = []
        for knot in (0.6, 0.7, 0.8, 0.9, 0.95):
            point = np.quantile(z, knot)
            loss = np.maximum(z - point, 0)
            for gain in np.arange(1, 2.001, 0.05):
                offset = np.median(y[z < point] - z[z < point] * gain)
                residual = np.maximum(0, gain * z + offset) - y
                slope = np.clip(np.dot(loss, residual) / np.dot(loss, loss), 0, gain)
                error = np.mean((residual - slope * loss) ** 2)
                candidates.append((error, gain, slope, point, offset))
        _, g, s, k, b = min(candidates)
        centered = z - z.mean()
        free = max(1.0, np.dot(centered, y - y.mean()) / np.dot(centered, centered))
        result[station] = {
            "days": len(y),
            "offset": np.median(y - z),
            "free": free,
            "free_offset": np.median(y - free * z),
            "gain": g,
            "slope": s,
            "knot": k,
            "start": b,
        }
    return result


def lower(bend, h, x, fit, method):
    out = [bend]
    water = {}
    for j, name in enumerate(["COL", "WLK"]):
        coef = fit["routes"][name]
        m = fit["winter"][name]
        q = np.r_[h[-7:, 5 + j], x[5 + j], out[-1]]
        transfer = lag(q, coef, "fitted")[8 : len(q)]
        if method == "offset":
            gain, beta, pivot, base = 1.0, 0.0, 0.0, m["offset"]
        elif method == "free":
            gain, beta, pivot, base = m["free"], 0.0, 0.0, m["free_offset"]
        else:
            gain, beta, pivot, base = m["gain"], m["slope"], m["knot"], m["start"]
        local = np.maximum(-transfer, (gain - 1) * transfer + base)
        excess = np.minimum(transfer + local, beta * np.maximum(transfer - pivot, 0))
        main = transfer + local - excess
        assert main.min() >= 0 and np.isclose(
            main.sum() + excess.sum(), transfer.sum() + local.sum()
        )
        water[name] = {
            "travel": transfer.sum() * 0.0864,
            "net_input": local.sum() * 0.0864,
            "side": excess.sum() * 0.0864,
            "through": main.sum() * 0.0864,
        }
        out.append(main)
    return np.stack(out, 1), water
