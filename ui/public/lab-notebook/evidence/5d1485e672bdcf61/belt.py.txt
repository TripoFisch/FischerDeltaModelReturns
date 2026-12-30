"""Spatially explicit clear/ambiguous overflow controls, no interpolated flow."""

import sys
from pathlib import Path

import numpy as np
from checksources import priors, save, scenes
from scipy.ndimage import generate_binary_structure, label


def cross(wet, diagonal):
    y, _ = label(wet, structure=generate_binary_structure(2, 1 + int(diagonal)))
    keys = np.intersect1d(y[0], y[-1])
    return bool(np.any(keys > 0))


def field(water, layers, x, r):
    """Broad water may be discontinuous. Require a separate route in the next test."""
    cols = (np.arange(water.shape[1]) + 0.5 - x) * 30
    widths = 30 * water.sum(axis=1)
    primary = water & (abs(cols) >= 90)
    return {
        "width": float(np.median(widths)),
        "through": cross(primary, False),
        "diagonal": cross(primary, True),
        "far": cross(water & (abs(cols) >= 300), False),
        "unmapped": cross(primary & ~layers["joint"][r], False),
        "west": cross(water & (abs(cols + 300) >= 90), False),
        "east": cross(water & (abs(cols - 300) >= 90), False),
        "side_w": cross(water & (cols <= -90), False),
        "side_e": cross(water & (cols >= 90), False),
    }


def bounds(v, layers, x, y, band, length):
    mask = v["ok"] if band == "flag" else v["joint"]
    r = abs((np.arange(mask.shape[0]) + 0.5 - y) * 30) <= length / 2
    assert r.sum() == length // 30
    lo = mask[r] & v[band][r]
    hi = ~mask[r] | v[band][r]
    low = field(lo, layers, x, r)
    high = field(hi, layers, x, r)
    assert all(low[k] <= high[k] for k in low)
    state = {}
    for w in (150, 300, 600):
        state[str(w)] = (
            True if low["width"] >= w else False if high["width"] < w else None
        )
    for k in low:
        if k != "width":
            state[k] = low[k] if low[k] == high[k] else None
    return {
        "coverage": float(mask[r].mean()),
        "width": [low["width"], high["width"]],
        "states": state,
    }


def score(rows, level, driver, scale=1.0):
    counts = [0] * 4
    supported = []
    for day, state, info in rows:
        q = info[driver]
        if q is None:
            continue
        counts[int(state) * 2 + int(q * scale >= level)] += 1
        supported.append((day, state, q))
    wet = [q for _, s, q in supported if s]
    dry = [q for _, s, q in supported if not s]
    return {
        "n": len(supported),
        "counts": counts,
        "errors": counts[1] + counts[2],
        "maximum_dry": max(dry) if dry else None,
        "minimum_wet": min(wet) if wet else None,
    }


def evaluate(events, level, kind, band, length):
    data = []
    unresolved = []
    for day, row in events.items():
        if band not in row["states"]:
            continue
        support = row["states"][band][str(length)]
        state = support["states"][kind]
        if support["coverage"] < 0.65 or state is None:
            unresolved.append(day)
        else:
            data.append((day, state, row["history"]))
    metrics = {k: score(data, level[k], "q") for k in ("single", "opening", "pair")}
    metrics.update({k: score(data, level["opening"], k) for k in ("q3", "q7")})
    for factor in (0.9, 1.1):
        metrics[str(factor)] = score(data, level["opening"], "q", factor)
    for key, slope in [("rising", 1), ("falling", -1)]:
        subset = [
            x for x in data if x[2]["delta"] is not None and slope * x[2]["delta"] > 0
        ]
        metrics[key] = score(subset, level["opening"], "q")
    return {"unresolved": unresolved, "metrics": metrics}


def run(source, target, boundary, out):
    photos, layers, (x, y) = scenes(source, target, boundary)
    thresholds = priors()
    events = {}
    for day, v in sorted(photos.items()):
        if not v["daily"]:
            continue
        trial = {
            band: {
                str(length): bounds(v, layers, x, y, band, length)
                for length in (300, 600)
            }
            for band in ("flag", "nir", "swir")
            if band in v
        }
        events[day] = {"sensor": v["sensor"], "history": v["daily"], "states": trial}
        f = trial["flag"]["300"]
        print(
            day,
            round(v["daily"]["q"], 1),
            round(v["daily"]["delta"] or 0),
            round(f["coverage"], 2),
            f["width"],
            [f["states"][k] for k in ("through", "unmapped", "side_w", "side_e")],
        )
    kinds = next(iter(events.values()))["states"]["flag"]["300"]["states"]
    scores = {
        band: {
            str(l): {
                kind: evaluate(events, thresholds, kind, band, l) for kind in kinds
            }
            for l in (300, 600)
        }
        for band in ("flag", "nir", "swir")
    }
    for kind, s in scores["flag"]["300"].items():
        print(kind, s["metrics"]["opening"])
    save(out / "belt.json", {"events": events, "scores": scores, "priors": thresholds})


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    run(*map(Path, sys.argv[1:]))
