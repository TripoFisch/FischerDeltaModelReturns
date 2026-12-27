"""Project the hourly thermal trial into complete UTC dates using the real habitat rule."""

import argparse
from collections import defaultdict
from pathlib import Path
from statistics import fmean
import numpy as np

from fdmr_plugins.biology import fishing
from weather_inputs import PREVIOUS, HERE, checked, coops, TARGET, read, save, cycles, air, hour_key, H
from intake_columbia import DAY, original_time, instant, utc
from longview_air import forecast, METHODS
import longview as base

WINDOWS = {"1-3": (1, 3), "4-7": (4, 7), "8-13": (8, 13)}


def replication(folder, previous):
    archives = {"": checked(folder, "fetch.jsonl")}
    for sub in ("changes", "extra"):
        archives[sub] = checked(previous / sub, "fetch.jsonl")
    result = dict(months={}, runs=[], receipts=archives[""].copy())
    for month, series in [(7, "early"), (10, "late")]:
        obs, history = {}, defaultdict(list)
        for year in range(2013, 2024):
            selected = [("changes" if year >= 2014 else "", f"{year}-{series}.json")]
            if month == 7:
                selected.append(
                    ("extra", f"{TARGET}-{year}-summer.json") if year >= 2016 else ("", f"{year}-end.json")
                )
            start = instant(f"{year}-{month:02d}-01T00:00Z")
            seen = set()
            for sub, name in selected:
                ref = archives[sub][name]
                root = previous / sub if sub else folder
                values, _ = coops(read(root / name), TARGET, ref["url"])
                result["receipts"][name] = ref
                assert not seen.intersection(values)
                seen.update(values)
                for t, v in values.items():
                    if not start - 96 * H <= t < start + 27 * DAY:
                        continue
                    if year == 2023:
                        obs[t] = v
                    else:
                        history[hour_key(t)].append(v)
        assert all(0 < len(v) <= 10 for v in history.values())
        result["months"][str(month)] = dict(
            hourly=sorted([t, v] for t, v in obs.items()),
            calendar={k: [len(x), fmean(x)] for k, x in history.items()},
        )
    station = read(PREVIOUS / "inventory.json")["coops"][TARGET]
    for c in cycles(2023):
        result["runs"].append(
            dict(
                origin=c,
                month=str(int(utc(c)[5:7])),
                gefs=air(folder, c, station),
                sscofs=dict(cycle=c, unavailable=True),
            )
        )
    return result


def dates(c):
    assert c % DAY == 3 * H
    for index in range(1, 14):
        start = c - 3 * H + index * DAY
        yield index, range(start, start + DAY, H)


def daily(c, predictions, observed, profile):
    official, eligible = base.agency_hours(profile)
    assert profile["cycle"] == c
    for day, hours in dates(c):
        present = [t for t in hours if t in observed]
        if len(present) < 20 or any(t not in predictions for t in hours):
            continue
        y = fmean(observed[t] for t in present)
        values = {k: fmean(predictions[t][k] for t in present) for k in METHODS}
        if all(t in eligible and t in official for t in hours):
            val, lo, hi = [fmean(official[t][i] for t in present) for i in range(3)]
            values.update(noaa=val, bounds=base.bounds(y, lo, hi))
        yield day, (c, hours[0], y, values)


def summarize(rows, rule, methods):
    n = len(rows)
    if not n:
        return dict(n=0, sufficient=False)
    result = base.score(rows, methods)
    result["distinct_dates"] = result.pop("distinct_hours")
    unique = {stamp: y for c, stamp, y, p in rows}
    counts = {
        str(level): [sum(y < level for y in unique.values()), sum(y >= level for y in unique.values())]
        for level in (18, 20.5)
    }
    result.update(class_support=counts, sufficient=all(min(pair) >= 3 for pair in counts.values()))

    def factors(z):
        return fishing.band_score(np.asarray(z), rule["temperature_bands"], True, "temperature_bands")

    actual = factors([item[2] for item in rows])
    for name in methods:
        expected = factors([item[3][name] for item in rows])
        r = result[name]
        r["wrong"] = int(np.sum(actual != expected))
        # The actual summer rule changes from 1 to 0.55 to 0.15.
        assert set(actual) | set(expected) <= {1.0, 0.55, 0.15}
        for level, threshold in (("18", 1.0), ("20.5", 0.55)):
            high = actual < threshold
            pred = expected < threshold
            r[level] = dict(missed=int(np.sum(high & ~pred)), false_warm=int(np.sum(~high & pred)))
    return result


