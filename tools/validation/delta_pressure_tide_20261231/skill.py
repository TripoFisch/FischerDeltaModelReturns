"""Score the sealed arms on matching gauge times. Never fill a missing target."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path
import time

import numpy as np

from marine import GAUGES, save
from hindcast_data import HERE, STEP, cases, future, panel, past, sf
from forward import ARMS, forecast
from tidefit import fit


def score(obs, models, ids, every):
    valid = ids[np.isfinite(obs[ids])]
    used = len(np.unique(valid // (4//every)))
    expected = len(ids) // (4//every)
    coverage = dict(hours=used, expected=expected, samples=len(valid), qualified=used >= .8*expected)
    if not coverage["qualified"]:
        return coverage, {}
    u = valid * every + every - 1
    y = obs[valid]
    delta = {name: estimate[u] - y for name, estimate in models.items()}
    out = {}
    for name, differences in delta.items():
        sf.require(np.isfinite(differences).all(), "prediction support")
        out[name] = dict(rms_m=float(np.sqrt(np.mean(differences**2))), bias_m=float(np.mean(differences)),
                         centred_m=float(np.std(differences)))
        if expected >= 7*24 and name != "hold":
            # The harmonic helper uses 15-minute indices. Supply the actual
            # half-hour clock for the NOAA validation stations.
            observed = np.full(len(models[name]), np.nan)
            observed[u] = y
            result = fit(u, dict(observed=observed, method=models[name]), .03048)
            if result["status"] == "ok":
                out[name]["m2_min"] = result["estimates"]["method"]["error_min"]
    return coverage, out


def verify(records, token, folder):
    rec = records["cases"][token]
    file = folder / (token + ".npz")
    sf.require(sf.digest(file) == rec["sha256"], "previous trial")
    with np.load(file) as z:
        return dict(z)


def paired(rows):
    results = {}
    for site in GAUGES:
        for partition in ("early", "challenge"):
            for span in ("whole", "first", "last"):
                here = [r for r in rows if (r["site"], r["partition"], r["window"]) == (site, partition, span)]
                for method in (*ARMS, "signed", "clipped", "hold"):
                    pairs = []
                    for trial in here:
                        if trial["method"] == method:
                            base, = [r for r in here if r["case"] == trial["case"] and r["method"] == "control"]
                            pairs.append((base["rms_m"], trial["rms_m"], base["bias_m"], trial["bias_m"]))
                    if not pairs:
                        continue
                    a, b, c, d = np.array(pairs).T
                    stats = dict(n=len(a), control=float(a.mean()), trial=float(b.mean()),
                                 wins=int((b < a).sum()), delta=float((b-a).mean()),
                                 median_delta=float(np.median(b-a)), improvement_pct=float(100*(1-b.mean()/a.mean())),
                                 abs_bias=[float(abs(c).mean()), float(abs(d).mean())],
                                 worst_increase=float((b-a).max()))
                    results.setdefault(partition, {}).setdefault(method, {}).setdefault(site, {})[span] = stats
    return results


def evaluate(store, root, forecasts, out):
    record = sf.read(HERE / "predictions.json")
    sf.require(record == sf.read(forecasts / "predictions.json") and time.time() > record["sealed"], "prior seal")
    for name, digest in record["software"].items():
        sf.require(sf.digest(HERE/name) == digest, "model source")
    rows, coverage = [], {}
    for site in GAUGES:
        series, receipt = panel(store, root, site)
        sf.require(receipt == record["sites"][site], "site receipt")
        every = 1 if site == "MRZ" else 2
        for key, issue, end in cases():
            token = key + "-" + GAUGES[site]
            if "skipped" in record["cases"][token]:
                continue
            models = verify(record, token, forecasts)
            # Drop all observed records after cutoff and reproduce every
            # arm. The astronomical tide extends through the forecast.
            clipped = tuple({t: z for t, z in a.items() if t <= issue} for a in series[:2]) + (series[2],)
            args = past(clipped, site, issue, end)
            again, _ = forecast(*args, (end - issue)//3600, site == "MRZ")
            sf.require(set(models) == set(again), "cutoff-sensitive support")
            for k in models:
                np.testing.assert_array_equal(models[k], again[k])
            y = future(series[0], site, issue, end)
            n = (end-issue)//(every*STEP)
            sf.require(len(y) == n, "time alignment")
            ids = np.arange(n)
            coverage[token] = {}
            for span, group in (("whole", ids), ("first", ids[:96//every]), ("last", ids[7*96//every:])):
                status, methods = score(y, models, group, every)
                coverage[token][span] = status
                for method, metrics in methods.items():
                    rows.append(dict(case=key, site=site, method=method, window=span,
                                     partition="early" if key.startswith("early") else "challenge",
                                     samples=status["samples"], **metrics))
    stats = paired(rows)
    gauge = {}
    for method in ARMS:
        results = stats["early"][method]
        supported = all(results.get(site, {}).get("whole", {}).get("n", 0) >= 12 for site in GAUGES)
        base = results["MRZ"]["whole"]
        away = sum(results[s]["whole"]["delta"] < 0 for s in results if s != "MRZ")
        first = results["MRZ"]["first"]
        passed = (supported and base["delta"] < 0 and 2 * base["wins"] > base["n"] and away >= 2 and
                  first["n"] >= 12 and first["improvement_pct"] >= -5)
        gauge[method] = dict(support=supported, transfer=away, eligible=passed)
    out.mkdir(exist_ok=False)
    with (out / "paired.csv").open("x", newline="") as f:
        columns = list(dict.fromkeys(k for r in rows for k in r))
        writer = csv.DictWriter(f, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    save(out / "outcome.json", dict(summary=stats, screen=gauge, coverage=coverage,
                                    prior=sf.digest(HERE / "predictions.json")))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("store", "root", "forecasts", "out"):
        p.add_argument(name, type=Path)
    evaluate(**vars(p.parse_args()))
