"""Strictly prior temperature inputs and explicit same-time paired error ledgers."""

import json
import sys

import numpy as np

from heat_core import ALL, BUDGET, CONTROLS, EXCHANGE, diagnostics, predict
from pier_sources import ST, lock, read, save, sha
from stations import CREEK, DATES_BY_YEAR, PIERS, SEASON, YEARS, temperatures

TESTS = (
    "primary",
    "late_tie",
    "snapped",
    "native",
    "nearest",
    "six_hours",
    "stale",
    "inclusive",
)


def v(x):
    return round(float(x), 9)


def clock(data, j, pier, stress, empty):
    native = 240 if pier else 96
    n = 14 * native
    start = j * n
    values = data[:, 0].copy()
    if empty:
        values[start:] = np.nan
    if stress != "inclusive":
        values[data[:, 1] != 1] = np.nan
    if pier and stress != "native":
        minutes = [0, 18, 30, 48] if stress == "late_tie" else [0, 12, 30, 42]
        subset = (
            np.arange(14 * 24)[:, None] * 10 + np.array(minutes)[None] // 6
        ).ravel()
        day = 96
    else:
        subset = np.arange(n)
        day = native
    time = subset * (24.0 / native)
    earlier = time - 336.0
    train = values[start - n + subset]
    target = values[start + subset]
    if stress == "stale":
        train[earlier >= -0.75] = np.nan
    age = -earlier[np.isfinite(train)].max() if np.isfinite(train).any() else np.inf
    good = np.isfinite(train)
    recent = int(good[-day:].sum())
    ready = good.mean() >= 0.8 and recent >= 0.8 * day and 0.0 < age <= 1.0
    obs = int(np.isfinite(target).sum())
    if stress == "snapped":
        time = np.arange(len(time)) / 4.0
        earlier = time - 336
    stats = {
        "train": int(good.sum()),
        "recent": recent,
        "last_hours": v(age) if np.isfinite(age) else None,
        "eligible": bool(ready),
        "n_obs": obs,
        "score": bool(obs >= 0.8 * len(target)),
        "day": day,
    }
    assert earlier.max() < 0.0 and time.min() >= 0 and time.max() < 336
    return stats, (train, earlier, time), target


def amount(data, low, high, day):
    return {
        "hot": v(np.maximum(data - high, 0.0).sum() * 24 / day),
        "cold": v(np.maximum(low - data, 0.0).sum() * 24 / day),
        "above24": v(np.maximum(data - 24, 0.0).sum() * 24 / day),
    }


def segment(y, x, keep):
    delta = x[keep] - y[keep]
    if not len(delta):
        return {"n": 0, "sse": 0.0}
    return {
        "n": int(keep.sum()),
        "sse": v(delta @ delta),
        "bias": v(delta.mean()),
        "mae": v(abs(delta).mean()),
        "rmse": v(np.sqrt((delta @ delta) / len(delta))),
    }


def stats(train, target, fitted, day, primary):
    ok = np.isfinite(target)
    low, high = np.nanpercentile(train, [10, 90])
    bottom, top = np.nanpercentile(target, [10, 90])
    report = {}
    t = np.arange(len(ok))
    for key, x in fitted.items():
        row = report[key] = segment(target, x, ok)
        if primary:
            for part, test in (
                ("week2", t >= 7 * day),
                ("lastday", t >= 13 * day),
                ("low", target <= bottom),
                ("high", target >= top),
            ):
                row[part] = segment(target, x, ok & test)
            row["degree"] = amount(x[ok], low, high, day)
            raw = x - target
            daily = np.split(raw, 14)
            row["daily"] = [
                v(np.nanmean(e**2) ** 0.5) if np.isfinite(e).any() else None
                for e in daily
            ]
            row["mean_sse"] = v(
                sum(
                    np.nansum(e) ** 2 / np.isfinite(e).sum()
                    for e in daily
                    if np.isfinite(e).any()
                )
            )
    return report, amount(target[ok], low, high, day), [v(low), v(high)]


