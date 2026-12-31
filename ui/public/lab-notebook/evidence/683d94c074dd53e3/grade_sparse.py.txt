"""Issue-time station response recovery and its separate measured accuracy."""

import argparse
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

from grade_tidal import FOCUS, UNITS, centered, clock, omission, rms, write
from tidal_archive import EC, PARAMETERS

from sparse_sample import evaluate
from sparse_wave import MODES

METHODS = ("issued", "early", *MODES)
WINDOWS = ("late", "day14", "all14")


def recovery(fits):
    by_station = defaultdict(list)
    for (param, site, _), trial in fits.items():
        by_station[param, site].append(trial)
    for (param, site), trials in sorted(by_station.items()):
        for day in (1, 2):
            for mode in MODES:
                available = [
                    t.recovery[day, mode] for t in trials if (day, mode) in t.recovery
                ]
                energy = math.fsum(r[0] for r in available)
                sse = math.fsum(r[1] for r in available)
                yield {
                    "parameter": param,
                    "site": site,
                    "day": day,
                    "mode": mode,
                    "starts": len(available),
                    "points": 4 * len(available),
                    "energy": energy,
                    "sse": sse,
                    "ratio": math.sqrt(sse / energy) if energy else None,
                }


def clocks(fits):
    for (param, site, pub), trial in sorted(fits.items()):
        yield {
            "parameter": param,
            "site": site,
            "publication": clock(pub),
            "status": trial.status,
            "forecast_points": len(trial.changes),
            "early_days": len(trial.recovery) // len(MODES),
        }


def scores(records):
    for (param, site), samples in sorted(records.items()):
        for window in WINDOWS:
            first = {"late": 3, "day14": 14, "all14": 1}[window]
            rows = [s for s in samples if s.day >= first]
            held = [s for s in rows if s.held is not None]
            daily = defaultdict(list)
            for s in rows:
                daily[s.pub, s.day].append(s)
            for i, mode in enumerate(METHODS):
                yield {
                    "parameter": param,
                    "unit": UNITS[param],
                    "site": site,
                    "period": window,
                    "mode": mode,
                    "starts": len({s.pub for s in rows}),
                    "pairs": len(rows),
                    "readings": len({s.measured for s in rows}),
                    "singletons": sum(len(b) == 1 for b in daily.values()),
                    "eligible_late": sum(
                        s.day >= 3 and s.status == "eligible" for s in rows
                    ),
                    "total": rms(s.errors[i] for s in rows),
                    "within": centered(daily.values(), i),
                    "DSM2": rms(s.reference for s in rows),
                    "hold_pairs": len(held),
                    "hold": rms(s.held for s in held),
                    "on_hold": rms(s.errors[i] for s in held),
                    "min_gain_omit_date": omission(rows, i),
                }


def rollup(table):
    for param in PARAMETERS:
        for window in WINDOWS:
            group = [
                r for r in table if r["period"] == window and r["parameter"] == param
            ]
            control = {r["site"]: r["total"] for r in group if r["mode"] == "issued"}
            for mode in METHODS:
                rows = [r for r in group if r["mode"] == mode]
                available = [r for r in rows if r["hold_pairs"]]
                yield {
                    "parameter": param,
                    "unit": UNITS[param],
                    "period": window,
                    "mode": mode,
                    "sites": len(rows),
                    "pairs": sum(r["pairs"] for r in rows),
                    "singletons": sum(r["singletons"] for r in rows),
                    "eligible_late": sum(r["eligible_late"] for r in rows),
                    "mean": mean(r["total"] for r in rows),
                    "median": median(r["total"] for r in rows),
                    "mean_DSM2": mean(r["DSM2"] for r in rows),
                    "median_DSM2": median(r["DSM2"] for r in rows),
                    "beat_DSM2": sum(r["total"] < r["DSM2"] for r in rows),
                    "hold_sites": len(available),
                    "beat_hold": sum(r["on_hold"] < r["hold"] for r in available),
                    "improved": sum(r["total"] < control[r["site"]] for r in rows),
                    "worse_5pct": sum(
                        r["total"] > 1.05 * control[r["site"]] for r in rows
                    ),
                }


def screen(table, totals, recovered):
    grid = {
        (r["site"], r["period"], r["mode"]): r for r in table if r["parameter"] == EC
    }
    region = {(r["parameter"], r["period"], r["mode"]): r for r in totals}
    for mode in MODES:
        gates = {}
        for d in (1, 2):
            rows = {
                r["site"]: r
                for r in recovered
                if r["parameter"] == EC and r["mode"] == mode and r["day"] == d
            }
            valid = [r["ratio"] for r in rows.values() if r["ratio"] is not None]
            gates[f"median_day{d}"] = bool(valid and median(valid) < 1)
            for site in FOCUS:
                row = rows[site]
                gates[f"{site}_day{d}"] = (
                    row["starts"] >= 20
                    and row["ratio"] is not None
                    and row["ratio"] < 1
                )
        skill = {}
        for period in WINDOWS:
            for site in FOCUS:
                r = grid[site, period, mode]
                skill[site + "_" + period + "_issued"] = (
                    r["total"] < grid[site, period, "issued"]["total"]
                )
                skill[site + "_" + period + "_DSM2"] = r["total"] < r["DSM2"]
                if period == "late":
                    skill[site + "_omit"] = (
                        r["min_gain_omit_date"] is not None
                        and r["min_gain_omit_date"] > 0
                    )
            skill[period + "_network"] = (
                region[EC, period, mode]["mean"] < region[EC, period, "issued"]["mean"]
            )
            skill[period + "_safety"] = all(
                region[p, period, mode]["worse_5pct"] == 0 for p in PARAMETERS
            )
        yield {
            "mode": mode,
            **{k: int(v) for k, v in (gates | skill).items()},
            "recoverable": int(all(gates.values())),
            "accuracy": int(all(skill.values())),
            "passed": int(all(gates.values()) and all(skill.values())),
        }


def diagnosed(records, fits, output):
    """Isolate publications identified as newly eligible in the supplement."""
    short = {key: f for key, f in fits.items() if len(f.changes) == 52}
    new = {}
    for (param, site), samples in records.items():
        same = [s for s in samples if (param, site, s.pub) in short]
        if same:
            new[param, site] = same
    if not new:
        raise ValueError("no added clocks")
    write(output / "added_stations.csv", scores(new))
    write(output / "added_recovery.csv", recovery(short))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("store", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument(
        "--partial",
        action="store_true",
        help="run supplemental thirteen-day sensitivity",
    )
    args = p.parse_args()
    records, fits = evaluate(args.store, partial=args.partial)
    recovered = list(recovery(fits))
    table = list(scores(records))
    totals = list(rollup(table))
    checks = list(screen(table, totals, recovered))
    assert (
        sum(
            r["pairs"]
            for r in totals
            if r["period"] == "all14" and r["mode"] == "issued"
        )
        == 56418
    )
    args.output.mkdir()
    if args.partial:
        diagnosed(records, fits, args.output)
    for name, rows in [
        ("clock", clocks(fits)),
        ("recovery", recovered),
        ("stations", table),
        ("totals", totals),
        ("screen", checks),
    ]:
        write(args.output / (name + ".csv"), rows)


if __name__ == "__main__":
    main()