def decide(result):
    failures = []
    if sum(row["dates"] == 13 for row in result["starts"]) < 2:
        failures.append("incomplete starts")
    for label, item in result["windows"].items():
        if not item["sufficient"]:
            failures.append(label + " lacks warm or cool dates")
        if not item["n"]:
            continue
        weather = item["weather"]
        for name in ("held", "seasonal", "memory"):
            if weather["wrong"] >= item[name]["wrong"]:
                failures.append(label + " no fewer wrong vs " + name)
            for level in ("18", "20.5"):
                for key in ("missed", "false_warm"):
                    if weather[level][key] > item[name][level][key]:
                        failures.append(f"{label} {key} {level} vs {name}")
        if weather["rmse"] > item["memory"]["rmse"]:
            failures.append(label + " worse than memory")
    common = result["common"]
    if not common["sufficient"]:
        failures.append("official comparison absent or insufficient")
    if common["n"] and (
        common["weather"]["wrong"] > common["noaa"]["wrong"]
        or common["weather"]["rmse"] >= common["profile_minimum_rms"]
    ):
        failures.append("official comparison did not pass")
    return failures


def evaluate(source, normal, rule, month, delay):
    data = source["months"][month]
    observed = dict(data["hourly"])
    by_day = defaultdict(list)
    starts = []
    for run in source["runs"]:
        if run["month"] != month:
            continue
        c = run["origin"]
        assert original_time(normal["receipt"]) < run["gefs"]["issue"]
        past = {t: v for t, v in observed.items() if t <= c - delay * H}
        info, values = forecast(run, past, data["calendar"], normal["celsius"], delay)
        rows = list(daily(c, values, observed, run["sscofs"]))
        for day, row in rows:
            by_day[day].append(row)
        starts.append(info | dict(dates=len(rows), official=sum("noaa" in row[3] for day, row in rows)))
    assert len(starts) == 3
    groups = {
        k: summarize([row for d in range(a, b + 1) for row in by_day[d]], rule, METHODS)
        for k, (a, b) in WINDOWS.items()
    }
    common = summarize(
        [r for item in by_day.values() for r in item if "noaa" in r[3]], rule, (*METHODS, "noaa")
    )
    result = dict(starts=starts, windows=groups, common=common)
    return result | dict(failures=decide(result))


def calculate():
    rule = fishing.load(HERE.parents[2] / "regions/columbia")["fall_chinook_buoy10"]
    normal = read(HERE / "normals.json")
    result = {}
    for year, name in [(2026, "inputs.json"), (2023, "earlier.json")]:
        data = read(HERE / name)
        assert [run["origin"] for run in data["runs"]] == list(cycles(year))
        for m in ("7", "10"):
            for delay in (2, 6):
                result[f"{year}-{m}-{delay}"] = evaluate(data, normal, rule, m, delay)
    return dict(advance=all(not x["failures"] for x in result.values()), groups=result)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive", type=Path, nargs=2)
    a = p.parse_args()
    if a.archive:
        save(HERE / "earlier.json", replication(*a.archive))
    d = calculate()
    save(HERE / "daily.json", d)
    print("advance", d["advance"])
    for k, v in d["groups"].items():
        print(
            k,
            [x["dates"] for x in v["starts"]],
            v["common"]["n"],
            [
                (x["n"], x["sufficient"], [x[m]["wrong"] for m in METHODS] if x["n"] else [])
                for x in v["windows"].values()
            ],
        )
