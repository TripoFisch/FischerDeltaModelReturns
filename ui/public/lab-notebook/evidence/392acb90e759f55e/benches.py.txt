"""Invert conveyance with a withheld year's flow only."""

import itertools
import json
import math
import sys
from pathlib import Path

import numpy as np
from score import save
from sections import rectangle

P = 5 / 3
D = Path(__file__).resolve().parent


def parts(depth, b, c, h):
    return np.stack(
        [b * np.maximum(depth, 0.0) ** P, c * np.maximum(depth - h, 0.0) ** P], axis=-1
    )


def solve(q, b, c, h, scale):
    def rating(y):
        return scale[0] * b * y**P + scale[1] * c * max(0.0, y - h) ** P

    lower = 0.0
    upper = (q / (b * scale[0])) ** (1 / P) * 1.001
    for _ in range(60):
        mid = 0.5 * (lower + upper)
        if rating(mid) < q:
            lower = mid
        else:
            upper = mid
    y = 0.5 * (lower + upper)
    assert abs(rating(y) - q) < 1e-7
    area = b * y + c * max(0.0, y - h)
    return [b + c * (y > h), area, q / area]


def fit(training):
    q, w, a, h = np.array(
        [[r[k] for k in ("flow", "width", "area", "level")] for r in training]
    ).T
    inner = np.sort(w)
    cut = np.diff(np.log(inner)).argmax()
    low = w <= inner[cut]
    b = float(np.median(w[low]))
    c = float(np.median(w[~low]) - b)
    base = float(np.median(h[low] - a[low] / b))
    edge = float(np.median((h[~low] * (b + c) - b * base - a[~low]) / c))
    bench = math.sqrt(a[low].max() * a[~low].min()) / b
    assert min(b, c, edge - base, bench) > 0
    result = {}
    width = float(np.median(w))
    single = float(np.exp(np.mean(np.log(q / (width * (a / width) ** P)))))
    result["one"] = (width, 0.0, 0.0, [single, single])
    estimates = {}
    for name, diff in [("level", edge - base), ("area", bench)]:
        depth = (
            h - base
            if name == "level"
            else np.where(a <= b * diff, a / b, (a + c * diff) / (b + c))
        )
        design = parts(depth, b, c, diff)
        assert np.all(depth > 0)
        factor = float(np.exp(np.mean(np.log(q / design.sum(axis=1)))))
        result[name] = (b, c, diff, [factor, factor])
        comp = np.linalg.lstsq(design / q[:, None], np.ones(len(q)), rcond=None)[0]
        estimates[name] = comp.tolist()
        if np.min(comp) > 0:
            result[name + "-split"] = (b, c, diff, comp.tolist())
    coeff = [np.polyfit(np.log(q), np.log(t), 1).tolist() for t in (w, a)]
    return {
        "fits": result,
        "raw_split": estimates,
        "empirical": coeff,
        "base": base,
        "edge": edge,
        "observed_low": int(low.sum()),
        "observed_high": int((~low).sum()),
    }


def predict(fit, q):
    y = {k: solve(q, *v) for k, v in fit["fits"].items()}
    w, a = [math.exp(m * math.log(q) + c) for m, c in fit["empirical"]]
    y["empirical"] = [w, a, q / a]
    y["wide"] = rectangle(q)
    return y


def checked(r):
    return (
        abs(r["channel_discrepancy"]) / r["flow"] <= 0.02
        and abs(r["area_velocity_discrepancy_pct"]) <= 2
    )


def run(rows):
    outputs = {}
    fits = {}
    for yr in ("1998", "2006", "2011"):
        train = {i: r for i, r in rows.items() if r["local"][:4] != yr}
        fitrow = fit(list(train.values()))
        fits[yr] = {"training": list(train), "geometry": fitrow}
        for i, r in rows.items():
            if r["local"][:4] == yr:
                q = r["flow"]
                preds = predict(fitrow, q)
                outputs[i] = {
                    "year": yr,
                    "truth": [r["width"], r["area"], r["velocity"]],
                    "predicted": preds,
                }
    metrics = {}
    for season in ("all", "1998", "2006", "2011"):
        bymodel = {}
        support = [r for r in outputs.values() if season in ("all", r["year"])]
        for key in sorted(set.union(*(set(r["predicted"]) for r in support))):
            pairs = np.array(
                [
                    (r["truth"], r["predicted"][key])
                    for r in support
                    if key in r["predicted"]
                ]
            )
            truth = pairs[:, 0]
            values = pairs[:, 1]
            assert np.min(pairs) > 0
            bymodel[key] = {
                "n": len(values),
                "absolute": np.mean(abs(values - truth), axis=0).tolist(),
                "log": np.mean(abs(np.log(values / truth)), axis=0).tolist(),
            }
        metrics[season] = bymodel
    return {"metrics": metrics, "folds": fits, "tests": outputs}


def check(source, out):
    rows = json.loads((source / "sections.json").read_bytes())["records"]
    pairs = {}
    for i, j in itertools.combinations(sorted(rows), 2):
        p, q = rows[i], rows[j]
        if p["local"][:4] != q["local"][:4]:
            continue
        if q["level"] < p["level"]:
            p, q = q, p
        slope = (q["area"] - p["area"]) / (q["level"] - p["level"])
        pairs[i + "/" + j] = {
            "dA_dh": slope,
            "lower": p["width"],
            "upper": q["width"],
            "inside": p["width"] <= slope <= q["width"],
            "same_position_known": p["distance"] != ""
            and p["distance"] == q["distance"]
            and p["direction"] == q["direction"],
        }
    save(
        out,
        "geometry.json",
        {
            "secants": pairs,
            "all": run(rows),
            "closure": run({i: v for i, v in rows.items() if checked(v)}),
        },
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    check(D, Path(sys.argv[1]))
