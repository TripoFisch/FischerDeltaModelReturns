"""Record coverage at one early checkpoint without re-fetching or changing trials."""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = dict(delta="delta_cross_site_20261231/receipt.json", pump="canal_pump_views_20261231/pump-lock.json",
             banks="canal_banks_holdout_20261231/sealed.json", wind="bay_wind_holdout_20261231/weather-lock.json",
             radar="san_pablo_native_closure_20261231/shear-receipt.json")


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def stamp(token):
    return int(datetime.strptime(token, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc).timestamp())


def check(test, message):
    if not test:
        raise ValueError(message)


def summarize(root, delta, pump, wind, output):
    tags = dict(delta=delta, pump=pump, wind=wind)
    check(all(stamp("20261231T073000Z") <= stamp(t) < stamp("20261231T100000Z") for t in tags.values()),
          "wrong checkpoint")
    prior = {k: HERE.parent/v for k, v in FILES.items()}
    files = dict(delta=root/("delta-independent-score-"+delta)/"scores.json",
                 pump=root/("pump-score-"+pump)/"score.json", banks=root/("banks-score-"+pump+".json"),
                 wind=root/("wind-score-"+wind)/"result.json", radar=root/"northbay-radar-0620.json")
    mon = root/"monitor-0715/receipt.json"
    monitor = read(mon)["request"]
    check(digest(root/"monitor-0715/fdmr.sqlite") == monitor["sha256"], "monitor digest")
    receipts = {k: dict(prior=digest(prior[k]), result=digest(v)) for k, v in files.items()}
    ledgers = [files["delta"].with_name("measurements.json"), files["pump"].with_name("ledger.json"),
               files["wind"].with_name("ledger.json")]
    for k, f in zip(("delta","pump","wind"), ledgers):
        receipts[k]["ledger"] = digest(f)
    report = dict(checkpoint=tags, inputs=receipts, monitor=monitor,
                  samples_only=True, public_model_change=False)
    matched = read(files["delta"])
    check(matched["issue"] == read(prior["delta"])["file"] and not matched["horizon_elapsed"], "station lock")
    per_site = {}
    for name, checks in matched["sites"].items():
        per_site[name] = {k: {n: trial[n] for n in ("hours", "readings", "complete")}
                          for k, trial in checks.items()}
    report["delta"] = dict(last=matched["latest"], revisions=matched["revisions"], sites=per_site)
    summary = read(files["pump"])
    check(summary["issue"] == read(prior["pump"])["forecast_sha256"] and not summary["horizon_elapsed"], "pump lock")
    entries = {}
    for site, points in summary["stations"].items():
        entries[site] = []
        for loc in points:
            rows = {}
            for item, values in loc["quantities"].items():
                rows[item] = {k: {i: r[i] for i in ("matched","observed","expected","full_days","improves")}
                              for k, r in values["comparisons"].items()}
            entries[site].append(dict(segment=loc["segment"], support=rows))
    report["pump"] = dict(last=summary["latest_capture"], stations=entries)
    bank = read(files["banks"])
    check(bank["parent_score"] == receipts["pump"]["result"] and bank["records"] == receipts["pump"]["ledger"] and
          bank["trial"] == read(prior["banks"])["estimates"] and not bank["horizon_elapsed"], "Banks receipt")
    report["banks"] = dict(observed=bank["observed"], complete=bank["horizon_elapsed"], decision=bank["all_pass"])
    met = read(files["wind"])
    check(met["sites_sha256"] == read(prior["wind"])["sites_sha256"], "wind receipt")
    sites = {}
    for site, sensors in met["stations"].items():
        sites[site] = {}
        for level, values in sensors.items():
            sites[site][level] = {mode:{segment:{k: item[k] for k in
                ("samples", "reporting_hours", "elapsed_hours", "expected_hours")} for segment, item in values[mode].items()}
                for mode in ("hourly","actual_times")}
    report["wind"] = dict(last=met["last_capture"], stations=sites, decision=met["decision"])
    radar = read(files["radar"])
    check(radar["receipt"] == receipts["radar"]["prior"], "surface current receipt")
    omissions = Counter(r["omitted"] for r in radar["records"] if "omitted" in r)
    report["radar"] = dict(received=radar["source"]["acquired"], window=radar["source"]["window"],
                           radar=radar["source"]["radar"], paired=radar["paired"], scheduled=radar["hours"],
                           omitted=dict(omissions), scope=radar["scope"])
    with output.open("x") as f:
        json.dump(report, f, indent=2, sort_keys=True, allow_nan=False)
        f.write("\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    for key in ("delta","pump","wind"):
        p.add_argument(key)
    p.add_argument("output", type=Path)
    summarize(**vars(p.parse_args()))
