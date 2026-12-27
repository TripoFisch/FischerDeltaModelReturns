"""Score survey-date temperature and habitat thresholds with only eligible earlier inputs."""

from collections import defaultdict
from datetime import date
from math import ceil, cos, sin, sqrt, tau
from statistics import fmean, median

import numpy as np

from fdmr_plugins.biology import fishing
from forecast_air import assess
from survey_windows import H, HERE, LEADS, REQUEST, TEST, TRAIN, instant, quarter, read, save, timing

METHODS = ("last_archive", "seasonal", "weather")
BANDS = {"1-3": range(1, 4), "4-7": range(4, 8), "8-14": range(8, 15)}


def clock(d):
    start = date(d.year, 1, 1)
    angle = tau * (d - start).days / (date(d.year+1, 1, 1) - start).days
    return [1., sin(angle), cos(angle), sin(2*angle), cos(2*angle)]


def fit(values):
    pairs = sorted((date.fromisoformat(d), v) for d, v in values.items() if int(d[:4]) in TRAIN)
    assert len(pairs) >= 12
    coeff, _, rank, _ = np.linalg.lstsq([clock(d) for d, _ in pairs], [v for _, v in pairs], rcond=None)
    assert rank == 5
    return [round(float(x), 12) for x in coeff]


def last(values, versions, cutoff):
    eligible = [d for d in values if versions[d[:4]] <= cutoff and instant(d + "T00:00Z") < cutoff]
    stamp = max(eligible)
    return stamp, values[stamp]


def calculate(windows, weather):
    audit = assess(weather["records"], windows)
    assert audit == weather["audit"] and audit["passed"]
    years = windows["versions"]
    models = {s: fit(values) for s, values in windows["water_c"].items()}
    assert set(models) == set(windows["sites"])
    predictions = []
    for stamp in audit["eligible"]:
        target = date.fromisoformat(stamp)
        for lead in LEADS:
            issue, cutoff, hours = timing(stamp, lead)
            assert all(years[str(y)] <= cutoff for y in TRAIN)
            data = weather["records"][stamp][str(lead)]
            assert data["issue"] == issue and data["cutoff"] == cutoff
            assert issue + max(hours)*H == instant(stamp+"T12:00Z")
            air = fmean(r["celsius"] for r in data["fields"])
            seen = 0
            for site, readings in windows["water_c"].items():
                if stamp not in readings:
                    continue
                old, held = last(readings, years, cutoff)
                assert old < stamp
                normal = sum(v*w for v, w in zip(clock(target), models[site], strict=True))
                trial = .75*normal + .25*air
                p = [held, normal, trial]
                assert all(-2 <= x <= 40 for x in p)
                age = (target-date.fromisoformat(old)).days
                predictions.append((target, lead, age, readings[stamp], p))
                seen += 1
            assert seen == windows["targets"][stamp]
    assert len(predictions) == len(LEADS) * audit["sites_and_dates"]
    return predictions, models


def score(rows, bands):
    forecasts = np.array([[value, *p] for _, _, _, value, p in rows])
    assert all("score_in_migration" not in b for b in bands)
    rating = fishing.band_score(forecasts, bands, False, "temperature_bands")
    n = len(rows)
    dates = sorted({d for d, *_ in rows})
    result = dict(dates=len(dates), pairs=n, site_dates=n // len({lead for _, lead, *_ in rows}))
    for i, method in enumerate(METHODS, 1):
        by_date = defaultdict(list)
        for (day, *_), err in zip(rows, forecasts[:, i] - forecasts[:, 0], strict=True):
            by_date[day].append(float(err))
        values = sorted(e for errs in by_date.values() for e in errs)
        result[method] = dict(rmse=sqrt(fmean(v*v for v in values)), bias=fmean(values),
                              p10=values[ceil(.1*n)-1], p90=values[ceil(.9*n)-1],
                              date_rmse=sqrt(fmean(fmean(e*e for e in g) for g in by_date.values())),
                              wrong=int(np.count_nonzero(rating[:, 0] != rating[:, i])))
    return result


def decide(groups):
    failures = []
    for control in METHODS[:2]:
        for key in BANDS:
            band = groups[key]
            for metric in ("rmse", "date_rmse"):
                if band[control][metric] == 0 or band["weather"][metric] > .95 * band[control][metric]:
                    failures.append(f"{key} {metric} vs {control}")
            if band["weather"]["wrong"] > band[control]["wrong"]:
                failures.append(f"{key} ratings vs {control}")
            for y in TEST:
                g = groups[f"{y}-{key}"]
                if g["weather"]["rmse"] >= g[control]["rmse"]:
                    failures.append(f"{key} {y} vs {control}")
        for k in [*map(str, LEADS), *[f"Q{i}" for i in range(1, 5)]]:
            if groups[k]["weather"]["rmse"] > 1.05 * groups[k][control]["rmse"]:
                failures.append(f"{k} vs {control}")
    return dict(passed=not failures, failures=failures)


def run():
    rows, models = calculate(read(REQUEST), read(HERE / "weather.json"))
    rules = fishing.load(HERE.parents[2] / "regions/venice-lagoon")["adriatic_branzino_orata"]
    groups = defaultdict(list)
    for row in rows:
        target, lead = row[:2]
        band = next(k for k, leads in BANDS.items() if lead in leads)
        for k in (str(lead), band, f"Q{quarter(target)}", str(target.year), f"{target.year}-{band}"):
            groups[k].append(row)
    ages = [row[2] for row in rows]
    scores = {k: score(g, rules["temperature_bands"]) for k, g in groups.items()}
    return dict(coefficients=models, age_days_to_target=[min(ages), median(ages), max(ages)],
                scores=scores, decision=decide(scores))


def round_all(obj):
    if isinstance(obj, dict):
        return {k: round_all(v) for k, v in obj.items()}
    return round(obj, 9) if isinstance(obj, float) else obj


if __name__ == "__main__":
    report = round_all(run())
    save(HERE / "heating.json", report)
    print(report["age_days_to_target"], report["decision"])
    for k in (*BANDS, "14", "2024", "2025"):
        g = report["scores"][k]
        print(k, g["pairs"], [[round(g[m][r], 3) for r in ("rmse", "date_rmse", "wrong", "p10", "p90")]
                              for m in METHODS])
