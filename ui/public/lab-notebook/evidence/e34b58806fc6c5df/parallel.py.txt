"""Independent integrated-width beds and a split using only supplied total flow."""

import sys
from pathlib import Path

import numpy as np
from bounded import season
from development import OLD
from identity import verify, write
from overflow import fit, route
from paired import combined
from rating import fit_rating
from scipy.optimize import nnls


def branch_bed(pairs, j, method, ordinary=()):
    # Additional low-water observations constrain geometry only. Preserve
    # the originally registered resistance fit on high-flow pairs.
    shape_data = pairs + (
        [{"level": r["level"], "parts": [r]} for r in ordinary] if j == 0 else []
    )

    h, a, w, q = np.asarray(
        [
            [
                v["level"],
                v["parts"][j]["area"],
                v["parts"][j]["width"],
                v["parts"][j]["flow"],
            ]
            for v in shape_data
        ]
    ).T
    assert min(a) > 0 and min(w) > 0
    lower = h - a / w
    if method == "box":
        z = np.array([np.median(lower)])
        widths = np.array([np.median(w)])
    else:
        base = min(lower) - np.max(a / w)
        z = np.unique(
            np.r_[
                np.linspace(base, min(h), 20, endpoint=False),
                np.linspace(min(h), max(h), 31, endpoint=False),
            ]
        )
        dy = h[:, None] - z[None, :]
        # Unitless weights are fractions of the median width. Fit the same
        # physical shelves to observed area and width, without negative land.
        m = np.vstack([dy > 0, np.maximum(dy, 0) * np.median(w) / np.median(a)])
        targets = np.r_[w / np.median(w), a / np.median(a)]
        if method == "smooth":
            m = np.vstack([m, np.diff(np.eye(len(z)), axis=0)])
            targets = np.r_[targets, np.zeros(len(z) - 1)]
        weights, _ = nnls(m, targets, maxiter=3000)
        keep = weights > 1.0e-10
        z, widths = z[keep], weights[keep] * np.median(w)
        assert len(z) > 0

    def shape(y):
        d = np.maximum(y - z, 0.0)
        width = float(widths[d > 0].sum())
        area = float(widths @ d)
        k = float(widths @ d ** (5 / 3))
        if method == "average" and width > 0:
            k = area * (area / width) ** (2 / 3)
        return k, area, width

    # Test every discontinuity explicitly before inverting a flow curve.
    jumps = [
        float(x) for x in z if shape(x - 1.0e-8)[0] > shape(x + 1.0e-8)[0] + 1.0e-6
    ]
    convey = np.asarray([shape(y)[0] for y in h[: len(pairs)]])
    assert min(convey) > 0
    factors = q[: len(pairs)] / convey
    return shape, {
        "weights": widths.tolist(),
        "bed": z.tolist(),
        "factor": float(np.median(factors)),
        "jumps": jumps,
    }


def model(train, method, ordinary=()):
    pairs = [v for v in train.values() if v["components"] == 2]
    beds = [branch_bed(pairs, j, method, ordinary) for j in (0, 1)]
    pars = [s[1] for s in beds]
    if method == "same":
        avg = float(np.mean([p["factor"] for p in pars]))
        for p in pars:
            p["factor"] = avg
    if any(p["jumps"] for p in pars):
        return None, pars

    def curve(y):
        values = [fn(y) for fn, _ in beds]
        qs = [k * p["factor"] for (k, _, _), p in zip(values, pars, strict=True)]
        return {
            "q": qs,
            "a": [x[1] for x in values],
            "w": [x[2] for x in values],
            "h": float(y),
        }

    def estimate(total):
        lo = min(min(p["bed"]) for p in pars)
        hi = max(max(p["bed"]) for p in pars) + 100.0
        assert sum(curve(lo)["q"]) == 0 and sum(curve(hi)["q"]) > total
        for _ in range(60):
            mid = (lo + hi) * 0.5
            if sum(curve(mid)["q"]) < total:
                lo = mid
            else:
                hi = mid
        pred = curve(hi)
        assert abs(sum(pred["q"]) - total) < 1.0e-7
        return pred

    return estimate, pars


