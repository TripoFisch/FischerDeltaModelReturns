"""Forecast local daily means on identical dates. Keep all three stations independent."""
from collections import defaultdict
from datetime import date, timedelta
from math import ceil, exp, fsum, sqrt
from statistics import fmean

import numpy as np

from thermometers import HERE, SEASONS, SITES, fishing, read, save

EARLY = range(2010, 2020)
LATE = range(2021, 2026)
LEADS = range(1, 15)
BANDS = {"1-3": (1, 3), "4-7": (4, 7), "8-14": (8, 14)}
METHODS = ("held", "seasonal", "fixed", "fitted")
EPOCH = date(2001, 1, 1)


def season(d):
    return next(k for k, months in SEASONS.items() if d.month in months)


def calendar_day(d):
    day = 28 if (d.month, d.day) == (2, 29) else d.day
    return (date(2001, d.month, day) - EPOCH).days


def regular(means):
    """Equal weight for each supported year, handling the December–January boundary."""
    assert all(d.year in EARLY for d in means)
    result = {}
    by_day = defaultdict(list)
    for d, value in means.items():
        by_day[calendar_day(d)].append((d.year, value))
    for i in range(365):
        by_year = defaultdict(list)
        for j in range(i - 7, i + 8):
            for y, value in by_day[j % 365]:
                by_year[y].append(value)
        supported = [fmean(v) for v in by_year.values() if len(v) >= 7]
        if len(supported) >= 6:
            result[i] = fmean(supported)
    return result


def origins(years, step):
    for y in years:
        d = date(y, 1, 5)
        while d <= date(y, 12, 16):
            yield d
            d += timedelta(days=step)


