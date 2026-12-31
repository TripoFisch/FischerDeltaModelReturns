"""Verify frozen candidates against later gauge readings. There is no forecast-fitting step here."""
from collections import Counter, defaultdict
from contextlib import closing
import argparse
import csv
import hashlib
import json
from math import sqrt
from pathlib import Path
from statistics import median

import numpy as np
from fdmr_runner import contest, ledger
from memory import NAMES
from predict import BAY, DAY, DIRECTIONS, END, START, UNITS

BLOCKS = ("early", "later", "laterLow", "laterHigh", "full", "first3", "last7")


def scope(row):
    if row["reach"] == "delta":
        return "delta"
    if row["region"] == BAY:
        return "bay_rivers" if row["param"] == "discharge" else "bay_salinity"
    return row["region"]


def paired(row, times, values):
    chosen = {}
    for i, t in enumerate(row["targets"]):
        if not row["pub"] < t <= END:
            continue
        j = ledger._nearest(times, t)
        if j is None:
            continue
        measured = int(times[j])
        if not row["pub"] < measured <= END:
            continue
        sample = (abs(t - measured), t, i, float(values[j]))
        chosen[measured] = min(sample, chosen.get(measured, sample))
    return chosen


def score(path, observations):
    db = contest._Observations(observations)
    archive = {}
    stats = {}
    seen = set()
    audit = defaultdict(Counter)
    with path.open() as f:
        for line in f:
            row = json.loads(line)
            loc = row["source"], row["site"], row["param"]
            area = scope(row)
            minute = (area, loc, row["issue"] // DAY)
            if minute in seen:
                raise ValueError("Repeated issue-day series")
            seen.add(minute)
            if loc not in archive:
                if db.unit(*loc) != UNITS[row["param"]]:
                    raise ValueError("Unit mismatch")
                _, times, values = ledger._readings(db, *loc, None, START, END)
                use = (times <= END) & np.isfinite(values)
                archive[loc] = times[use], values[use]
            times, values = archive[loc]
            checks = paired(row, times, values)
            issued_day = (row["issue"] - START) // DAY + 1
            k = area + "-" + row["param"]
            audit[k]["starts"] += 1
            audit[k]["analogs"] += int(bool(row["analogs"]))
            full = (row["pub"] + 14 * DAY <= END and
                    len({(s[1] - row["pub"] - 1) // DAY for s in checks.values()}) == 14)
            audit[k]["full"] += int(full)
            audit[k]["targets_elapsed"] += sum(t <= END for t in row["targets"])
            audit[k]["verified"] += len(checks)
            lo, hi = row["limits"]
            for measured, (_, t, i, actual) in checks.items():
                day = 1 + (t - row["pub"] - 1) // DAY
                selections = []
                if 4 <= issued_day <= 10 and day <= 3 and t < START + 14 * DAY:
                    selections.append("early")
                if 17 <= issued_day <= 27 and day <= 3:
                    selections.append("later")
                    if actual <= lo:
                        selections.append("laterLow")
                    if actual >= hi:
                        selections.append("laterHigh")
                if full:
                    selections.append("full")
                    if day <= 3:
                        selections.append("first3")
                    elif day >= 8:
                        selections.append("last7")
                for block in selections:
                    key = area, row["param"], block, row["source"], row["site"]
                    record = stats.setdefault(key, dict(times=set(), starts=set(), pairs=0, errors=defaultdict(list)))
                    record["times"].add(measured)
                    record["starts"].add(row["issue"])
                    record["pairs"] += 1
                    for name, series in row["forecast"].items():
                        record["errors"][name].append(series[i] - actual)
    return stats, audit


def tables(stats):
    summary, stations = [], []
    areas = defaultdict(list)
    for key, record in sorted(stats.items()):
        area, variable, block, source, site = key
        row = dict(area=area, variable=variable, unit=UNITS[variable], block=block, source=source, site=site,
                   pairs=record["pairs"], unique_readings=len(record["times"]), starts=len(record["starts"]))
        for name, values in record["errors"].items():
            if len(values) != row["pairs"] or not np.isfinite(values).all():
                raise ValueError("Unequal sample")
            detail = dict(**row, model=name, rmse=sqrt(float(np.mean(np.square(values)))),
                          mae=float(np.mean(np.abs(values))), bias=float(np.mean(values)))
            stations.append(detail)
            areas[area, variable, block, name].append(detail)
    for key, rows in sorted(areas.items()):
        area, variable, block, name = key
        pairs = sum(r["pairs"] for r in rows)
        result = dict(area=area, variable=variable, unit=UNITS[variable], block=block, model=name,
                      stations=len(rows), pairs=pairs, unique_readings=sum(r["unique_readings"] for r in rows),
                      rmse=median(r["rmse"] for r in rows), mae=sum(r["mae"]*r["pairs"] for r in rows)/pairs)
        for control in ("issued", "hold", "DSM2"):
            ref = areas.get((area, variable, block, control))
            if ref:
                assert [(r["source"], r["site"], r["pairs"]) for r in rows] == [
                    (r["source"], r["site"], r["pairs"]) for r in ref]
            result["wins_" + control] = sum(r["rmse"] < q["rmse"] for r, q in zip(rows, ref)) if ref else None
            result["ties_" + control] = sum(r["rmse"] == q["rmse"] for r, q in zip(rows, ref)) if ref else None
        summary.append(result)
    return stations, summary


def decide(rows):
    index = {(r["area"], r["variable"], r["block"], r["model"]): r for r in rows}
    out = []
    for area, variable in sorted({(r["area"], r["variable"]) for r in rows}):
        for name in NAMES[DIRECTIONS[variable]]:
            result = dict(area=area, variable=variable, model=name)
            reasons = []
            for block in BLOCKS:
                value = index.get((area, variable, block, name))
                original = index.get((area, variable, block, "issued"))
                ratio = value["rmse"] / original["rmse"] if value and original and original["rmse"] else None
                result[block] = ratio
                if block not in ("early", "later", "laterLow", "laterHigh", "full", "last7"):
                    continue
                if ratio is None:
                    reasons.append("missing-" + block)
                elif block in ("early", "later") and ratio >= 1:
                    reasons.append(block)
                elif block in ("laterLow", "laterHigh", "full", "last7") and ratio > 1.05:
                    reasons.append(block)
                if block == "later" and value and value["wins_issued"] * 2 <= value["stations"]:
                    reasons.append("site-majority")
            result["verdict"] = "followup" if not reasons else "withhold"
            result["limits"] = ",".join(reasons)
            out.append(result)
    return out


def save(path, rows):
    if not rows:
        raise ValueError("No checks")
    with path.open("x", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frozen", type=Path)
    parser.add_argument("observations", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with closing(contest._read_only(args.observations)) as measurements:
        stats, audit = score(args.frozen, measurements)
    stations, summary = tables(stats)
    decisions = decide(summary)
    for family in NAMES:
        out = args.output / family
        out.mkdir(exist_ok=False, parents=True)
        for filename, rows in (("sites", stations), ("summary", summary), ("screen", decisions)):
            save(out / (filename + ".csv"), [r for r in rows if DIRECTIONS[r["variable"]] == family])
        meta = dict(frozen_sha256=hashlib.sha256(args.frozen.read_bytes()).hexdigest(),
                    checks={k: v for k, v in audit.items() if DIRECTIONS[k.rsplit("-",1)[1]] == family})
        (out / "support.json").write_text(json.dumps(meta, indent=2, sort_keys=True)+"\n", encoding="utf8")


if __name__ == "__main__":
    main()
