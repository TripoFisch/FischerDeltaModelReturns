"""Grade monthly replays separately from starts with a gauge receipt."""
from collections import defaultdict
from contextlib import closing
from datetime import datetime, timezone
import json
from pathlib import Path
from statistics import median
import sys

import numpy as np

from fdmr_runner import contest
from pairs import digest
from river_guidance_20261231.verify import save
from seasons import H, DAY, station_id, LAST_MONTHLY


def measured(db, row):
    site, start = row["site"], row["start"]
    key = station_id(db, row["source"], site)
    if row["cohort"] == "monthly":
        assert start + 14*DAY < LAST_MONTHLY
    else:
        assert row["initial"]["received"]
    result = np.full(336, np.nan)
    records = db.execute("""SELECT t,value FROM obs WHERE series_id=? AND t>? AND t<=?
                            AND t % 3600=0 AND value IS NOT NULL""", (key, start, start + 14*DAY))
    for t, value in records:
        if np.isfinite(value):
            result[(t-start)//H-1] = value
    return result


def buckets(db, records):
    missed = []
    groups = defaultdict(list)
    for r in records:
        stamp = datetime.fromtimestamp(r["start"], timezone.utc)
        cohort = r["cohort"]
        site = r["site"]
        base = dict(start=stamp.date().isoformat(), cohort=cohort, site=site)
        if "missing" in r:
            missed.append(dict(base, cause=r["missing"]))
            continue
        y = measured(db, r)
        valid = np.isfinite(y)
        if valid.reshape(14, 24).sum(axis=1).min() < 18:
            missed.append(dict(base, cause="coverage"))
            continue
        values = r["values"]
        end = len(values["cnrfc"])
        assert 192 <= end <= 240
        for block, a, b in (("shared", 0, end), ("day1", 0, 24), ("later", 24, end),
                            ("full14", 0, 336), ("beyond", end, 336)):
            s = slice(a, b)
            sel = valid[s]
            for model in values:
                if model == "cnrfc" and b > end:
                    continue
                error = (np.asarray(values[model])[s]-y[s])[sel]
                assert np.isfinite(error).all() and len(error)
                groups[cohort, block, site, model].append(error)
                if block == "shared" and cohort == "monthly":
                    season = ("DJF", "MAM", "JJA", "SON")[(stamp.month % 12)//3]
                    groups[cohort, season, site, model].append(error)
    return groups, missed


def station_table(groups):
    for (cohort, block, site, model), samples in sorted(groups.items()):
        all_errors = np.concatenate(samples)
        yield dict(cohort=cohort, block=block, site=site, model=model,
                   starts=len(samples), pairs=len(all_errors),
                   rmse=float(np.sqrt((all_errors**2).mean())), mae=float(abs(all_errors).mean()),
                   bias=float(all_errors.mean()))


def rollup(stations):
    ref = {(r["cohort"], r["block"], r["site"], r["model"]):r for r in stations}
    for cohort, block, model in sorted({(r["cohort"], r["block"], r["model"]) for r in stations}):
        rows = [r for r in stations if (r["cohort"], r["block"], r["model"]) == (cohort, block, model)]
        n = sum(s["pairs"] for s in rows)
        report = dict(cohort=cohort, block=block, model=model, stations=len(rows), pairs=n,
                      starts=sum(s["starts"] for s in rows),
                      rmse=median(s["rmse"] for s in rows),
                      mae=sum(s["mae"]*s["pairs"] for s in rows)/n)
        for other in ("hold", "join", "change", "cnrfc"):
            diffs = []
            losses, small = [], []
            for r in rows:
                q = ref.get((cohort, block, r["site"], other))
                if q is None:
                    assert other == "cnrfc" and block in ("beyond", "full14")
                    continue
                assert q["pairs"] == r["pairs"] and q["starts"] == r["starts"]
                d = r["rmse"] - q["rmse"]
                diffs.append(d)
                if d > max(1.e-9, .1*q["rmse"]):
                    losses.append(r["site"])
                if -q["rmse"]*.01 < d < -1.e-9:
                    small.append(r["site"])
            report["wins_"+other] = sum(d < -1.e-9 for d in diffs) if diffs else None
            report["ties_"+other] = sum(abs(d) <= 1.e-9 for d in diffs) if diffs else None
            report["small_"+other] = " ".join(small)
            report["loss_"+other] = " ".join(losses)
        yield report


def gates(table):
    lookup = {(r["cohort"], r["block"], r["model"]): r for r in table}
    decisions = {}
    seasons = ("DJF", "MAM", "JJA", "SON")
    for model in ("change", "block", "daily", "restricted"):
        misses = []
        decisions[model] = misses
        candidate = lookup.get(("monthly", "shared", model))
        if candidate is None:
            misses.append("empty")
            continue
        if sum(lookup.get(("monthly", k, model), {}).get("stations", 0) >= 10 for k in seasons) < 3:
            misses.append("coverage")
        if candidate["wins_cnrfc"]*3 < 2*candidate["stations"]:
            misses.append("station wins")
        for other in ("join", "cnrfc", "change"):
            if other == model:
                continue
            for metric in ("rmse", "mae"):
                if candidate[metric] >= lookup["monthly", "shared", other][metric]:
                    misses.append(f"shared {other} {metric}")
        for block in ("day1", *seasons):
            score = lookup.get(("monthly", block, model))
            if score and score["rmse"] > 1.05*lookup["monthly", block, "join"]["rmse"]:
                misses.append(block+" protection")
        if lookup["monthly", "full14", model]["rmse"] > lookup["monthly", "full14", "hold"]["rmse"]:
            misses.append("full window hold")
    return decisions


def assess(folder, snapshot):
    path = folder/"forecasts.jsonl"
    assert digest(path) == json.loads((folder/"receipt.json").read_text())["output"]
    records = [json.loads(s) for s in path.read_text().splitlines()]
    assert len(records) == len({(r["start"], r["site"]) for r in records}) == 210
    with closing(contest._read_only(snapshot.resolve())) as db:
        groups, missing = buckets(db, records)
    stations = list(station_table(groups))
    scores = list(rollup(stations))
    if missing:
        save(folder/"missing.csv", missing)
    if scores:
        save(folder/"stations.csv", stations)
        save(folder/"summary.csv", scores)
    result = dict(gates=gates(scores), missing=len(missing),
                  max_volume_error=max((x for r in records for x in r.get("closure", {}).values()), default=None))
    (folder/"checks.json").write_text(json.dumps(result, indent=2)+"\n")
    print(result)


if __name__ == "__main__":
    assess(*map(Path, sys.argv[1:]))