def one(series, site, idx, date, stress, lat, air, store):
    pier = site in PIERS
    support, domain, obs = clock(series, idx, pier, stress, False)
    row = {"support": support}
    if not support["eligible"]:
        return row
    day = support["day"]
    forecast, log = predict(date, lat, *domain, air, site, stress, day)
    hidden, again, empty = clock(series, idx, pier, stress, True)
    assert hidden["eligible"] and not np.isfinite(empty).any()
    test, other = predict(date, lat, *again, air, site, stress, day)
    assert log == other
    err = max(abs(test[k] - forecast[k]).max() for k in forecast)
    assert err == 0
    row["checks"] = {
        "hidden_C": v(err),
        "traces": len(forecast),
        "max_budget_C": max(v["max_error_C"] for v in log["budget"].values()),
    }
    if not support["score"]:
        return row
    primary = stress == "primary"
    methods, amounts, bounds = stats(domain[0], obs, forecast, day, primary)
    row["errors"] = methods
    if primary:
        row.update(log=log, exposure=amounts, limits=bounds)
        store[site + "_observed"] = obs
        store[site + "_forecast"] = np.stack([forecast[k] for k in ALL])
        store[site + "_hours"] = domain[-1]
        if not pier:
            name = "autumn" if date[:4] == "2016" else "repeated"
            previous = json.loads((SEASON / (name + ".json")).read_bytes())
            baseline = previous["issues"][date]["scenarios"]["primary"]["sites"][site][
                "methods"
            ]
            for key in CONTROLS:
                assert baseline[key]["n"] == methods[key]["n"]
                assert abs(baseline[key]["rmse"] - methods[key]["rmse"]) < 1.0e-7, key
    return row


def aggregate(rows, stress="primary", period=None):
    keep = [r[stress] for r in rows if "errors" in r[stress]]
    groups = {}
    if not keep:
        return groups
    for name in ALL:
        scores = [a["errors"][name] for a in keep]
        if period:
            scores = [s[period] for s in scores]
        count = sum(s["n"] for s in scores)
        if not count:
            continue
        sse = sum(s["sse"] for s in scores)
        table = groups[name] = {
            "n": count,
            "cases": len(scores),
            "rmse": v(np.sqrt(sse / count)),
            "bias": v(sum(s.get("bias", 0.0) * s["n"] for s in scores) / count),
            "mae": v(sum(s.get("mae", 0.0) * s["n"] for s in scores) / count),
        }
        if period is None and stress == "primary":
            table["mean_contribution"] = v(
                np.sqrt(sum(s["mean_sse"] for s in scores) / count)
            )
            table["degree"] = {
                k: v(
                    sum(
                        abs(t["degree"][k] - r["exposure"][k])
                        for t, r in zip(scores, keep, strict=True)
                    )
                )
                for k in ("hot", "cold", "above24")
            }
    return groups


def overview(records, sites):
    dates = sorted(records)
    flat = [v for entries in records.values() for v in entries.values()]
    summary = {k: aggregate(flat, k) for k in TESTS}
    summary["stages"] = {
        k: aggregate(flat, period=k) for k in ("week2", "lastday", "high", "low")
    }
    for group in (*sites, "2016", "2017"):
        same = [
            v
            for date, rows in records.items()
            for s, v in rows.items()
            if s == group or date[:4] == group
        ]
        summary[group] = aggregate(same)
        summary[group + "_week2"] = aggregate(same, period="week2")
    summary["leave_out"] = {
        date: aggregate(
            [v for d, entries in records.items() for v in entries.values() if d != date]
        )
        for date in dates
    }
    return summary


def best(summary, pool):
    if not summary["primary"]:
        return None
    return min(pool, key=lambda k: summary["primary"][k]["rmse"])


def run(group):
    assert group in ("creek", "piers")
    stage = "development" if group == "creek" else "transfer"
    identity = lock(stage)
    if group == "piers":
        earlier = read("development")
        assert earlier["core"] == lock("physics")
    forcing = read("forcing")
    locations = forcing["stations"]
    results = {}
    archive = {}
    sites = PIERS if group == "piers" else CREEK
    for year in YEARS:
        fields = temperatures(year, group)
        for j, date in enumerate(DATES_BY_YEAR[year], 1):
            air = forcing["cases"][date]
            samples = results[date] = {}
            vectors = {"order": np.array(ALL)}
            for site in sites:
                series = fields[site]
                lat = locations[site][1]
                samples[site] = {
                    q: one(series, site, j, date, q, lat, air, vectors) for q in TESTS
                }
            path = ST / "lab" / (group + "-" + date + ".npz")
            with path.open("xb") as out:
                np.savez_compressed(out, **vectors)
            archive[date] = {
                "file": path.name,
                "sha256": sha(path),
                "bytes": path.stat().st_size,
            }
            print(
                date,
                [v["primary"]["support"]["n_obs"] for v in samples.values()],
                flush=True,
            )
    summary = overview(results, sites)
    choices = {
        "controls": best(summary, CONTROLS),
        "physics": best(summary, BUDGET + EXCHANGE),
    }
    out = {
        "identity": identity,
        "core": lock("physics"),
        "diagnostics": diagnostics(),
        "results": results,
        "totals": summary,
        "archive": archive,
        "winners": choices,
        "plan": choices if group == "creek" else earlier["winners"],
    }
    save(stage + ".json", out)
    print(choices)
    for name in ALL:
        print(
            name,
            *[
                summary[k].get(name, {}).get("rmse")
                for k in ("primary", "2016", "2017")
            ],
        )


if __name__ == "__main__":
    run(sys.argv[1])
