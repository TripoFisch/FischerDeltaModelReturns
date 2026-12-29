"""Identify forecast-weather and conversion limits using later rain as hindsight only."""

import csv
import sys
from datetime import date, timedelta
from unittest.mock import patch

import gauges_rain
import numpy as np
import training
from archive_rain import iso
from junction_rain import discharge
from rainfall import physics
from training import NATURAL

from route_inputs import fetch, loc, rain, rain_dates, read, save


def collect():
    prior = read("daymet-training")
    records = {}
    for key, item in prior.items():
        url = item["url"].split("&years=")[0] + "&years=2023,2024"
        tag = "historical-" + key
        records[tag] = fetch(url, tag, 270000)
        print(tag, records[tag]["status"], records[tag].get("bytes"))
    save("historical-rain", records)


def weather():
    data = read("historical-rain")
    records = {}
    for j, key in enumerate(NATURAL):
        for k in range(3):
            lines = loc(data[f"historical-{key}{k}.csv"]).read_text().splitlines()
            assert lines[6] == "year,yday,prcp (mm/day),tmax (deg c),tmin (deg c)"
            for row in csv.reader(lines[7:]):
                d = date(int(row[0]), 1, 1) + timedelta(days=int(row[1]) - 1)
                p, hi, lo = map(float, row[2:])
                assert 0 <= p <= 500 and -80 <= lo <= hi <= 70
                slot = records.setdefault(d, np.full((2, 3, 3), np.nan))
                slot[:, j, k] = [p, p * (hi + lo > 0)]
    return records


def distribution(target, timing):
    # Undefined shape when an entire storm has zero depth. Fall back to
    # the target shape for this diagnostic only, never produce wet values
    # for a zero-depth target.
    common = np.where(timing.sum(0) > 0, timing, target)
    out = common * target.sum(0) / np.maximum(common.sum(0), 1e-9)
    assert np.allclose(out.sum(0), target.sum(0))
    return out


def snapshot(day, group, record, flags):
    with patch.object(gauges_rain, "loc", loc):
        return gauges_rain.snapshot(day, group, record, flags)


def historical():
    with patch.object(gauges_rain, "loc", loc), patch.object(training, "loc", loc):
        return training.history()[:2]


def analyze():
    rates = read("parameters")
    grid, _ = historical()
    meteorology = weather()
    result = {}
    for g in ["dev", "check"]:
        with patch.object(gauges_rain, "loc", loc):
            observations, flags, _ = gauges_rain.series(g)
        all_cases = {}
        records = {}
        for day in rain_dates(g):
            h, x, y, _, _ = snapshot(day, g, observations, flags)
            d = iso(day).date()
            (forecast, _), _ = rain(day, g)
            delta = forecast[:, 0, :]
            actual = np.array(
                [meteorology[d + timedelta(days=t)].mean(2) for t in range(15)]
            )
            actual[0] *= 20 / 24
            prior = actual[:, 0]
            liquid = actual[:, 1]
            variants = {
                "forecast": delta,
                "observed": prior,
                "liquid": liquid,
                "timing": distribution(delta, prior),
                "depth": distribution(prior, delta),
            }
            daily = {}
            for key, p in variants.items():
                outcomes = physics(
                    np.stack([p, p], axis=1), grid, h, x, rates["runoff"]
                )
                for mode in ["linear", "tank"]:
                    q = discharge(outcomes[mode], x, rates["routing"])
                    errors = q - y[:, 2:]
                    name = key + "-" + mode
                    all_cases.setdefault(name, []).append(errors)
                    daily[name] = {
                        "peak_bias": (q.max(0) - y[:, 2:].max(0)).tolist(),
                        "peak_timing": (q.argmax(0) - y[:, 2:].argmax(0)).tolist(),
                        "rmse": np.sqrt((errors**2).mean(0)).tolist(),
                    }
            records[day] = {key: v.sum(0).tolist() for key, v in variants.items()}
            records[day]["outcomes"] = daily
            print(
                day,
                "GEFS",
                delta.sum(0).round(0),
                "Daymet",
                prior.sum(0).round(0),
                "warm",
                liquid.sum(0).round(0),
            )
        summary = {}
        for name, items in all_cases.items():
            e = np.concatenate(items)
            summary[name] = {
                "n": int(e.size),
                "rmse": float(np.sqrt(np.mean(e**2))),
                "per_station": np.sqrt(np.mean(e**2, axis=0)).tolist(),
            }
        result[g] = {"issues": records, "summary": summary}
        print(g, {k: round(v["rmse"], 1) for k, v in summary.items()})
    save("hindsight", result)


if __name__ == "__main__":
    if sys.argv[1:] == ["collect"]:
        collect()
    else:
        analyze()
