"""Train two nested heat predictors on past years only, then score both at Longview."""
from collections import defaultdict
from math import exp
from statistics import fmean

import numpy as np

import paired_sources as src
from paired_sources import DAY, H, HERE, read, save, start, unpack
from longview import DAYS, combine
from thermal_changes import WINDOWS

BANDS = WINDOWS | {"4-7": (4, 7)}
METHODS = ("held", "seasonal", "memory", "local", "upstream")
LEADS = range(1, 15)


def calendar(records, years):
    """Mean within each year first so a sparse year cannot dominate a date."""
    assert min(years) >= 2014 and max(years) <= 2021
    samples = [records[str(y)]["hours"] for y in years]
    n = len(samples[0])
    assert all(len(row) == n for row in samples)
    hourly = {}
    for i in range(n):
        indices = [j for j in range(i - 72, i + 73, 24) if 0 <= j < n]
        means = []
        for row in samples:
            values = [row[j] for j in indices if row[j] is not None]
            if len(values) >= 3:
                means.append(fmean(values))
        if len(means) >= 4:
            hourly[i * H] = fmean(means)
    return hourly


def signal(data, normal, cutoff):
    """The only path for recent thermometer values into any predictor."""
    times = [cutoff - i * H for i in range(72) if cutoff - i * H in data]
    if not src.recent(data, cutoff)["usable"] or not all(t in normal for t in times):
        return None
    now = [data[t] - normal[t] for t in times if t > cutoff - DAY]
    prior = [data[t] - normal[t] for t in times if t <= cutoff - DAY]
    return dict(last=times[0], held=data[times[0]], mean=fmean(now + prior),
                features=[fmean(now), fmean(now) - fmean(prior)])


def prepare(stations, normals, year, cycle, delay):
    features = []
    for index, (site, climate) in enumerate(zip(stations, normals)):
        y = site[str(year)]
        normal = {y["begin"] + dt: v for dt, v in climate.items()}
        data = unpack(y)
        state = signal(data, normal, cycle - delay * H)
        if not state:
            return None
        features.extend(state["features"])
        if index == 0:
            down, local, memory = data, normal, state
    target = range(cycle + H, cycle + 14 * DAY + H, H)
    if not all(t in local for t in target):
        return None
    rows = defaultdict(list)
    for t in target:
        rows[(t - cycle - H) // DAY + 1].append((t, local[t], down.get(t)))
    if min(sum(y is not None for _, __, y in rows[d]) for d in LEADS) < 20:
        return None
    return dict(cycle=cycle, year=year, features=features, state=memory, rows=rows)


def fit(samples):
    """One target per start and lead day. Solve all 14 right-hand sides together."""
    years = sorted({s["year"] for s in samples})
    assert len(samples) >= 60 and len(years) >= 4 and max(years) <= 2021
    targets = np.array([[fmean(y - clim for _, clim, y in s["rows"][d] if y is not None) for d in LEADS] for s in samples])
    info = dict(n=len(samples), years=years)
    for name, size in (("local", 2), ("upstream", 4)):
        x = np.array([[1.0, *s["features"][:size]] for s in samples])
        beta = np.linalg.solve(x.T @ x + np.diag([0.0] + [10.0] * size), x.T @ targets)
        info[name] = beta.T.tolist()
    return info


def prediction(m, features, model, lead, t, normal):
    """Target observations are never passed into the feature or model calculations."""
    values = dict(held=m["held"], seasonal=normal,
                  memory=normal + m["mean"] * exp(-(t - m["last"]) / (14 * DAY)))
    for name in ("local", "upstream"):
        intercept, *slopes = model[name][lead - 1]
        values[name] = normal + intercept + sum(w * v for w, v in zip(slopes, features))
    return values


def replay(stations, season, coverage, delay):
    ref = coverage["reference"]
    assert coverage["supported"] and min(coverage["evaluation"]) > max(ref)
    normals = [calendar(site, ref) for site in stations]
    training = []
    _, __, a, b = src.DATES[season]
    for year in ref:
        for c in range(start(year, a) + 3 * H, start(year, b) + DAY, DAY):
            s = prepare(stations, normals, year, c, delay)
            if s:
                training.append(s)
    model = fit(training)
    full = defaultdict(dict)
    grouped = defaultdict(list)
    per_year, origins = {}, {}
    for year in coverage["evaluation"]:
        timed = defaultdict(list)
        kept = []
        for w in coverage["years"][str(year)]["runs"][str(delay)]:
            if not w["include"]:
                continue
            c = w["cycle"]
            s = prepare(stations, normals, year, c, delay)
            if not s:
                continue
            kept.append(c)
            for d, records in s["rows"].items():
                for t, normal, obs in records:
                    p = prediction(s["state"], s["features"], model, d, t, normal)
                    full[c][t] = (obs, p)
                    if obs is None:
                        continue
                    row = (c, t, obs, p)
                    timed[d].append(row)
                    grouped[d].append(row)
        origins[str(year)] = kept
        per_year[str(year)] = combine(timed, BANDS, METHODS)
    return dict(model=model, starts=origins, by_year=per_year, scores=combine(grouped, DAYS | BANDS, METHODS)), full


def decide(result):
    failures = []
    groups, years = result["scores"], result["by_year"]
    if any(len(runs) < 6 for runs in result["starts"].values()):
        return dict(passed=False, failures=["insufficient starts"])
    for key in BANDS:
        g = groups[key]
        for control in ("held", "local", "memory"):
            if g[control]["rmse"] == 0 or g["upstream"]["rmse"] > 0.95 * g[control]["rmse"]:
                failures.append(key + " vs " + control)
        wins = sum(y[key]["upstream"]["rmse"] < y[key]["local"]["rmse"] for y in years.values())
        if 2 * wins <= len(years):
            failures.append(key + " replication")
    for key in DAYS:
        if groups[key]["upstream"]["rmse"] > 1.05 * groups[key]["local"]["rmse"]:
            failures.append("day " + key)
    return dict(passed=not failures, failures=failures)


def rounded(obj):
    if isinstance(obj, float):
        return round(obj, 8)
    if isinstance(obj, list):
        return [rounded(x) for x in obj]
    if isinstance(obj, dict):
        return {k: rounded(v) for k, v in obj.items()}
    return obj


def trials():
    archive = read(HERE / "dodson.json")
    coverage = read(HERE / "coverage.json")
    assert coverage == src.evaluate(archive)
    local = read(src.HISTORY)["series"]
    for season, support in coverage.items():
        stations = [local[season], archive["series"][season]]
        for delay in (2, 6):
            result, rows = replay(stations, season, support, delay)
            result["decision"] = decide(result)
            yield f"{season}-{delay}", rounded(result), rows


if __name__ == "__main__":
    report = {}
    for label, result, _ in trials():
        report[label] = result
        print(label, result["model"]["n"], [len(k) for k in result["starts"].values()], result["decision"])
        for d in ("1-3", "4-7", "8-14"):
            g = result["scores"][d]
            print(d, g["n"], g["distinct_hours"], [round(g[m]["rmse"], 4) for m in METHODS],
                  [g["upstream"][m] for m in ("p10", "p90")])
    save(HERE / "arrival.json", report)
