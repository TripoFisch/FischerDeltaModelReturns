"""Measure leverage, delayed calibration and depth-pair sensitivity."""
from collections import defaultdict
from datetime import datetime, timedelta
from itertools import combinations
import json
from pathlib import Path
import sys

import numpy as np

from field import BEN, HOUR, MAL, UTC, level, read_csv, read_json, record_time, rejection, verify_archive
from score import SITES, column, compare, fixed_rules, metrics, read_samples, regional


def eligible_before(previous, day, rolling=False):
    t = datetime.fromisoformat(day)
    latest = t - timedelta(days=90 if rolling else 1)
    earliest = t - timedelta(days=3 * 365) if rolling else datetime.min
    usable = [r for r in previous if r["analyzed"] and
              earliest <= datetime.fromisoformat(r["day"]) <= datetime.fromisoformat(r["analyzed"]) <= latest]
    return usable[-10:] if rolling else usable


def delayed(train, test, rule, rolling):
    earlier = list(train)
    support, predicted = [], []
    for row in test:
        cutoff = row["day"] if rolling else test[0]["day"]
        use = eligible_before(earlier, cutoff, rolling)
        if len(use) >= 10:
            factor = np.median(column(use, "ssc") / regional(use, "cdec", rule))
            predicted.append(factor * regional([row], "cdec", rule)[0])
            support.append(row)
        if rolling:
            earlier.append(row)
    if not support:
        return {"days": 0}
    return compare(support, regional(support, "cdec", rule), {"scaled": np.array(predicted)})


def censor_check(rows, rule):
    data = [r for r in rows if r["cdec"]]
    half = len(data) // 2
    train, test = data[:half], data[half:]
    if len(train) < 10 or len(test) < 10:
        return {"days": len(data), "eligible": False}
    y = column(test, "ssc")
    base = regional(test, "cdec", rule)
    error = base - y
    k = int(np.argmax(error ** 2))
    return dict(worst_id=test[k]["id"], worst_day=test[k]["day"], observed=y[k], regional=base[k],
                worst_sse_share=error[k] ** 2 / np.dot(error, error) if np.any(error) else None,
                complete=metrics(error), without_worst=metrics(np.delete(error, k)),
                prior_days=len(eligible_before(train, test[0]["day"])),
                frozen=delayed(train, test, rule, False), rolling=delayed(train, test, rule, True))


def differences(deltas):
    if not deltas:
        return {"n": 0}
    d = np.array(deltas)
    return dict(n=len(d), positive=int(sum(d > 0)), median=np.median(d), median_absolute=np.median(abs(d)))


def strict_depth(site, observations):
    days = defaultdict(list)
    for r in observations:
        if r["Location_Identifier"] == "USGS-" + site and not rejection(r):
            days[r["Activity_StartDate"]].append(r)
    order, other, repeats = [], [], []
    for rows in days.values():
        for r1, r2 in combinations(rows, 2):
            if abs(record_time(r2) - record_time(r1)) > timedelta(minutes=15):
                continue
            u, d = sorted([r1, r2], key=lambda r: float(r["Activity_DepthHeightMeasure"]))
            high, low = (float(r["Activity_DepthHeightMeasure"]) for r in (u, d))
            diff = float(d["Result_Measure"]) - float(u["Result_Measure"])
            if low - high <= 1:
                repeats.append(diff)
            if len(rows) == 2 and level(site, high) == "upper" and level(site, low) == "lower":
                (order if record_time(u) <= record_time(d) else other).append(diff)
    return dict(both_orders=differences(order + other), upper_first=differences(order),
                lower_first=differences(other), near_repeats=differences(repeats))


def event(path, location, target):
    """Recover field visit context without overriding any published result."""
    if location != "MAL":
        raise ValueError("Different event, please re-register context")
    mass = {r["Activity_ActivityIdentifier"]: r for r in read_csv(path / "fieldmass.csv")}
    samples = read_csv(path / f"{MAL}.csv")
    t = next(record_time(r) for r in samples if r["Result_MeasureIdentifier"] == target["worst_id"])
    pair = []
    for r in samples:
        if r["Activity_StartDate"] != target["worst_day"]:
            continue
        z = mass[r["Activity_ActivityIdentifier"]]
        if not (z["Result_MeasureUnit"] == "g" and z["Result_MeasureStatusIdentifier"] == "Accepted"
                and z["Result_Characteristic"] == "Suspended Sediment Mass"
                and record_time(r) == record_time(z)):
            raise ValueError("Check sample identity and units")
        pair.append(dict(time=record_time(r).isoformat(), depth_ft=float(r["Activity_DepthHeightMeasure"]),
                         method=r["ResultAnalyticalMethod_Name"], status=r["Result_MeasureStatusIdentifier"],
                         ssc_mg_l=float(r["Result_Measure"]), dry_mass_g=float(z["Result_Measure"]),
                         reporting_limit_mg_l=float(r["DetectionLimit_MeasureB"])))
    meta = {r["id"]: r["properties"]["sublocation_identifier"].split("-")[0]
            for r in read_json(path / "ts-11185185.json")["features"]
            if r["properties"]["sublocation_identifier"]}
    gauges = defaultdict(dict)
    for r in read_csv(path / "fieldoptical.csv"):
        if (r["approval_status"] != "Approved" or r["qualifier"] or r["unit_of_measure"] != "_FNU"
                or r["monitoring_location_id"] != "USGS-11185185" or r["parameter_code"] != "63680"):
            raise ValueError("Check optical values")
        time = datetime.fromisoformat(r["time"])
        if abs(time - t) <= HOUR:
            gauges[time.isoformat()]["usgs_" + meta[r["time_series_id"]] + "_FNU"] = float(r["value"])
    for r in read_json(path / ("read-MAL-" + target["worst_day"] + ".json")):
        time = datetime.strptime(r["date"], "%Y-%m-%d %H:%M").replace(tzinfo=UTC) + 8 * HOUR
        if abs(time - t) <= HOUR and r["units"].strip() == "NTU" and not r["dataFlag"].strip() and r["value"] > 0:
            gauges[time.isoformat()]["cdec_NTU"] = r["value"]
    return dict(lab=sorted(pair, key=lambda r: r["time"]), instruments=gauges)


def run(path):
    verify_archive(path)
    groups, rules = read_samples(), fixed_rules()
    results = {code: censor_check(groups[site], rules[code]) for site, code in SITES.items()}
    label = max((k for k, v in results.items() if "worst_id" in v),
                key=lambda s: abs(results[s]["regional"] - results[s]["observed"]))
    recent = read_csv(path / "earlier.csv")
    depth = {s: strict_depth(s, read_csv(path / f"{s}.csv") + recent) for s in (BEN, MAL)}
    return dict(by_site=results, largest_event=event(path, label, results[label]), depth=depth)


if __name__ == "__main__":
    Path(sys.argv[2]).write_text(json.dumps(run(Path(sys.argv[1])), sort_keys=True, indent=2,
                                           allow_nan=False) + "\n", encoding="utf-8")
