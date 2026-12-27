"""Astoria daily range as a delayed harmonic prediction and a catch covariate."""

import argparse
from datetime import date, datetime, timezone
import math
from pathlib import Path
from statistics import median
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "python")]
import intake  # noqa: E402
import rates  # noqa: E402
from fdmr_runner import baselines  # noqa: E402

HOUR, DAY = 3600, 86400
GROUPS = [(2014, 2019), *rates.SPLITS]


def stamp(day):
    return int(datetime(day.year, day.month, day.day, 7, tzinfo=timezone.utc).timestamp())


def predicted_range(times, heights, target, lead):
    """Predict before seeing target heights. The residual is a constant over this day."""
    origin = target - lead * DAY
    i = np.searchsorted(times, origin)
    fit = baselines.fit_tide(times[:i], heights[:i], origin)
    if fit is None:
        return None
    grid = target + np.arange(24) * HOUR
    return float(np.ptp(baselines.harmonics(grid - origin) @ fit[0]))


def measured(series, start):
    values = [series.get(start + h * HOUR) for h in range(24)]
    return None if None in values else max(values) - min(values)


def metric(errors):
    return dict(
        rmse=math.sqrt(math.fsum(x * x for x in errors) / len(errors)),
        median_abs=median(map(abs, errors)),
        worst_abs=max(map(abs, errors)),
    )


def water(raw):
    filenames = [f"level{y}.json" for y in range(2014, 2026)]
    predictions = {}
    pairs = {}
    for year, file in enumerate(filenames, 2014):
        values = intake.hourly(raw, file)
        series = {int(t.replace(tzinfo=timezone.utc).timestamp()): v for t, v in values.items()}
        times = np.array(sorted(series), dtype=np.int64)
        heights = np.array([series[t] for t in times])
        for i in range(1, 22):
            day = date(year, 8, i)
            t = stamp(day)
            for lead in range(1, 15):
                prediction = predicted_range(times, heights, t, lead)
                if prediction is None:
                    continue
                # Fishing inputs never depend on whether the target later verified.
                predictions[day, lead] = prediction
                held = measured(series, t - (lead + 1) * DAY)
                observed = measured(series, t)
                if observed is not None and held is not None:
                    pairs[day, lead] = (prediction - observed, held - observed)
    checks = []
    for a, b in GROUPS:
        rows = []
        for lead in range(1, 15):
            sample = [v for (d, k), v in pairs.items() if k == lead and a <= d.year <= b]
            row = dict(lead=lead, n=len(sample), fraction=len(sample) / (21 * (b - a + 1)), lower=False)
            if sample:
                trial, control = [metric(v) for v in zip(*sample)]
                row.update(tide=trial, held=control, lower=trial["rmse"] < control["rmse"])
            rows.append(row)
        checks.append(dict(years=[a, b], leads=rows, wins=sum(r["lower"] for r in rows)))
    passed = all(r["fraction"] >= 0.80 for group in checks for r in group["leads"]) and all(
        group["wins"] >= 10 for group in checks[1:]
    )
    return predictions, dict(groups=checks, passed=passed, receipts=intake.provenance(raw, filenames))


def residuals(data, fish, predicted, lead):
    rows = [dict(r, tide=predicted[r["day"], lead]) for r in data if (r["day"], lead) in predicted]
    train = [r for r in rows if r["day"].year < 2020]
    if len(train) < 30 or any(sum(rates.week(r) == i for r in train) < 5 for i in range(3)):
        return [], None
    flat, weekly = rates.fit(train, fish), rates.fit(train, fish, by_week=True)
    centers = []
    for i in range(3):
        sub = [r for r in train if rates.week(r) == i]
        centers.append(math.fsum(r["tide"] * r["anglers"] for r in sub) / sum(r["anglers"] for r in sub))

    def x(r):
        return r["tide"] - centers[rates.week(r)]

    numerator = math.fsum(x(r) * (r[fish] - r["anglers"] * weekly[rates.week(r)]) for r in train)
    denom = math.fsum(r["anglers"] * x(r) * x(r) for r in train)
    if not denom:
        return [], None
    slope = numerator / denom
    errors = []
    for r in rows:
        if 2020 <= r["day"].year <= 2025:
            base = weekly[rates.week(r)]
            model = dict(flat=flat[0], week=base, tide=max(0, base + slope * x(r)))
            e = {k: 100 * (v - r[fish] / r["anglers"]) for k, v in model.items()}
            errors.append((r["day"].year, r["anglers"], r["named"], e))
    return errors, 100 * slope


def fishing(data, fish, predicted):
    errors, leads = {}, []
    for lead in range(1, 15):
        errors[lead], slope = residuals(data, fish, predicted, lead)
        leads.append(
            dict(
                lead=lead,
                slope=slope,
                groups=[rates.stats(rates.subset(errors[lead], a, b)) for a, b in rates.SPLITS],
            )
        )
    bands = []
    for lo, hi in rates.BANDS:
        group = [r for k in range(lo, hi + 1) for r in errors[k]]
        bands.append(
            dict(days=[lo, hi], groups=[rates.stats(rates.subset(group, a, b)) for a, b in rates.SPLITS])
        )

    def passes(periods, ratio):
        return all(
            s["n"] >= 20
            and len(s["years"]) >= 2
            and s["tide"]["weighted"] <= ratio * min(s["week"]["weighted"], s["flat"]["weighted"])
            for period in periods
            for s in period["groups"]
        )

    return dict(leads=leads, bands=bands, passed=passes(leads, 1.05) and passes(bands, 0.95))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("raw", type=Path)
    raw = p.parse_args().raw
    predictions, levels = water(raw)
    intake.write_or_check(HERE / "tide.json", levels)
    for g in levels["groups"]:
        print(
            g["years"],
            g["wins"],
            "losses",
            [r["lead"] for r in g["leads"] if not r["lower"]],
            "min n",
            min(r["n"] for r in g["leads"]),
        )
        for r in g["leads"][::13]:
            print(r)
    if levels["passed"]:
        data, _ = intake.washington(raw)
        results = {fish: fishing(data, fish, predictions) for fish in ["chinook", "coho"]}
        intake.write_or_check(HERE / "tide-catch.json", results)
        for fish, record in results.items():
            print(fish, record["passed"])
            for band in record["bands"]:
                print(band["days"], [round(g["tide"]["weighted"], 3) for g in band["groups"]])
    else:
        print("No fishing trial")
