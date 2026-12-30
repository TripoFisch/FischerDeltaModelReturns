"""Turner thermometry. Estimate a previous crossing in signed volume coordinates."""

import sys
from contextlib import closing
from pathlib import Path

import numpy as np
from river_heat import KEYS, connect, gain, inputs, record


def crossing(q, temp):
    """Histories end at launch. Use right-end quarter-hour flow for past and current."""
    if not np.isfinite(q[-1]) or not q[-1]:
        return None
    target = -4.0 * q[-1]
    total = 0.0
    for i in range(1, min(len(q), len(temp), 51)):
        rate = q[-i]
        if not np.isfinite(rate):
            break
        if rate:
            fraction = (target - total) / rate
            if 0 <= fraction <= 1:
                a, b = temp[-i], temp[-i - 1]
                if not np.isfinite(a + b):
                    return None
                return float(a + (b - a) * fraction), float((i - 1 + fraction) * 0.25)
        total += rate
    return None


def forecasts(y, river, q, volume):
    assert len(y) == len(river) == len(q) == 100 and np.isfinite(y[-1])
    # If the hourly forecast target is t + 4 quarters, its prior tide is t - 46 quarters.
    now = float(y[-1])
    values = {"hold": now}
    if np.isfinite(y[-5]):
        values["trend"] = float(2 * now - y[-5])
    if np.isfinite(y[-47]):
        values["tide"] = float(y[-47])
    hit = crossing(q, y)
    if hit is not None:
        values["return"] = hit[0]
    if np.isfinite(q[-1] + river[-1]):
        factor = gain(q[-1], volume)
        contrast = river[-1] - now
        values["direct"] = float(now + factor * contrast)
        if min(np.isfinite(y).sum(), np.isfinite(river).sum()) >= 75:
            anomaly = contrast - np.nanmean(river) + np.nanmean(y)
            values["anomaly"] = float(now + factor * anomaly)
            values["unsigned"] = float(now + gain(-abs(q[-1]), volume) * anomaly)
    return values, hit


def score(samples):
    out = {"n": len(samples)}
    if not samples:
        return out
    for label in ("hold", "trend", "tide", "return", "direct", "anomaly", "unsigned"):
        e = [p.get(label, p["hold"]) - a for p, a, _ in samples]
        out[label] = {
            "provided": sum(label in p for p, _, _ in samples),
            "rmse": float(np.sqrt(np.mean(np.square(e)))),
        }
    return out


def trial(w, x, db, d):
    meta, t, _, y, r, _, vol, q, _, _ = inputs(w, x, db, d)
    scale = float(vol[:100].mean())
    samples = []
    for i in range(99, len(t) - 4, 4):
        assert t[i] % 3600 == 0
        if not np.isfinite(y[i]):
            continue
        past = slice(i - 99, i + 1)
        pred, hit = forecasts(y[past], r[past], q[past], scale)
        if np.isfinite(y[i + 4]):
            samples.append((pred, float(y[i + 4]), hit))
    paired = [s for s in samples if s[2] is not None]
    return {
        "issue": meta["issue"],
        "water": meta["water"],
        "volume": scale,
        "all": score(samples),
        "crossing": score(paired),
        "mean_age": float(np.mean([h[1] for _, _, h in paired])) if paired else None,
    }


def main(w, x, ref, out):
    with closing(connect(ref)) as db:
        rows = {d: trial(w, x, db, d) for d in KEYS}
    record(rows, out / "returning.json")
    for d, r in rows.items():
        print(
            d,
            *[
                (r[k]["n"], [round(v["rmse"], 4) for name, v in r[k].items() if name != "n"])
                for k in ("all", "crossing")
            ],
        )


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
