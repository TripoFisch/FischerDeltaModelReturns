"""Grade the independently registered December 19-28 width transfer."""

import argparse
import json
from pathlib import Path
from statistics import median
from unittest.mock import patch

import grade_tidal as base
from tidal_archive import EC, PARAMETERS

from width_clock import join
from width_rule import MODES

WINDOWS = ("first", "second")
CANDIDATES = ("aspect", "width", "rank")


def support(records, locations):
    """Track exactly which launches had an eligible clock and channel."""
    by_start = {
        (p, site, base.clock(pub)): info for (p, site, pub), info in locations.items()
    }
    for row in base.coverage(records):
        yield {**row, **by_start[row["parameter"], row["site"], row["publication"]]}


def evaluate(table, totals, clock):
    by_site = {
        (r["site"], r["period"], r["mode"]): r for r in table if r["parameter"] == EC
    }
    by_group = {(r["parameter"], r["period"], r["mode"]): r for r in totals}
    for mode in MODES[1:]:
        gates = {}
        for site in base.FOCUS:
            observed = {
                r["publication"]
                for r in clock
                if r["site"] == site and r["day"] == 1 and r["dense"]
            }
            second = {
                r["publication"]
                for r in clock
                if r["site"] == site
                and r["day"] == 2
                and r["forecast"] in ("hourly", "trailing")
            }
            common = observed & second
            gates[site + "_support"] = (
                len(common) >= 16 and len({v[:10] for v in common}) >= 8
            )
            cand = by_site[site, "first", mode]
            ref = by_site[site, "first", "issued"]
            gates[site + "_within"] = cand["within"] <= 0.99 * ref["within"]
            for day in WINDOWS:
                v = by_site[site, day, mode]
                k = site + "_" + day
                gates[k + "_issued"] = (
                    v["total"] < by_site[site, day, "issued"]["total"]
                )
                gates[k + "_DSM2"] = v["total"] < v["DSM2"]
                gates[k + "_omit"] = (
                    v["min_gain_omit_date"] is not None and v["min_gain_omit_date"] > 0
                )
        for day in WINDOWS:
            avg = by_group[EC, day, mode]
            gates[day + "_network"] = (
                avg["sites"] >= 20
                and avg["avg_error"] < by_group[EC, day, "issued"]["avg_error"]
            )
            gates[day + "_safety"] = all(
                by_group[p, day, mode]["worse_5pct"] == 0 for p in PARAMETERS
            )
        yield {
            "mode": mode,
            **{k: int(v) for k, v in gates.items()},
            "advance_to_replay": int(mode in CANDIDATES and all(gates.values())),
        }


def summarize(records, locations, shapes, audit):
    # Reuse the earlier arithmetic and weights with only the trial labels
    # and requested lead-day names changed for this two-day comparison.
    with patch.multiple(base, MODES=MODES, WINDOWS=WINDOWS):
        table = list(base.tabulate(records))
        totals = list(base.summarize(table))
    clocks = list(support(records, locations))
    for row in totals:
        p = row["parameter"]
        day = WINDOWS.index(row["period"]) + 1
        applied = [
            r
            for r in clocks
            if r["parameter"] == p
            and r["day"] == day
            and r["channel"] != ""
            and r["forecast"] in ("hourly", "trailing")
        ]
        row["mapped_sites"] = len({r["site"] for r in applied})
        row["mapped_pairs"] = sum(r["pairs"] for r in applied)
    audit = dict(
        audit,
        median_width_m=median(x.width for x in shapes.values()),
        median_aspect=median(x.aspect for x in shapes.values()),
        earliest=base.clock(min(s.pub for rows in records.values() for s in rows)),
        latest=base.clock(max(s.pub for rows in records.values() for s in rows)),
    )
    assert sum(r["pairs"] for r in clocks) == audit["pairs"]
    assert len(clocks) == audit["complete_halfdays"] * 2
    assert all(r["period"] in WINDOWS for r in table)
    return audit, clocks, table, totals, list(evaluate(table, totals, clocks))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("store", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    records, loc, audit, shapes = join(args.store)
    audit, clocks, table, totals, screen = summarize(records, loc, shapes, audit)
    args.output.mkdir()
    (args.output / "audit.json").write_text(
        json.dumps(audit, indent=2, sort_keys=True) + "\n"
    )
    for label, rows in [
        ("clock", clocks),
        ("stations", table),
        ("totals", totals),
        ("screen", screen),
    ]:
        base.write(args.output / (label + ".csv"), rows)
    print(audit)


if __name__ == "__main__":
    main()
