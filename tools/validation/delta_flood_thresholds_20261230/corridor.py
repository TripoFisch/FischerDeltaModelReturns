"""Spatial evidence at a wet crossing, without fitting a hydraulic channel."""

import sys
from pathlib import Path

import numpy as np
from checksources import priors, save, scenes

DELTAS = (-10, -3, 0, 3, 10)


def optimize(freq, x, radius):
    """Maximum-frequency two-column path with at most one shift per row."""
    n, w = freq.shape
    choices = np.arange(1, w)
    score = freq[:, :-1] + freq[:, 1:]
    # Ties favor short paths close to the gauge. No parameters fit to L7.
    score -= 1.0e-10 * np.abs(choices - x)
    score[:, np.abs(choices - x) > radius] = -np.inf
    assert np.isfinite(score).any(axis=1).all()
    state = score[0].copy()
    pointers = []
    for y in range(1, n):
        p = np.pad(state, 1, constant_values=-np.inf)
        valid = np.array([p[:-2] - 1.0e-10, p[1:-1], p[2:] - 1.0e-10])
        pointers.append(valid.argmax(axis=0) - 1)
        state = score[y] + valid.max(axis=0)
    col = int(state.argmax())
    indices = [col + 1]
    for prev in pointers[::-1]:
        col += int(prev[col])
        indices.append(col + 1)
    path = np.array(indices[::-1])
    assert len(path) == n and max(abs(np.diff(path))) <= 1
    return path


def nearest(mask, x):
    # No interpolation across absent lines. A jump is a diagnostic only.
    columns = np.arange(mask.shape[1]) + 0.5
    j = np.where(mask, np.abs(columns - x), np.inf).argmin(axis=1)
    choice = np.where(j + 0.5 > x, j, j + 1)
    return np.where(mask.any(axis=1), choice, -1)


def paths(year, photos, layers, x, y):
    train = {
        day: v for day, v in photos.items() if v["sensor"] == "L5" and day[:4] != year
    }
    assert len(train) >= 2
    counts = np.sum([r["ok"] for r in train.values()], axis=0)
    wet = np.sum([r["flag"] & r["ok"] for r in train.values()], axis=0)
    freq = np.divide(wet, counts, out=np.zeros(wet.shape), where=counts > 0)
    result = {
        "gauge": np.full(len(freq), round(x)),
        "physical": nearest(layers["channel"], x),
        "flow": nearest(layers["flow"], x),
        "free": optimize(freq, x, 38),
        "local": optimize(freq, x, 10),
    }
    details = {}
    for name, path in result.items():
        candidate = (np.abs(np.arange(len(path)) + 0.5 - y) <= 5) & (path >= 0)
        assert candidate.any()
        jumps = (path[:-1] > 0) & (path[1:] > 0) & (abs(np.diff(path)) > 1)
        details[name] = {
            "dx_at_station": 30 * (int(path[int(y)]) - x) if path[int(y)] > 0 else None,
            "dx_range": (
                30 * (np.array([path[candidate].min(), path[candidate].max()]) - x)
            ).tolist(),
            "jumps": int(jumps.sum()),
            "missing": int(sum(path < 0)),
            "centers": path.tolist(),
        }
    return result, {
        "training": sorted(train),
        "paths": details,
        "unseen": int(sum((counts == 0).ravel())),
    }


def supports(paths, n, w, y, strip):
    r = np.arange(n)
    extent = abs(r + 0.5 - y) <= 5 if strip else np.ones(n, bool)
    for p in paths.values():
        extent &= (p >= 11) & (p <= w - 11)
    rr = np.repeat(r[extent], 2)
    assert len(rr) > 0
    cols = {
        name: np.column_stack((p[extent] - 1, p[extent])).ravel()
        for name, p in paths.items()
    }
    return rr, cols


def score(photo, geometry, x, y):
    n, w = photo["flag"].shape
    row = {"daily": photo["daily"]}
    for scale in ("near", "full"):
        rr, cols = supports(geometry, n, w, y, scale == "near")
        row[scale] = {}
        for mask in ("flag", "nir", "swir"):
            good = photo["joint"]
            wet = photo[mask]
            pairs = {
                (name, delta): cc + delta
                for name, cc in cols.items()
                for delta in DELTAS
            }
            # Enforce exactly the same row and side of each 60 m strip.
            matched = np.logical_and.reduce([good[rr, c] for c in pairs.values()])
            valid = len(rr)
            m = int(matched.sum())
            result = {}
            for (name, delta), c in pairs.items():
                ok = good[rr, c]
                result.setdefault(name, {})[str(delta)] = [
                    int(ok.sum()),
                    int((ok & wet[rr, c]).sum()),
                    int((matched & wet[rr, c]).sum()),
                ]
            row[scale][mask] = {"all": valid, "joint": m, "counts": result}
    return row


def summary(data):
    q = priors()
    output = {}
    for group in ("low", "high", "no_flow", "all"):
        rows = [
            v
            for v in data.values()
            if group == "all"
            or (group == "no_flow" and not v["daily"])
            or (
                v["daily"]
                and (
                    (group == "low" and v["daily"]["q"] <= q["single"])
                    or (group == "high" and v["daily"]["q"] >= q["pair"])
                )
            )
        ]
        output[group] = {}
        for scale in ("near", "full"):
            output[group][scale] = {}
            for mask in ("flag", "nir", "swir"):
                values = [r[scale][mask] for r in rows]
                matched = [v for v in values if v["joint"] >= 0.5 * v["all"]]
                result = {}
                for name in values[0]["counts"]:
                    samples = {}
                    for delta in DELTAS:
                        key = str(delta)
                        eligible = [
                            v
                            for v in values
                            if v["counts"][name][key][0] >= 0.5 * v["all"]
                        ]
                        raw = [
                            v["counts"][name][key][1] / v["counts"][name][key][0]
                            for v in eligible
                        ]
                        joint = [
                            v["counts"][name][key][2] / v["joint"] for v in matched
                        ]
                        samples[key] = [
                            len(raw),
                            float(np.mean(raw)) if raw else None,
                            float(np.mean(joint)) if joint else None,
                        ]
                    result[name] = samples
                output[group][scale][mask] = {
                    "n": len(values),
                    "matched": len(matched),
                    "rates": result,
                }
    return output


def run(source, target, boundary, out):
    photos, layers, (x, y) = scenes(source, target, boundary)
    tests = {day: r for day, r in photos.items() if r["sensor"] == "L7"}
    info = {}
    scores = {}
    for year in ("2006", "2011"):
        p, report = paths(year, photos, layers, x, y)
        print(
            year,
            [
                (name, round(v["dx_at_station"], 1), v["jumps"], v["missing"])
                for name, v in report["paths"].items()
            ],
        )
        info[year] = report
        for day, r in tests.items():
            if day[:4] == year:
                scores[day] = score(r, p, x, y)
    rates = summary(scores)
    for group in ("low", "high", "all"):
        for window in ("near", "full"):
            flags = rates[group][window]["flag"]
            print(
                group,
                window,
                flags["n"],
                flags["matched"],
                {
                    n: [
                        round(v[2], 2) if v[2] is not None else None for v in a.values()
                    ]
                    for n, a in flags["rates"].items()
                },
            )
    save(
        out / "paths.json",
        {
            "anchor_pixels": [x, y],
            "delta": DELTAS,
            "splits": info,
            "scores": scores,
            "summary": rates,
        },
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    run(*map(Path, sys.argv[1:]))
