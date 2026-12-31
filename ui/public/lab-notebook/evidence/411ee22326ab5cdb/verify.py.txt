"""Score southern Delta stage, signed discharge and directional misses separately."""
from collections import defaultdict
import argparse
import csv
import json
from pathlib import Path

import numpy as np
from fork_grade import score
from impedance import OPTIONS
from project import RECEIPTS
from run import observations
from shear_score import X, digest, CASES, SITES


def verify(folder, receipt):
    for day in CASES:
        path = folder / (day + ".npz")
        assert digest(path) == receipt["cases"][day]["predictions"]
        with np.load(path, allow_pickle=False) as data:
            t = data["t"]
            assert t[0] == CASES[day]["issue"] + 900 and t[-1] == CASES[day]["last"]
            expected = 1328 if day == "11-19" else 1344
            assert len(t) == expected and np.all(np.diff(t) == 900)
            obs, hold = observations(X, day, t)
            for j, station in enumerate(SITES):
                for k, key in enumerate(("discharge", "gage_height")):
                    models = {n: data[n][:, j, k] for n in data.files if n != "t"}
                    if not k and station in hold and hold[station][1] <= 24:
                        models["hold"] = np.full(len(t), hold[station][0])
                    y = obs[station, 1 if k else 20]
                    detail = score(y, models, bool(k))
                    for period in ("all", "week1", "week2"):
                        part = detail[period]
                        for method, row in part["models"].items():
                            yield dict(start=day, station=station, measure=key, period=period,
                                       method=method, valid=detail["covered"], n=part["n"],
                                       rmse=float(np.sqrt(row["sse"] / part["n"])),
                                       mae=row["absolute"] / part["n"], raw_bias=row["bias"],
                                       wrong=row["wrong"])


def pooled(rows):
    held = {(x["start"], x["station"]) for x in rows if x["method"] == "hold"}
    for block in ("all", "other_four", "held_reference"):
        grouped = defaultdict(list)
        for r in rows:
            if not r["valid"] or block == "other_four" and r["start"] in RECEIPTS:
                continue
            if block == "held_reference":
                if r["measure"] != "discharge" or (r["start"], r["station"]) not in held:
                    continue
            elif r["method"] == "hold":
                continue
            grouped[r["station"], r["measure"], r["period"], r["method"]].append(r)
        for (station, key, period, method), series in sorted(grouped.items()):
            n = sum(r["n"] for r in series)
            yield dict(block=block, station=station, measure=key, period=period, method=method,
                       starts=len(series), n=n, rmse=float(np.sqrt(sum(r["n"] * r["rmse"]**2 for r in series) / n)),
                       mae=sum(r["n"] * r["mae"] for r in series) / n,
                       wrong=sum(r["wrong"] for r in series) if key == "discharge" else None)


def decide(starts, summary, treated):
    result = {}
    for mode in OPTIONS:
        def gains(table, key):
            by_case = defaultdict(dict)
            for row in table:
                by_case[key(row)][row["method"]] = row["rmse"]
            ratios = {}
            for addr, values in by_case.items():
                if values["base"] <= 0:
                    raise ValueError("Zero-error baseline requires separate review")
                ratios[addr] = [values[mode + "_" + d] / values["base"] for d in ("1", "0")]
            return ratios

        aggregate = gains([x for x in summary if x["block"] != "held_reference"],
                          lambda x: (x["station"], x["block"], x["measure"], x["period"]))
        weekly = gains([x for x in starts if x["period"] != "all" and x["valid"] and x["measure"] == "discharge"],
                       lambda x: (x["station"], x["start"], x["period"]))
        benefited = []
        for station in treated:
            all_cases = aggregate.get((station, "all", "discharge", "all"))
            other = aggregate.get((station, "other_four", "discharge", "all"))
            if not all_cases or not other or all_cases[0] > .99 or all_cases[1] >= 1. or max(other) >= 1.:
                continue
            if all(aggregate[station, "all", "discharge", week][0] < 1. for week in ("week1", "week2")):
                benefited.append(station)
        worst = max(max(v) for (_, b, _, p), v in aggregate.items() if b == "all" and p == "all")
        worst_week = max(max(v) for v in weekly.values())
        result[mode] = dict(benefited=benefited, worst=worst, worst_week=worst_week,
                            keep=bool(len(benefited) >= 2 and worst <= 1.01 and worst_week <= 1.05))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    receipt = json.loads((args.folder / "receipt.json").read_text())
    starts = list(verify(args.folder, receipt))
    summary = list(pooled(starts))
    decision = decide(starts, summary, receipt["treated"]["1"])
    for name, table in (("starts.csv", starts), ("pooled.csv", summary)):
        with (args.folder / name).open("x", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=table[0].keys(), lineterminator="\n")
            writer.writeheader()
            writer.writerows(table)
    (args.folder / "decision.json").write_text(json.dumps(decision, indent=2, allow_nan=False) + "\n")
    print(decision)


if __name__ == "__main__":
    main()
