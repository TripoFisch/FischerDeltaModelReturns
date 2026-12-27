"""Fishery-rate experiments. Forecast effort never enters the model."""

from collections import Counter
from datetime import timedelta
import argparse
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT / "python")]
import intake  # noqa: E402

SPLITS = [(2020, 2022), (2023, 2025)]
BANDS = [(1, 1), (2, 5), (6, 10), (11, 14)]


def week(row):
    return (row["day"].day - 1) // 7


def fit(training, fish, by_week=False, thermal=False):
    """A single scale for each group turns relative scores into kept fish per angler."""
    buckets = range(3) if by_week else [0]
    rates = []
    for k in buckets:
        sample = [r for r in training if not by_week or week(r) == k]
        effort = math.fsum(r["anglers"] * (r["heat"] if thermal else 1) for r in sample)
        if effort <= 0:
            return None
        rates.append(sum(r[fish] for r in sample) / effort)
    return rates


def predictions(data, fish, temperature=False):
    training = [r for r in data if 2014 <= r["day"].year <= 2019]
    supported = len(training) >= 30 and all(sum(week(r) == i for r in training) >= 5 for i in range(3))
    if not supported:
        return [], {}, False
    scales = {
        name: fit(training, fish, name.startswith("week"), name.endswith("heat"))
        for name in (["flat", "week", "heat", "week_heat"] if temperature else ["flat", "week"])
    }
    if not all(scales.values()):
        return [], {}, False
    errors = []
    for row in data:
        if not 2020 <= row["day"].year <= 2025:
            continue
        rate = row[fish] / row["anglers"]
        residual = {}
        for name, values in scales.items():
            y = values[week(row) if name.startswith("week") else 0]
            if name.endswith("heat"):
                y *= row["heat"]
            residual[name] = 100 * (y - rate)
        errors.append((row["day"].year, row["anglers"], row["named"], residual))
    return errors, scales, True


def stats(errors):
    years = sorted({r[0] for r in errors})
    effort = sum(r[1] for r in errors)
    summary = dict(n=len(errors), years=years, anglers=effort)
    if errors:
        for name in errors[0][-1]:
            weighted = math.fsum(anglers * e[name] ** 2 for _, anglers, _, e in errors)
            daily = math.fsum(r[-1][name] ** 2 for r in errors)
            summary[name] = dict(
                weighted=math.sqrt(weighted / effort), unweighted=math.sqrt(daily / len(errors))
            )
    return summary


def subset(errors, lo, hi):
    return [r for r in errors if lo <= r[0] <= hi]


def weeks(data, fish):
    errors, fitted, supported = predictions(data, fish)
    groups = [stats(subset(errors, a, b)) for a, b in SPLITS]
    passed = supported and all(
        g["n"] >= 20
        and g["week"]["weighted"] <= 0.95 * g["flat"]["weighted"]
        and g["week"]["unweighted"] <= 1.05 * g["flat"]["unweighted"]
        for g in groups
    )
    return dict(
        training_days=sum(r["day"].year < 2020 for r in data),
        training_scales=fitted,
        groups=groups,
        years=[stats(subset(errors, y, y)) for y in range(2020, 2026)],
        explicit=stats([r for r in errors if r[0] >= 2022 and r[2]]),
        passed=passed,
    )


def heat_input(day, lead):
    return day - timedelta(days=lead + 3)


def band_lookup(temps):
    import numpy as np
    from fdmr_plugins.biology import fishing

    rule = fishing.load(ROOT / "regions/columbia")["fall_chinook_buoy10"]
    values = fishing.band_score(
        np.array(list(temps.values())), rule["temperature_bands"], True, "temperature_bands"
    )
    assert np.all(np.isfinite(values))
    return dict(zip(temps, map(float, values), strict=True))


def thermal(data, temps):
    scores = band_lookup(temps)
    per_lead = []
    errors = {}
    for lead in range(1, 15):
        rows = [
            dict(row, heat=scores[heat_input(row["day"], lead)])
            for row in data
            if heat_input(row["day"], lead) in scores
        ]
        errors[lead], scales, trained = predictions(rows, "chinook", temperature=True)
        groups = [stats(subset(errors[lead], a, b)) for a, b in SPLITS]
        per_lead.append(
            dict(
                lead=lead,
                trained=trained,
                training_scales=scales,
                groups=groups,
                missing=dict(
                    Counter(str(r["day"].year) for r in data if heat_input(r["day"], lead) not in scores)
                ),
                thermal_factors=[
                    dict(Counter(str(r["heat"]) for r in rows if lo <= r["day"].year <= hi))
                    for lo, hi in [(2014, 2019), *SPLITS]
                ],
            )
        )
    bands = []
    for lo, hi in BANDS:
        sample = [r for i in range(lo, hi + 1) for r in errors[i]]
        bands.append(dict(days=[lo, hi], groups=[stats(subset(sample, a, b)) for a, b in SPLITS]))
    supported = all(
        r["trained"] and all(s["n"] >= 20 and len(s["years"]) >= 2 for s in r["groups"]) for r in per_lead
    )

    def test(candidate, control):
        def better(s, limit):
            return s["n"] > 0 and s[candidate]["weighted"] <= limit * s[control]["weighted"]

        return dict(
            band_check=all(better(s, 0.95) for b in bands for s in b["groups"]),
            lead_guard=all(better(s, 1.05) for b in per_lead for s in b["groups"]),
        )

    gates = {"heat": test("heat", "flat"), "week_heat": test("week_heat", "week")}
    passed = {k: supported and all(v.values()) for k, v in gates.items()}
    return dict(supported=supported, checks=gates, passed=passed, per_lead=per_lead, bands=bands)


def run(raw):
    data, counts = intake.washington(raw)
    assert counts == json.loads((HERE / "inventory.json").read_bytes())["washington"]
    rates = {fish: weeks(data, fish) for fish in ("chinook", "coho")}
    intake.write_or_check(HERE / "weeks.json", rates)
    for fish, result in rates.items():
        print(fish, result["training_days"], result["passed"], result["training_scales"])
        for sample in [*result["groups"], result["explicit"]]:
            print(sample["n"], sample["anglers"], sample.get("flat"), sample.get("week"))
    temp, receipts = intake.temperature(raw)
    report = thermal(data, temp)
    report.update(receipts)
    intake.write_or_check(HERE / "temperature.json", report)
    print("Temperature", report["supported"], report["checks"], report["passed"])
    for b in report["bands"]:
        print(
            b["days"],
            [
                [s["n"], *(round(s[k]["weighted"], 2) for k in ("flat", "heat", "week", "week_heat"))]
                for s in b["groups"]
                if s["n"]
            ],
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    run(parser.parse_args().raw)