def train_model(data):
    old = fit(data)
    prior = fit_rating(data)[2]
    models = {k: model(data, k) for k in ("box", "sparse", "smooth", "same", "average")}

    def predict(q):
        controls = route(old, q)
        results = {
            k: {"q": v[:2], "h": v[2]}
            for k, v in controls.items()
            if k in ("fraction", "direct", "main-open")
        }
        results.update(
            {k: {"h": v} for k, v in prior(q).items() if k in ("joined", "reference")}
        )
        for name, (f, _) in models.items():
            if f is not None:
                results[name] = f(q)
        for r in results.values():
            if "q" in r:
                assert min(r["q"]) >= 0 and abs(sum(r["q"]) - q) < 1.0e-7
        return results

    return predict, {
        "parameters": {k: v[1] for k, v in models.items()},
        "training": list(data),
    }


def scores(v):
    if not v:
        return {}
    scores = {}
    names = set.intersection(*(set(r["pred"]) for r in v))
    for k in sorted(names):
        pred = [r["pred"][k] for r in v]
        values = {}
        if pred[0]["h"] is not None:
            e = [p["h"] - r["level"] for p, r in zip(pred, v, strict=True)]
            values.update(
                stage_mae=float(np.mean(np.abs(e))), stage_bias=float(np.mean(e))
            )
        if v[0]["paired"] and "q" in pred[0]:
            e = [
                abs(p["q"][1] - r["parts"][1]["flow"])
                for p, r in zip(pred, v, strict=True)
            ]
            values.update(split_mae=float(np.mean(e)), max_split=float(max(e)))
        if "a" in pred[0]:
            for key, target in (("w", "width"), ("a", "area")):
                a = [abs(sum(p[key]) - r[target]) for p, r in zip(pred, v, strict=True)]
                values[target + "_mae"] = float(np.mean(a))
                if v[0]["paired"]:
                    values[target + "_arm_mae"] = [
                        float(
                            np.mean(
                                [
                                    abs(p[key][j] - r["parts"][j][target])
                                    for p, r in zip(pred, v, strict=True)
                                ]
                            )
                        )
                        for j in (0, 1)
                    ]
        scores[k] = values
    return {"n": len(v), "scores": scores}


def run(cache, out):
    verify(cache)
    data = combined(cache)
    pairs = {i: r for i, r in data.items() if r["components"] == 2}
    low = max(r["flow"] for r in data.values() if r["components"] == 1)
    high = min(r["flow"] for r in pairs.values())
    result = {"range": [low, high]}
    for k, tests in [("paired", pairs), ("earlier", OLD)]:
        fitted = {}
        records = {}
        for i, r in tests.items():
            fold = str(season(r)) if k == "paired" else "all"
            if fold not in fitted:
                train = {j: v for j, v in data.items() if str(season(v)) != fold}
                fitted[fold] = train_model(train)
            f, params = fitted[fold]
            assert i not in params["training"]
            records[i] = {
                "fold": fold,
                "flow": r["flow"],
                "level": r["level"],
                "area": r["area"],
                "width": r["width"],
                "rating": r["rating"],
                "aligned": r.get("aligned"),
                "paired": k == "paired",
                "parts": r.get("parts"),
                "pred": f(r["flow"]),
            }
        v = list(records.values())
        checks = {"all": v, "nonpoor": [r for r in v if r["rating"] != "Poor"]}
        if k == "paired":
            checks.update(
                aligned=[r for r in v if r["aligned"]],
                poor=[r for r in v if r["rating"] == "Poor"],
            )
            for fold in fitted:
                checks[fold] = [r for r in v if r["fold"] == fold]
        else:
            checks.update(
                low=[r for r in v if r["flow"] <= low],
                moderate=[r for r in v if low < r["flow"] < high],
                high=[r for r in v if r["flow"] >= high],
            )
        metrics = {name: scores(sub) for name, sub in checks.items()}
        result[k] = {
            "records": records,
            "metrics": metrics,
            "fits": {fold: p[1] for fold, p in fitted.items()},
        }
        print(
            k,
            [
                (
                    name,
                    rec["n"],
                    {
                        a: [
                            round(row[z], 3)
                            for z in ("stage_mae", "split_mae", "width_mae", "area_mae")
                            if z in row
                        ]
                        for a, row in rec["scores"].items()
                    },
                )
                for name, rec in metrics.items()
                if name in ["all", "moderate", "nonpoor", "high", "low", "aligned"]
            ],
        )
    write(out / "parallel.json", result)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    run(*map(Path, sys.argv[1:]))
