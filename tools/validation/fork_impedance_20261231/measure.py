"""Evaluate frozen hydraulic experiments with direct quarter-hour observations."""
from collections import defaultdict
import argparse
import csv
import json
from pathlib import Path

import numpy as np
from fork_project import DATES, SITES, OLD
from fork_grade import score, observe
from meter_audit import PIN, parse, times
from shear_score import digest
from impedance import OPTIONS


def verify(folder, meter):
    receipt = json.loads((folder / "receipt.json").read_text())
    checks = OLD.parent / "sutter_meter_coverage_20261230" / "paired.json"
    source = json.loads(checks.read_text())["pages"]
    stations = OLD / "seasonbend-sensors.npz"
    assert digest(stations) == PIN
    with np.load(stations, allow_pickle=False) as old:
        for label in DATES.values():
            path = folder / (label + ".npz")
            assert digest(path) == receipt["cases"][label]["predictions"]
            page = meter / (label + ".json")
            assert digest(page) == source[page.name]["sha256"]
            t = times(label)
            obs, _ = parse(json.loads(page.read_text()), t)
            with np.load(path, allow_pickle=False) as data:
                np.testing.assert_array_equal(data["t"], t)
                assert len(t) == 1344 and np.all(np.diff(t) == 900)
                for j, station in enumerate(SITES):
                    strong = np.zeros(len(t), dtype=bool)
                    for k, key in enumerate(("discharge", "gage_height")):
                        if station in ("SUT", "SSS"):
                            z, q, v = [obs[station, c] for c in (1, 20, 21)]
                            valid = np.isfinite(z + q + v)
                            y = np.where(valid, z if k else q, np.nan)
                            if not k:
                                strong = valid & (q*v > 0.) & (abs(q) > 5.) & (abs(v) > .05)
                        else:
                            y = observe(old[label + "_" + station + "_" + key], t)[0]
                        models = {n: data[n][:, j, k] for n in ("base", "dsm", "earlier", *OPTIONS)}
                        detail = score(y, models, bool(k))
                        for period, subset in (("all", slice(None)), ("week1", slice(0, 672)),
                                               ("week2", slice(672, None))):
                            part = detail[period]
                            for method, row in part["models"].items():
                                confirm = strong[subset] if not k else np.zeros_like(strong[subset])
                                a = models[method][subset]
                                opposed = confirm & (abs(a) > 5.) & (a * y[subset] < 0)
                                yield dict(start=label, station=station, measure=key, period=period,
                                           method=method, valid=detail["covered"], n=part["n"],
                                           rmse=float(np.sqrt(row["sse"] / part["n"])),
                                           mae=row["absolute"] / part["n"], raw_bias=row["bias"],
                                           wrong=row["wrong"], strong=int(confirm.sum()),
                                           opposed=int(opposed.sum()))


def aggregate(rows):
    matched = defaultdict(list)
    for row in rows:
        if row["valid"]:
            matched[row["station"], row["measure"], row["period"], row["method"]].append(row)
    for (station, measure, period, method), series in sorted(matched.items()):
        n = sum(r["n"] for r in series)
        yield dict(station=station, measure=measure, period=period, method=method, n=n, starts=len(series),
                   rmse=float(np.sqrt(sum(r["n"] * r["rmse"]**2 for r in series) / n)),
                   mae=sum(r["n"] * r["mae"] for r in series) / n,
                   strong=sum(r["strong"] for r in series), opposed=sum(r["opposed"] for r in series))


def verdict(rows, pooled):
    ref = {(r["station"], r["measure"]): r for r in pooled if r["period"] == "all" and r["method"] == "base"}
    by_week = {(r["station"], r["start"], r["period"]): r["rmse"] for r in rows
               if r["method"] == "base" and r["measure"] == "discharge" and r["valid"] and r["period"] != "all"}
    sut = "SUT", "discharge"
    ref_dsm = next(r["rmse"] for r in pooled if r["period"] == "all" and r["method"] == "dsm"
                   and (r["station"], r["measure"]) == sut)
    result = {}
    for mode in OPTIONS:
        values = {(r["station"], r["measure"]): r for r in pooled if r["period"] == "all" and r["method"] == mode}
        ratio = {s: values[s]["rmse"] / ref[s]["rmse"] for s in ref}
        weeks = {(r["station"], r["start"], r["period"]): r["rmse"] for r in rows
                 if r["method"] == mode and r["measure"] == "discharge" and r["valid"] and r["period"] != "all"}
        largest = max(weeks[s] / by_week[s] for s in by_week)
        checks = dict(sutter=bool(ratio[sut] <= .99), dsm=bool(values[sut]["rmse"] < ref_dsm),
                      direction=values[sut]["opposed"] < ref[sut]["opposed"],
                      pooled=max(ratio.values()) < 1.01, weekly=largest <= 1.05)
        result[mode] = dict(checks=checks, keep=all(checks.values()), worst_weekly_ratio=largest,
                            max_pooled_ratio=max(ratio.values()))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("meter", type=Path)
    args = parser.parse_args()
    rows = list(verify(args.folder, args.meter))
    grouped = list(aggregate(rows))
    for name, table in (("starts.csv", rows), ("pooled.csv", grouped)):
        with (args.folder / name).open("x", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=table[0].keys(), lineterminator="\n")
            writer.writeheader()
            writer.writerows(table)
    decision = verdict(rows, grouped)
    (args.folder / "decision.json").write_text(json.dumps(decision, indent=2, allow_nan=False) + "\n")
    print(decision)


if __name__ == "__main__":
    main()
