"""Observed water fraction beside the measured channel and hydraulic drivers."""

from collections import Counter
import numpy as np
from scipy.optimize import isotonic_regression

from archives import BASE, digest, emit
from capacity import components, GRAVITY
from series import training
from shelfcalc import partitions


def monotone(a, b):
    x, i, n = np.unique(np.asarray(a), return_inverse=True, return_counts=True)
    assert len(a) >= 2 and len(x) >= 2
    y = isotonic_regression(np.bincount(i, weights=b) / n, weights=n).x
    assert (np.diff(y) >= 0).all()
    return x, y


def scalar(profile, x):
    a, b = profile
    return float(np.interp(x, a, b))


def inside(profile, x):
    return bool(profile[0][0] <= x <= profile[0][-1])


def fields(exclude):
    surveys = components()[0]
    rows = [
        r
        for t, r in surveys.items()
        if t[:4] < "2020" and t[:4] != exclude and r["positive"] and r["spill"] is None
    ]
    assert len(rows) >= 5
    h = [r["stage"] for r in rows]
    return {
        k: monotone(h, [r["main"][k] for r in rows])
        for k in ("energy", "area", "width")
    }


def energy(profile, r):
    h, q = r["stage"], r["discharge"]
    level, a, w = (scalar(profile[k], h) for k in ("energy", "area", "width"))
    assert min(a, w) > 0
    froude = q / (a * np.sqrt(GRAVITY * a / w))
    return dict(height=h, flow=q, energy=level, area=a, froude=float(froude))


def cases():
    data = training()
    parts, _, fixed = partitions()
    sides = parts["sides"]
    result = {}
    for k, row in data.items():
        out = result[k] = dict(
            sensor=row["sensor"], stage=row["stage"], discharge=row["discharge"]
        )
        for group, pixels in [
            ("north", sides == 0),
            ("south", sides == 1),
            ("all", sides >= 0),
        ]:
            area = pixels & ~fixed
            stats = out[group] = {}
            for op in ("qa", "spectral"):
                if op not in row:
                    continue
                view, wet = row[op]
                mask = area & view
                if mask.sum() < 0.65 * area.sum():
                    continue
                stats[op] = dict(
                    valid=int(mask.sum()),
                    wet=int((mask & wet).sum()),
                    fraction=float(wet[mask].mean()),
                )
    return result


def summarize(values):
    primary = np.asarray([r["height"] for r in values])
    out = {"dates": len(values)}
    for key in values[0]:
        e = np.asarray([r[key] for r in values])
        out[key] = dict(
            mae=float(e.mean()),
            mean_gain_no_best=float(
                ((primary - e).sum() - (primary - e).max()) / (len(e) - 1)
            )
            if len(e) > 1
            else None,
        )
    return out


def run():
    records = cases()
    out = dict(
        input=digest(BASE / "training.json"),
        sections=digest(BASE / "capacity.json"),
        observations=records,
        totals={},
        passing=[],
    )
    for year in sorted(set(k[:4] for k in records)):
        profile = fields(year)
        ph = {k: energy(profile, r) for k, r in records.items()}
        for k, r in records.items():
            if k[:4] != year:
                continue
            r["derived"] = ph[k]
            r["extrapolation"] = not inside(profile["energy"], r["stage"])
            for group in ("north", "south", "all"):
                use = [
                    j
                    for j, r2 in records.items()
                    if j[:4] != year and "qa" in r2[group]
                ]
                v = [records[j][group]["qa"]["fraction"] for j in use]
                fits = {key: monotone([ph[j][key] for j in use], v) for key in ph[k]}
                predicted = {
                    key: scalar(curve, ph[k][key]) for key, curve in fits.items()
                }
                predicted.update(
                    dry=0.0,
                    switch=float(r["discharge"] > 100),
                    median=float(np.median(v)),
                )
                entry = r[group]
                entry["estimates"] = predicted
                for op in ("qa", "spectral"):
                    if op not in entry:
                        continue
                    f = entry[op]["fraction"]
                    entry[op]["errors"] = {
                        tag: abs(value - f) for tag, value in predicted.items()
                    }
    for group in ("north", "south", "all"):
        section = out["totals"][group] = {}
        for subset in ("all", "modern", "older", "moderate", "high", "low"):
            used = [
                r[group]
                for k, r in records.items()
                if subset == "all"
                or (subset == "modern" and k[:4] >= "2015")
                or (subset == "older" and k[:4] < "2015")
                or (subset == "moderate" and 50 <= r["discharge"] <= 500)
                or (subset == "low" and r["discharge"] < 50)
                or (subset == "high" and r["discharge"] > 500)
            ]
            section[subset] = {}
            for op in ("qa", "spectral"):
                sets = [r[op]["errors"] for r in used if op in r]
                if sets:
                    section[subset][op] = summarize(sets)
    for driver in ("flow", "energy", "area", "froude"):
        ok = True
        for tag in ("qa", "spectral"):
            summary = out["totals"]["all"]
            comparison = summary["all"][tag]
            band = summary["moderate"][tag]
            ok &= (
                comparison[driver]["mae"] < comparison["height"]["mae"]
                and band[driver]["mae"] <= band["height"]["mae"]
            )
            ok &= comparison[driver]["mean_gain_no_best"] > 0.0
        if ok:
            out["passing"].append(driver)
    return out


if __name__ == "__main__":
    r = run()
    print(r["passing"], Counter(v["extrapolation"] for v in r["observations"].values()))
    for group, values in r["totals"]["all"].items():
        for op, stats in values.items():
            print(
                group,
                op,
                stats["dates"],
                {k: round(v["mae"] * 100, 2) for k, v in stats.items() if k != "dates"},
            )
    emit(r, "occupation")
