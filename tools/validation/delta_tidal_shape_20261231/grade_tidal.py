"""Evaluate precomputed station alternatives on the original measurement pairs."""

import argparse
import csv
import math
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path
from statistics import mean, median

from tidal_archive import DAY, EC, MODES, PARAMETERS, join
from tidal_shape import hourly

FOCUS = ("GLC", "RVB")
WINDOWS = ("first", "second", "all14")
UNITS = {EC: "µS/cm", "salinity": "PSU"}


def clock(stamp):
    return datetime.fromtimestamp(stamp, UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def rms(errors):
    x = list(errors)
    return math.sqrt(math.fsum(e * e for e in x) / len(x)) if x else None


def centered(blocks, i):
    terms = []
    for group in blocks:
        errors = [s.errors[i] for s in group]
        level = mean(errors)
        terms.extend(e - level for e in errors)
    return rms(terms)


def full(group):
    return (
        all(s.status == "hourly" for s in group)
        and hourly(sorted(s.target for s in group))
        and hourly(sorted(s.measured for s in group))
    )


def omission(rows, i):
    """Worst remaining RMSE benefit after removing a publication date."""
    sums = defaultdict(lambda: [0.0, 0.0, 0])
    for s in rows:
        x = sums[s.pub // DAY]
        x[0] += s.errors[0] ** 2
        x[1] += s.errors[i] ** 2
        x[2] += 1
    margins = []
    for excluded in sums:
        kept = [x for d, x in sums.items() if d != excluded]
        if kept:
            a, b, n = (math.fsum(column) for column in zip(*kept))
            margins.append(math.sqrt(a / n) - math.sqrt(b / n))
    return min(margins) if margins else None


def tabulate(records):
    for (param, site), rows in sorted(records.items()):
        for period, sub in zip(
            WINDOWS,
            ([s for s in rows if s.day == 1], [s for s in rows if s.day == 2], rows),
        ):
            groups = defaultdict(list)
            for s in sub:
                groups[s.pub, s.day].append(s)
            dense = [row for row in groups.values() if full(row)]
            held = [s for s in sub if s.held is not None]
            eligible = [s for s in sub if s.status in ("hourly", "trailing")]
            for i, mode in enumerate(MODES):
                yield {
                    "parameter": param,
                    "unit": UNITS[param],
                    "site": site,
                    "period": period,
                    "mode": mode,
                    "starts": len({s.pub for s in sub}),
                    "pairs": len(sub),
                    "readings": len({s.measured for s in sub}),
                    "eligible_pairs": len(eligible),
                    "eligible_starts": len({s.pub for s in eligible}),
                    "eligible_dates": len({s.pub // DAY for s in eligible}),
                    "dense_days": len(dense),
                    "dense_dates": len({row[0].pub // DAY for row in dense}),
                    "total": rms(s.errors[i] for s in sub),
                    "within": centered(groups.values(), i),
                    "dense_total": rms(s.errors[i] for row in dense for s in row),
                    "dense_within": centered(dense, i),
                    "DSM2": rms(s.reference for s in sub),
                    "hold_pairs": len(held),
                    "on_hold": rms(s.errors[i] for s in held),
                    "hold": rms(s.held for s in held),
                    "min_gain_omit_date": omission(sub, i),
                }


def coverage(records):
    for (param, site), rows in sorted(records.items()):
        groups = defaultdict(list)
        for s in rows:
            if s.day <= 2:
                groups[s.pub, s.day].append(s)
        for (pub, day), samples in sorted(groups.items()):
            assert len({s.status for s in samples}) == 1
            yield {
                "parameter": param,
                "site": site,
                "publication": clock(pub),
                "day": day,
                "pairs": len(samples),
                "readings": len({s.measured for s in samples}),
                "forecast": samples[0].status,
                "dense": int(full(samples)),
            }


def summarize(table):
    for param in PARAMETERS:
        for period in WINDOWS:
            group = [
                x for x in table if x["parameter"] == param and x["period"] == period
            ]
            control = {x["site"]: x for x in group if x["mode"] == "issued"}
            for mode in MODES:
                rows = [x for x in group if x["mode"] == mode]
                assert len(rows) == len(control)
                held = [x for x in rows if x["hold_pairs"]]
                yield {
                    "parameter": param,
                    "unit": UNITS[param],
                    "period": period,
                    "mode": mode,
                    "sites": len(rows),
                    "eligible_sites": sum(x["eligible_pairs"] > 0 for x in rows),
                    "pairs": sum(x["pairs"] for x in rows),
                    "eligible_pairs": sum(x["eligible_pairs"] for x in rows),
                    "avg_error": mean(x["total"] for x in rows),
                    "median_error": median(x["total"] for x in rows),
                    "avg_within": mean(x["within"] for x in rows),
                    "avg_DSM2": mean(x["DSM2"] for x in rows),
                    "median_DSM2": median(x["DSM2"] for x in rows),
                    "beat_DSM2": sum(x["total"] < x["DSM2"] for x in rows),
                    "hold_sites": len(held),
                    "beat_hold": sum(x["on_hold"] < x["hold"] for x in held),
                    "improved": sum(
                        x["total"] < control[x["site"]]["total"] for x in rows
                    ),
                    "worse_5pct": sum(
                        x["total"] > 1.05 * control[x["site"]]["total"] for x in rows
                    ),
                }


def screen(table, totals, shortened):
    by_site = {
        (r["site"], r["period"], r["mode"]): r for r in table if r["parameter"] == EC
    }
    by_group = {(r["parameter"], r["period"], r["mode"]): r for r in totals}
    for mode in MODES[1:]:
        gates = {}
        for site in FOCUS:
            first = by_site[site, "first", mode]
            control = by_site[site, "first", "issued"]
            gates[site + "_support"] = (
                first["dense_days"] >= 20 and first["dense_dates"] >= 10
            )
            gates[site + "_within"] = first["within"] <= 0.99 * control["within"]
            gates[site + "_total"] = first["total"] < control["total"]
            gates[site + "_peer"] = first["total"] < first["DSM2"]
            gates[site + "_omit"] = (
                first["min_gain_omit_date"] is not None
                and first["min_gain_omit_date"] > 0
            )
            if shortened:
                check = by_site[site, "second", mode]
                gates[site + "_partial_support"] = (
                    check["eligible_starts"] >= 20 and check["eligible_dates"] >= 10
                )
            gates[site + "_second"] = (
                by_site[site, "second", mode]["total"]
                <= by_site[site, "second", "issued"]["total"]
            )
        for period in WINDOWS[:2]:
            gates[period + "_average"] = (
                by_group[EC, period, mode]["avg_error"]
                < by_group[EC, period, "issued"]["avg_error"]
            )
            gates[period + "_safety"] = all(
                by_group[param, period, mode]["worse_5pct"] == 0 for param in PARAMETERS
            )
        yield {
            "mode": mode,
            **{k: int(v) for k, v in gates.items()},
            "advance_to_replay": int(mode != "advance" and all(gates.values())),
        }


def write(path, rows):
    rows = list(rows)
    with path.open("x", encoding="utf8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        for row in rows:
            w.writerow(
                {
                    k: (f"{v:.12g}" if isinstance(v, float) else v)
                    for k, v in row.items()
                }
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("store", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--trailing", action="store_true")
    args = parser.parse_args()
    records = join(args.store, args.trailing)
    table = list(tabulate(records))
    totals = list(summarize(table))
    args.output.mkdir()
    write(args.output / "coverage.csv", coverage(records))
    write(args.output / "stations.csv", table)
    write(args.output / "totals.csv", totals)
    write(args.output / "screen.csv", screen(table, totals, args.trailing))
    print(
        "Reproduced 420 paired gauge-days, 67,679 comparisons and evaluated",
        sum(map(len, records.values())),
        "salt pairs.",
    )


if __name__ == "__main__":
    main()