def recent(hours, normal, origin, delay):
    """Origin at 23 UTC. All signals are calculated before reading target observations."""
    t = origin.toordinal() * 24 + 23 - delay
    keep = [h for h in range(t, t - 72, -1) if h in hours]
    if len(keep) < 58 or keep[0] < t - 2 or keep[18] <= t - 24:
        return None
    dates = [h // 24 for h in keep]
    if any(i not in normal for i in dates):
        return None
    departure = fmean(hours[h] - normal[h // 24] for h in keep)
    return hours[keep[0]], keep[0], departure


def inputs(archive):
    hours, obs = {}, {}
    for key, values in archive.items():
        d = date.fromisoformat(key)
        assert len(values) == 24
        present = []
        for h, v in enumerate(values):
            if v is not None:
                hours[d.toordinal() * 24 + h] = v
                present.append(v)
        if len(present) >= 20:
            obs[d] = fmean(present)
    climatology = regular({d: v for d, v in obs.items() if d.year in EARLY})
    normal = {d.toordinal(): climatology[calendar_day(d)] for d in map(date.fromisoformat, archive)
              if calendar_day(d) in climatology}
    return hours, normal, obs


def learn(data, delay):
    hours, normal, obs = data
    pairs = defaultdict(list)
    for start in origins(EARLY, 1):
        state = recent(hours, normal, start, delay)
        if state is None:
            continue
        key = season(start + timedelta(days=1))
        for lead in LEADS:
            d = start + timedelta(days=lead)
            assert d.year in EARLY
            if d in obs and d.toordinal() in normal:
                pairs[key, lead].append((d.year, state[2], obs[d] - normal[d.toordinal()]))
    out = {}
    for key in SEASONS:
        out[key] = {}
        for lead in LEADS:
            rows = pairs[key, lead]
            years = sorted({y for y, x, z in rows})
            assert len(rows) >= 100 and len(years) >= 5
            denom = fsum(x * x for y, x, z in rows)
            assert denom > 0
            slope = fsum(x * z for y, x, z in rows) / denom
            out[key][str(lead)] = dict(n=len(rows), years=years, coefficient=min(1.0, max(0.0, slope)))
    return out


def predict(state, start, normal, fitted):
    held, last, anomaly = state
    label = season(start + timedelta(days=1))
    for lead in LEADS:
        d = start + timedelta(days=lead)
        target = d.toordinal()
        if target not in normal:
            continue
        climate = normal[target]
        fixed = exp(-(target * 24 + 12 - last) / (24 * 14))
        p = [held, climate, climate + anomaly * fixed, climate + anomaly * fitted[label][str(lead)]["coefficient"]]
        yield d, p


def evaluate(data, delay, fitted, rule):
    hours, normal, obs = data
    failed = []
    starts = {key: {str(y): 0 for y in LATE} for key in SEASONS}
    groups = defaultdict(list)
    for d in origins(LATE, 7):
        state = recent(hours, normal, d, delay)
        if not state:
            failed.append([str(d), "inputs"])
            continue
        forecast = list(predict(state, d, normal, fitted))
        if len(forecast) < 14 or any(t not in obs for t, _ in forecast):
            failed.append([str(d), "targets"])
            continue
        label = season(forecast[0][0])
        starts[label][str(d.year)] += 1
        for i, (t, p) in enumerate(forecast, 1):
            band = next(k for k, (a, b) in BANDS.items() if a <= i <= b)
            for key in (str(i), band, label, f"{d.year}-{band}"):
                groups[key].append((t, obs[t], p))
    scores = {key: score(rows, rule) for key, rows in groups.items()}
    result = dict(delay=delay, excluded=failed, starts=starts, fit=fitted, scores=scores)
    result["decisions"] = {name: decision(result, name) for name in METHODS[1:]}
    return result


def score(rows, rule):
    z = np.array([[obs, *p] for d, obs, p in rows])
    factors = fishing.band_score(z, rule["temperature_bands"], True, "temperature_bands")
    n = len(rows)
    result = dict(n=n, unique=len({d for d, obs, p in rows}))
    for i, name in enumerate(METHODS, 1):
        err = sorted(map(float, z[:, i] - z[:, 0]))
        result[name] = dict(bias=fmean(err), rmse=sqrt(fmean(e * e for e in err)),
                            p10=err[ceil(0.1 * n) - 1], p90=err[ceil(0.9 * n) - 1],
                            wrong=int(np.count_nonzero(factors[:, 0] != factors[:, i])))
    return result


def decision(result, name):
    scores = result["scores"]
    failures = []
    for key, years in result["starts"].items():
        if sum(n >= 6 for n in years.values()) < 3:
            failures.append(key + " coverage")
    for other in (["held", "fixed"] if name == "fitted" else ["held"]):
        for key in BANDS:
            if key not in scores:
                failures.append(key + " missing")
                continue
            trial, ref = scores[key][name], scores[key][other]
            if trial["rmse"] > 0.95 * ref["rmse"] or ref["rmse"] == 0:
                failures.append(key + " error vs " + other)
            if trial["wrong"] > ref["wrong"]:
                failures.append(key + " bands vs " + other)
            annual = [scores[f"{y}-{key}"] for y in LATE if f"{y}-{key}" in scores]
            if 2 * sum(g[name]["rmse"] < g[other]["rmse"] for g in annual) <= len(annual):
                failures.append(key + " years vs " + other)
        for label in list(map(str, LEADS)) + list(SEASONS):
            if label not in scores or scores[label][name]["rmse"] > 1.05 * scores[label][other]["rmse"]:
                failures.append(label + " vs " + other)
    return dict(passed=not failures, failures=failures)


def rounded(obj):
    if isinstance(obj, float):
        return round(obj, 8)
    if isinstance(obj, dict):
        return {k: rounded(v) for k, v in obj.items()}
    return obj


def calculate():
    sites = read(HERE / "stations.json")["hourly"]
    support = read(HERE / "support.json")["sites"]
    rule = fishing.load(HERE.parents[2] / "regions/ny-harbor")["hudson_striped_bass"]
    report = {}
    for site in SITES:
        assert support[site]["supported"]
        data = inputs(sites[site])
        for delay in (2, 6):
            model = learn(data, delay)
            report[f"{site}-{delay}"] = rounded(evaluate(data, delay, model, rule))
    return report


if __name__ == "__main__":
    result = calculate()
    save(HERE / "decay.json", result)
    for label, g in result.items():
        print(label, len(g["excluded"]), {m: len(v["failures"]) for m, v in g["decisions"].items()})
        for k in (*BANDS, "14"):
            scores = g["scores"][k]
            print(k, scores["n"], scores["unique"], [round(scores[m]["rmse"], 3) for m in METHODS],
                  [scores[m]["wrong"] for m in METHODS])
