"""Measure the weather input against the nearby airport after the water trial is frozen."""

import argparse
import csv
from collections import Counter, defaultdict
from math import ceil
from pathlib import Path
from statistics import fmean
from urllib.parse import urlsplit, parse_qs
from weather_inputs import HERE, checked, H, read, save, utc
from intake_columbia import instant, distance
from longview_air import anomaly
from longview import supported, rms


def reports(folder, refs, year):
    name = f"KLS-{year}.csv"
    params = parse_qs(urlsplit(refs[name]["url"]).query)
    assert params["station"] == ["KLS"] and params["tz"] == ["Etc/UTC"] and params["data"] == ["tmpf"]
    assert params["network"] == ["WA_ASOS"] and params["report_type"] == ["3"]
    data = defaultdict(set)
    rejected = Counter()
    with (folder / name).open(newline="", encoding="utf8") as f:
        for row in csv.DictReader(f):
            assert row["station"] == "KLS" and [float(row["lon"]), float(row["lat"])] == [-122.9, 46.12]
            assert row["valid"].startswith(str(year))
            t = instant(row["valid"] + "+00:00")
            if row["tmpf"] in ("M", ""):
                rejected["missing"] += 1
                continue
            v = (float(row["tmpf"]) - 32) * 5 / 9
            if -60 <= v <= 60:
                data[t].add(v)
            else:
                rejected["invalid"] += 1
    result = {}
    for t, values in data.items():
        if len(values) > 1:
            rejected["conflict"] += 1
        else:
            result[t] = next(iter(values))
    return result, dict(rejected)


def match(origin, wx, observations, normal):
    assert wx["complete"] and wx["ready"] <= origin and wx["issue"] == origin - 15 * H
    hours = dict(wx["series"])
    used = set()
    for i in range(1, 337):
        time = origin + i * H
        choices = [
            t
            for t in range(time - 900, time + 901, 60)
            if t in observations and origin < t <= origin + 336 * H
        ]
        if not choices:
            continue
        t = min(choices, key=lambda stamp: (abs(stamp - time), stamp))
        assert t not in used
        used.add(t)
        forecast_anomaly = anomaly(t, hours, normal)
        obs_anomaly = observations[t] - normal[utc(t - 8 * H)[5:10]]
        yield [1 + (i - 1) // 24, t, forecast_anomaly, obs_anomaly]


def summarize(rows):
    if not rows:
        return dict(n=0)
    errors = sorted(a - b for _, t, a, b in rows)
    n = len(rows)
    return dict(
        n=n,
        distinct=len({t for _, t, _, _ in rows}),
        predicted_anomaly=fmean(a for _, _, a, _ in rows),
        observed_anomaly=fmean(b for _, _, _, b in rows),
        bias=fmean(errors),
        rmse=rms(errors),
        p10=errors[ceil(n * 0.1) - 1],
        p90=errors[ceil(n * 0.9) - 1],
    )


def calculate(folder):
    refs = checked(folder, "fetch.jsonl")
    (kls,) = [s for s in read(folder / "airports.geojson")["features"] if s["id"] == "KLS"]
    meta = kls["properties"]
    assert meta["network"] == "WA_ASOS" and meta["state"] == "WA" and meta["synop"] == 24223
    x, y = kls["geometry"]["coordinates"]
    separation = distance(46.1061, -122.9542, y, x)
    assert [x, y] == [-122.9, 46.12] and separation <= 10000
    obs, skip = reports(folder, refs, 2026)
    data = read(HERE / "inputs.json")
    normal = read(HERE / "normals.json")["celsius"]
    months = {}
    for m in data["months"]:
        combined = []
        starts = []
        for r in data["runs"]:
            if r["month"] != m:
                continue
            rows = list(match(r["origin"], r["gefs"], obs, normal))
            counts = [sum(d == day for d, *_ in rows) for day in range(1, 15)]
            starts.append(
                dict(origin=utc(r["origin"]), counts=counts, qualified=supported(counts, [24] * 14))
            )
            combined.extend(rows)
        bands = {
            key: summarize([row for row in combined if a <= row[0] <= b])
            for key, a, b in [("1-3", 1, 3), ("4-7", 4, 7), ("8-14", 8, 14)]
        }
        enough = sum(item["qualified"] for item in starts) >= 2
        cold = enough and bands["8-14"]["bias"] <= -1 and all(x["bias"] < 0 for x in bands.values())
        months[m] = dict(starts=starts, bands=bands, supported=enough, cold=cold)
    return dict(
        months=months,
        separation_m=separation,
        excluded=skip,
        receipts=refs,
        study_adjustment=sum(x["cold"] for x in months.values()) >= 3,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    result = calculate(p.parse_args().folder)
    save(HERE / "airport.json", result)
    print(result["separation_m"], result["study_adjustment"])
    for k, v in result["months"].items():
        print(
            k,
            v["supported"],
            v["cold"],
            [
                (f["n"], *[round(f[z], 2) for z in ("bias", "rmse", "observed_anomaly")])
                for f in v["bands"].values()
            ],
        )
