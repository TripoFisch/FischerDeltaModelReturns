"""Measure paired errors without replacing missing or rejected observations."""

from pathlib import Path

import numpy as np

from seasonal_clock import cases
from seasonal_inputs import (
    A8,
    DAY,
    HERE,
    SEASON,
    SITES,
    SL,
    N,
    lock,
    origin,
    put,
    read,
    sha,
    trial,
)
from seasonal_models import SPATIAL, STRESSES, predict, previous


def f(x):
    return round(float(x), 8)


def sums(y, v):
    mask = np.isfinite(y)
    x = (v - y)[mask]
    if not len(x):
        return {"n": 0}
    bias = np.mean(x)
    variance = np.var(x)
    sse = x @ x
    assert abs(sse / len(x) - variance - bias**2) < 1.0e-10
    return {
        "n": len(x),
        "sse": f(sse),
        "rmse": f(np.sqrt(sse / len(x))),
        "mae": f(np.mean(abs(x))),
        "bias": f(bias),
        "demeaned": f(np.sqrt(variance)),
    }


def tails(y, train):
    lo, hi = np.nanquantile(y, [0.10, 0.90])
    a, b = np.nanquantile(train, [0.10, 0.90])
    return {"low": f(lo), "high": f(hi), "cold": f(a), "hot": f(b)}


def exposure(y, limits):
    q = y[np.isfinite(y)]
    return {
        k: f(0.25 * np.maximum(sign * (q - limit), 0.0).sum())
        for k, sign, limit in (
            ("hot", 1, limits["hot"]),
            ("cold", -1, limits["cold"]),
            ("above24", 1, 24.0),
        )
    }


def evaluate(y, p, limits):
    score = sums(y, p)
    valid = np.isfinite(y)
    daily = []
    sse_mean = 0.0
    sse_within = 0.0
    for lo in range(0, N, DAY):
        mask = slice(lo, lo + DAY)
        u = sums(y[mask], p[mask])
        daily.append(u.get("rmse"))
        if u["n"]:
            d = (p - y)[mask]
            sse_mean += np.nanmean(d) ** 2 * u["n"]
            sse_within += np.nansum((d - np.nanmean(d)) ** 2)
    assert abs(sse_mean + sse_within - score["sse"]) < 1e-6
    score.update(
        daily=daily,
        first=sums(y[: 3 * DAY], p[: 3 * DAY]),
        middle=sums(y[3 * DAY : 7 * DAY], p[3 * DAY : 7 * DAY]),
        late=sums(y[7 * DAY :], p[7 * DAY :]),
        low=sums(y[y <= limits["low"]], p[y <= limits["low"]]),
        high=sums(y[y >= limits["high"]], p[y >= limits["high"]]),
        mean_sse=f(sse_mean),
        within_sse=f(sse_within),
        degree_hours=exposure(p[valid], limits),
    )
    return score


def windows(data, j, stress, conceal):
    z, inputs = {}, {}
    for site, (table, meta) in data.items():
        subset = table.copy()
        if conceal:
            subset[j * N :, 2] = np.nan
        a = trial.window(subset, j, stress)
        z[site] = a
        if a.support["train_ok"] and meta["clock"]["eligible"]:
            inputs[site] = previous(a)
    return z, inputs


def traces(data, j, source, stress):
    z, inputs = windows(data, j, stress, False)
    shown, diagnostics = predict(inputs, source, stress)
    hidden, short = windows(data, j, stress, True)
    duplicate, again = predict(short, source, stress)
    assert diagnostics == again and shown.keys() == duplicate.keys()
    peak = 0.0
    count = 0
    for site, all_methods in shown.items():
        assert all_methods.keys() == duplicate[site].keys()
        assert np.allclose(inputs[site].train, short[site].train, equal_nan=True)
        assert not np.isfinite(hidden[site].obs).any()
        for name, v in all_methods.items():
            peak = max(peak, float(abs(v - duplicate[site][name]).max()))
            count += 1
    assert peak < 1.0e-6
    return z, shown, {"traces": count, "max_change": peak, "paired": diagnostics}


def record(fields, values, site, stress, out):
    t = fields[site]
    result = {"support": t.support, "eligible": False}
    if site not in values or not t.support["test_ok"]:
        return result
    y = t.obs
    result.update(eligible=True, methods={})
    limits = tails(y, t.train)
    out[site + "_" + stress + "_obs"] = y
    if stress == "primary":
        result.update(
            thresholds=limits,
            degree_hours=exposure(y, limits),
            day_n=[int(np.isfinite(d).sum()) for d in np.split(y, 14)],
            mean=f(np.nanmean(y)),
            std=f(np.nanstd(y)),
        )
    for k, p in values[site].items():
        if stress == "primary":
            row = evaluate(y, p, limits)
        else:
            row = sums(y, p)
            row["late"] = sums(y[7 * DAY :], p[7 * DAY :])
        result["methods"][k] = row
        out[site + "_" + stress + "_" + k] = p
    return result


def contrast(rows, z, forecast):
    if not all(rows[s]["eligible"] for s in SITES):
        return {}
    use = set(forecast[A8]).intersection(forecast[SL])
    target = z[A8].obs - z[SL].obs
    ok = np.isfinite(target)
    if ok.sum() < 0.8 * N:
        return {"n": int(ok.sum()), "methods": {}}
    return {
        "n": int(ok.sum()),
        "methods": {
            k: sums(target, forecast[A8][k] - forecast[SL][k])
            for k in sorted(use)
            if k in (*SPATIAL, "last", "day", "mixed_relax", "fortnight24")
        },
    }


def run(year):
    stage = SEASON[year]
    if stage == "spring":
        old = read("autumn")
        assert old["frozen"] == lock("hypotheses.sha256")
    source = read("forcing")
    result = {
        "frozen": lock("hypotheses.sha256"),
        "identity": lock(stage + ".sha256"),
        "year": year,
        "issues": {},
    }
    data = cases(year, True)
    for launch in (1, 2):
        date = origin(year, launch)
        climate = source["cases"][date]
        issue = result["issues"][date] = {"scenarios": {}}
        out = {}
        for stress in STRESSES:
            z, forecast, details = traces(data, launch, climate, stress)
            table = {s: record(z, forecast, s, stress, out) for s in SITES}
            case = issue["scenarios"][stress] = {
                "sites": table,
                "checks": details,
                "contrast": contrast(table, z, forecast),
            }
            if stress == "primary":
                print(
                    date,
                    "supported stations",
                    sum(r["eligible"] for r in table.values()),
                    "models",
                    case["checks"]["traces"],
                )
        private = HERE / "lab" / ("temperature-" + date + ".npz")
        with private.open("xb") as fobj:
            np.savez_compressed(fobj, **out)
        issue["private"] = {
            "file": private.name,
            "bytes": private.stat().st_size,
            "sha256": sha(private.read_bytes()),
        }
    put(Path(stage + ".json"), result)


if __name__ == "__main__":
    import sys

    assert sys.argv[1:] in (["2016"], ["2017"])
    run(int(sys.argv[1]))
