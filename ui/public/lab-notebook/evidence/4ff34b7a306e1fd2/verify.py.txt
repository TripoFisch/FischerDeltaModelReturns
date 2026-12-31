"""Independently score the frozen flow forecasts after generation has completed."""
import argparse
from collections import defaultdict
from contextlib import closing
import hashlib
import json
from pathlib import Path

import numpy as np
from fdmr_runner import contest, ledger
from assess import paired, save, scope, tables
from predict import DAY, END, START


def blocks(row, t, actual, complete):
    start = 1 + (row["issue"] - START) // DAY
    day = 1 + (t - row["pub"] - 1) // DAY
    if 4 <= start <= 10 and day <= 3 and t < START + 14 * DAY:
        yield "early"
    if 17 <= start <= 27 and day <= 3:
        yield "later"
        if actual <= row["limits"][0]:
            yield "laterLow"
        if actual >= row["limits"][1]:
            yield "laterHigh"
    if 28 <= start <= 30 and day == 1 and row["pub"] + DAY <= END:
        yield "newest"
    if complete:
        yield "full"
        if day <= 3:
            yield "first3"
        if day >= 8:
            yield "last7"


def score(path, observations):
    db = contest._Observations(observations)
    cache = {}
    stats = {}
    for line in path.read_text().splitlines():
        row = json.loads(line)
        addr = row["source"], row["site"], row["param"]
        if addr not in cache:
            assert db.unit(*addr) == "m3/s"
            _, t, v = ledger._readings(db, *addr, None, START, END)
            keep = (t <= END) & np.isfinite(v)
            cache[addr] = t[keep], v[keep]
        matches = paired(row, *cache[addr])
        complete = (row["pub"] + 14 * DAY <= END
                    and len({(s - row["pub"] - 1) // DAY for _, s, _, _ in matches.values()}) == 14)
        assert row["last"] <= row["issue"] <= row["pub"]
        for measured, (_, target, i, actual) in matches.items():
            for key in blocks(row, target, actual, complete):
                idx = scope(row), row["param"], key, row["source"], row["site"]
                data = stats.setdefault(idx, dict(times=set(), starts=set(), pairs=0, fit=set(),
                                                  errors=defaultdict(list)))
                data["times"].add(measured)
                data["starts"].add(row["issue"])
                if row["fit"] is not None:
                    data["fit"].add(row["issue"])
                data["pairs"] += 1
                for name, series in row["forecast"].items():
                    data["errors"][name].append(series[i] - actual)
    stations, summary = tables(stats)
    by_site = {}
    for row in stations:
        idx = tuple(row[k] for k in ("area", "variable", "block", "source", "site"))
        row["active_starts"] = len(stats[idx]["fit"])
        by_site.setdefault(idx, {})[row["model"]] = row
    for row in summary:
        matched = [x for k, x in by_site.items() if k[:3] == (row["area"], row["variable"], row["block"])]
        row["active_sites"] = sum(x["issued"]["active_starts"] > 0 for x in matched)
        row["losses_strict"] = sum(x[row["model"]]["rmse"] > x["strict"]["rmse"] for x in matched)
        row["wins_strict"] = sum(x[row["model"]]["rmse"] < x["strict"]["rmse"] for x in matched)
    return stations, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("readings", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    digests = json.loads((args.folder / "receipt.json").read_text())["files"]
    args.output.mkdir()
    with closing(contest._read_only(args.readings.resolve())) as db:
        for mode, digest in digests.items():
            path = args.folder / (mode + ".jsonl")
            if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError("Frozen forecast file changed")
            stations, summary = score(path, db)
            save(args.output / (mode + "-sites.csv"), stations)
            save(args.output / (mode + "-summary.csv"), summary)
            print(mode, len(stations), "station rows")


if __name__ == "__main__":
    main()
