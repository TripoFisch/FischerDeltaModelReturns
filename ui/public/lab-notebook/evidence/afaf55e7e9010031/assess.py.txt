"""Verify the locked storm alternatives against the original measurement mask."""
from collections import defaultdict
from contextlib import closing
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

import numpy as np
from fdmr_runner import contest
from grade import measured, station_table
from pairs import digest
from river_guidance_20261231.verify import save
from shapes import BASE, CANDIDATES
from traces import compare, rollup

CONTROL = "a9373595e4f841479b580cd7279e665198a8ed07d4a35ec472050bba098f50a5"
LOCK = "7b6054528635a864b98b849e7c6c7d1f9d434f4c48265720525c9236855304ac"


def verify(output, dbfile, control):
    path = output/"proposals.jsonl"
    record = json.loads((output/"receipt.json").read_bytes())
    if not (digest(path) == record["forecasts"] == LOCK and record["previous"] == BASE
            and digest(control) == CONTROL):
        raise ValueError("unrecognized trial")
    groups = defaultdict(list)
    coverage = []
    cases = []
    with closing(contest._read_only(dbfile.resolve())) as db:
        for line in path.read_text().splitlines():
            row = json.loads(line)
            y = measured(db, row)
            use = np.isfinite(y)
            if use.reshape(14, 24).sum(axis=1).min() < 18:
                continue
            compare(row, y, groups, [])
            c, site = row["cohort"], row["site"]
            date = datetime.fromtimestamp(row["start"], timezone.utc)
            season = ("DJF", "MAM", "JJA", "SON")[(date.month % 12)//3]
            late = use & (np.arange(336) >= row["end"])
            hours, selected, members = row["support"]
            coverage.append(dict(cohort=c, site=site, date=date.date().isoformat(), paired=hours,
                                 selected=selected, members=members))
            for key, track in row["tracks"].items():
                e = track-y
                groups[c, "full14", site, key].append(e[use])
                groups[c, "beyond", site, key].append(e[late])
                groups[c, season, site, key].append(e[late])
                k = np.argmax(np.where(late, abs(e), -1))
                cases.append(dict(cohort=c, site=site, method=key, start=date.date().isoformat(),
                                  eligible=members>0, pairs=int(late.sum()),
                                  late_rmse=float(np.sqrt(np.mean(e[late]**2))),
                                  worst_hour=int(k+1), error=float(e[k])))
    stations = list(station_table(groups))
    report = list(rollup(stations))
    by_key = {(s["cohort"], s["block"], s["site"], s["model"]):s for s in stations}
    with control.open() as f:
        original = list(csv.DictReader(f))
    for s in original:
        r = by_key[s["cohort"], s["block"], s["site"], s["model"]]
        assert r["starts"]==int(s["starts"]) and r["pairs"]==int(s["pairs"])
        for key in ("rmse", "mae", "bias"):
            assert abs(r[key]-float(s[key])) < 1.e-10
    assert len(original)==sum(r["model"] not in CANDIDATES for r in stations)
    print("controls", len(original))
    return stations, report, cases, coverage


def gates(stations, report, coverage):
    results = {}
    for c in sorted({r["cohort"] for r in report}):
        summary = {(r["block"], r["model"]):r for r in report if r["cohort"] == c}
        by_site = {(r["site"], r["model"]):r["rmse"] for r in stations
                   if r["cohort"] == c and r["block"]=="full14"}
        active = sorted({r["site"] for r in coverage if r["cohort"] == c and r["members"]})
        findings = results[c] = {}
        for name in CANDIDATES:
            failed = []
            if c=="monthly":
                for block in ("full14", "beyond"):
                    for stat in ("rmse","mae"):
                        for key in ("daily", "shift_mean"):
                            if summary[block,name][stat] >= summary[block,key][stat]:
                                failed.append([block, stat, key])
                if summary["full14",name]["rmse"] >= summary["full14","hold"]["rmse"]:
                    failed.append(["full14", "rmse", "hold"])
            else:
                for stat in ("rmse","mae"):
                    if summary["full14",name][stat] > summary["full14","daily"][stat]:
                        failed.append(["full14",stat,"daily"])
            wins = [s for s in active if by_site[s,name]<by_site[s,"daily"]]
            losses = [s for s in active if by_site[s,name]>1.1*by_site[s,"daily"]]
            if len(wins)*2 <= len(active):
                failed.append(["majority"])
            if losses:
                failed.append(["protection"])
            findings[name] = dict(fail=failed, exposed=active, better=wins, worse10=losses)
    return results


if __name__ == "__main__":
    dest, db, reference = map(Path, sys.argv[1:])
    scores, totals, detail, paired = verify(dest, db, reference)
    checks = gates(scores, totals, paired)
    for filename, records in (("stations", scores), ("summary", totals), ("cases",detail),
                              ("coverage",paired)):
        save(dest/(filename+".csv"), records)
    (dest/"checks.json").write_text(json.dumps(checks, indent=2)+"\n")
    print({name:out["fail"] for name,out in checks["monthly"].items()})
