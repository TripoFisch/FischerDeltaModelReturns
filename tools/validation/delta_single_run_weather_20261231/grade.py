"""Evaluate sealed issues and pressure observations without temporal substitution."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path
import time

import numpy as np

from initialized import HERE, MODELS, GAUGES, PRIOR, sf
from marine import save
from weather_lock import runset
from atmosphere import cycle, lookback, issue_forecasts, outcomes
from skill import score

ARMS = ("direct", "delayed", "fade")


def predictions(out, record, name):
    file = out / (name + ".npz")
    sf.require(sf.digest(file) == record["issues"][name]["sha256"], "changed prediction")
    with np.load(file) as data:
        return dict(data)


def split(values, every):
    ids = np.arange(len(values))
    for name, test in (("whole", ids), ("first", ids[:96//every]),
                       ("week1", ids[:7*96//every]), ("week2", ids[7*96//every:])):
        yield name, test


def pressure_score(observed, trace):
    mask = np.isfinite(observed)
    occupied = len(np.unique(np.flatnonzero(mask)//2))
    qualified = occupied >= .8*(len(observed)//2)
    result = dict(n=int(mask.sum()), hours=occupied, qualified=qualified)
    if qualified:
        for k in ("pressure", "pressure_hold"):
            errors = trace[k][1::2][mask] - observed[mask]
            result[k] = dict(rms_hpa=float(np.sqrt(np.mean(errors**2))), bias_hpa=float(errors.mean()))
    return result


def aggregate(rows):
    groups = {}
    for row in rows:
        key = row["model"], row["partition"], row["site"], row["window"]
        groups.setdefault(key, {}).setdefault(row["case"], {})[row["method"]] = row["rms_m"]
    summary = {}
    for (model, period, site, window), starts in groups.items():
        section = summary.setdefault(model, {}).setdefault(period, {}).setdefault(site, {}).setdefault(window, {})
        for method in (*ARMS, "decay"):
            pairs = [r for r in starts.values() if method in r]
            if not pairs:
                continue
            a = np.array([r["control"] for r in pairs])
            b = np.array([r[method] for r in pairs])
            section[method] = dict(n=len(pairs), control=float(np.mean(a)), method=float(np.mean(b)),
                                   wins=int((b < a).sum()), gain_pct=float(100*(1-np.mean(b)/np.mean(a))),
                                   median_m=float(np.median(b-a)), worst_m=float(np.max(b-a)))
    return summary


def screen(summary):
    stats = summary["ecmwf_ifs"]
    first = stats.get("year", {}).get("MRZ", {})
    primary = first.get("whole", {}).get("direct", {})
    day = first.get("first", {}).get("direct", {})
    regional = stats.get("early", {})
    repeat = regional.get("MRZ", {}).get("whole", {}).get("direct", {})
    other = [s for s in regional if s != "MRZ" and
             regional[s].get("whole", {}).get("direct", {}).get("gain_pct", -1) > 0]
    checks = dict(support=primary.get("n", 0) >= 9,
                  majority=2*primary.get("wins", 0) > primary.get("n", 0),
                  primary=primary.get("gain_pct", 0) > 0, repeat=repeat.get("gain_pct", 0) > 0,
                  companion=len(other) >= 2, first=day.get("gain_pct", -10) >= -5)
    return dict(checks=checks, passed=all(checks.values()), companions=other)


def evaluate(store, prior, raw, lock, out):
    prior_lock = sf.read(HERE/"weather-lock.json")
    sf.require(sf.read(lock/"weather-lock.json") == prior_lock and time.time() > prior_lock["sealed"], "prior issue")
    sf.require(prior_lock["source"] == sf.digest(HERE/"sources.json") and
               prior_lock["control"] == sf.digest(PRIOR/"predictions.json"), "source")
    for file, digest in prior_lock["software"].items():
        sf.require(sf.digest(HERE/file) == digest, "prior source")
    registry = sf.read(HERE / "sources.json")
    rows, pressure, support = [], {}, {}
    for key, issue, end, site, series, _ in runset(store, prior, raw, registry):
        token = key+"-"+GAUGES[site]
        partition = "year" if key.startswith("year") else ("early" if key.startswith("early") else "challenge")
        clipped = tuple({t: v for t, v in r.items() if t <= issue} for r in series[:2]) + (series[2],)
        previous = lookback(clipped, site, issue, end)
        for model in MODELS:
            name = token+"-"+model
            record = prior_lock["issues"].get(name, {})
            if "sha256" not in record:
                continue
            trace = predictions(lock, prior_lock, name)
            p, _ = cycle(raw, registry, site, key, issue, end, model)
            again, _ = issue_forecasts(previous, p, site)
            for method, values in again.items():
                np.testing.assert_array_equal(values, trace[method])
            levels, observations = outcomes(series, site, issue, end)
            pressure[name] = pressure_score(observations, trace)
            water = {k: v for k, v in trace.items() if not k.startswith("pressure")}
            every = 1 if site == "MRZ" else 2
            support[name] = {}
            for window, ids in split(levels, every):
                coverage, methods = score(levels, water, ids, every)
                support[name][window] = coverage
                for method, stats in methods.items():
                    rows.append(dict(case=key, site=site, model=model, partition=partition, window=window,
                                     samples=coverage["samples"], method=method, **stats))
    summary = aggregate(rows)
    out.mkdir(exist_ok=False)
    save(out / "summary.json", dict(screen=screen(summary), stats=summary, coverage=support, pressure=pressure,
                                    sealed=sf.digest(HERE/"weather-lock.json")))
    with (out / "errors.csv").open("x", newline="") as f:
        columns = list(dict.fromkeys(k for row in rows for k in row))
        writer = csv.DictWriter(f, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("store", "prior", "raw", "lock", "out"):
        p.add_argument(name, type=Path)
    evaluate(**vars(p.parse_args()))
