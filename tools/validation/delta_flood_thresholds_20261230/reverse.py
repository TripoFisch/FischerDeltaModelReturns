"""Out-of-year, out-of-camera paired support at the station."""

import sys
from pathlib import Path

import numpy as np
from checksources import priors, save, scenes
from corridor import optimize


def trial(photos, day, x, y):
    test = photos[day]
    train = {
        d: r
        for d, r in photos.items()
        if d[:4] != day[:4] and r["sensor"] != test["sensor"]
    }
    assert len(train) >= 2
    valid = np.sum([r["ok"] for r in train.values()], axis=0)
    wet = np.sum([r["ok"] & r["flag"] for r in train.values()], axis=0)
    rates = np.divide(wet, valid, out=np.zeros_like(wet, dtype=float), where=valid > 0)
    p = optimize(rates, x, 10)
    rows = np.flatnonzero(abs(np.arange(len(p)) + 0.5 - y) <= 5)
    rr = np.repeat(rows, 2)
    a = np.column_stack([p[rows] - 1, p[rows]]).ravel()
    controls = {str(k): a + k for k in (-10, -3, 3, 10)}
    controls["gauge"] = np.tile([round(x) - 1, round(x)], len(rows))
    checks = {}
    for key in ("flag", "nir", "swir"):
        if key not in test:
            continue
        mask = test["ok"] if key == "flag" else test["joint"]
        w = test[key]
        counts = {}
        for alt, b in controls.items():
            good = mask[rr, a] & mask[rr, b]
            counts[alt] = [
                int(good.sum()),
                int((good & w[rr, a]).sum()),
                int((good & w[rr, b]).sum()),
            ]
        checks[key] = counts
    return {
        "sensor": test["sensor"],
        "dx": (int(p[int(y)]) - x) * 30,
        "checks": checks,
        "training": sorted(train),
        "n": len(rr),
    }


def summary(values, band):
    scores = {}
    for name in ("gauge", "-10", "-3", "3", "10"):
        vv = [
            r["checks"][band][name]
            for r in values
            if r["checks"][band][name][0] >= 0.5 * r["n"]
        ]
        score = [(a - b) / n for n, a, b in vv]
        scores[name] = {
            "n": len(score),
            "mean": float(np.mean(score)) if score else None,
            "wins": sum(e > 0 for e in score),
            "losses": sum(e < 0 for e in score),
        }
    return scores


def run(source, target, boundary, out):
    photos, _, (x, y) = scenes(source, target, boundary)
    q = priors()
    records = {
        d: trial(photos, d, x, y)
        for d, r in sorted(photos.items())
        if r["daily"] and r["daily"]["q"] <= q["single"]
    }
    print(
        [
            (d, r["sensor"], round(r["dx"], 1), r["checks"]["flag"]["gauge"])
            for d, r in records.items()
        ]
    )
    tests = {
        s: {
            b: summary([r for r in records.values() if r["sensor"] == s], b)
            for b in (["flag"] if s == "L5" else ["flag", "nir", "swir"])
        }
        for s in ("L5", "L7")
    }
    print(tests)
    save(out / "reverse.json", {"records": records, "results": tests})


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    run(*map(Path, sys.argv[1:]))
