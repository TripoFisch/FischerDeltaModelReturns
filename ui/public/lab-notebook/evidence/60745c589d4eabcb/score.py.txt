"""Score the frozen prior-guidance corrections on all specified common supports."""
import argparse
from collections import defaultdict
from contextlib import closing
import csv
import json
from pathlib import Path

import numpy as np
from fdmr_runner import contest, ledger
from pairs import digest
from predict import START, END, DAY
from river_guidance_20261231.verify import station_table, summarize, save


def verify(rows, raw):
    db = contest._Observations(raw)
    observations = {}
    groups = defaultdict(list)
    for line in rows.read_text().splitlines():
        r = json.loads(line)
        pub, issue = r["pub"], r["issue"]
        loc = r["source"], r["site"], "discharge"
        if loc not in observations:
            assert db.unit(*loc) == "m3/s"
            _, t, y = ledger._readings(db, *loc, None, START, END)
            observations[loc] = {int(k): float(v) for k, v in zip(t, y) if np.isfinite(v) and k <= END}
        measured = observations[loc]
        start = 1 + (issue - START) // DAY
        valid = [(t, values) for t, values in r["values"] if t in measured and t > pub]
        shared = [t for t, values in r["values"] if "cnrfc" in values]
        support = [t for t, values in valid if t <= r["last"]]
        days = {(t - pub - 1) // DAY for t in support}
        covered = (shared[-1] <= END and len(support) >= .75 * len(shared)
                   and all(i in days for i in range((shared[-1] - pub) // DAY)))
        long = pub + 14 * DAY <= END and len({(t - pub - 1) // DAY for t, _ in valid}) == 14
        low, high = r["limits"]
        for t, values in valid:
            reading = measured[t]
            lead = 1 + (t - pub - 1) // DAY
            errors = {name: v - reading for name, v in values.items()}
            blocks = []
            if "cnrfc" in errors:
                blocks.append("day1" if lead == 1 else "after_day1")
                if covered:
                    blocks.append("shared")
                if 4 <= start <= 10 and lead <= 3:
                    blocks.append("early")
                if 17 <= start <= 27 and lead <= 3:
                    blocks.append("later")
                    if reading <= low:
                        blocks.append("laterLow")
                    if reading >= high:
                        blocks.append("laterHigh")
                if r["check"] == "bothAnchors":
                    blocks.append("anchors")
            if long:
                blocks.append("full14")
                if t > r["last"]:
                    blocks.append("beyond_provider")
            for block in blocks:
                data = errors if block != "full14" else {k: v for k, v in errors.items() if k != "cnrfc"}
                groups["exact", block, r["site"], r["point"]].append((t, issue, (t-pub)/3600, data))
    return groups


def decide(rows):
    index = {(r["block"], r["model"]): r for r in rows}
    checks = defaultdict(list)
    for name in ("history", "change", "reliability"):
        for ref in ("sturgeon", "join"):
            for block in ("shared", "early", "later", "laterLow", "laterHigh", "anchors", "full14", "beyond_provider"):
                cand, base = index[block, name], index[block, ref]
                if block in ("shared", "early", "later"):
                    if cand["rmse"] >= base["rmse"] or cand["mae"] >= base["mae"]:
                        checks[name].append([block, ref, "median error or absolute error"])
                elif cand["rmse"] > base["rmse"] * 1.05:
                    checks[name].append([block, ref, "protection"])
                if block == "shared" and cand["wins_cnrfc_rmse"] < base["wins_cnrfc_rmse"]:
                    checks[name].append([block, ref, "fewer agency wins"])
    return {name: checks[name] for name in ("history", "change", "reliability")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("folder", "observations", "controls"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    path = args.folder / "offset.jsonl"
    assert digest(path) == json.loads((args.folder / "receipt.json").read_text())["output"]
    with closing(contest._read_only(args.observations.resolve())) as db:
        scores = list(station_table(verify(path, db)))
    report = list(summarize(scores))
    with args.controls.open() as f:
        old = {(r["site"], r["block"], r["model"]): r for r in csv.DictReader(f)
               if r["mode"] in ("exact", "long")}
    compared = 0
    for r in scores:
        if r["block"] in ("shared", "anchors", "day1", "full14", "beyond_provider") and r["model"] in ("sturgeon", "cnrfc", "hold"):
            control = old[r["site"], r["block"], r["model"]]
            assert int(control["pairs"]) == r["pairs"] and abs(float(control["rmse"]) - r["rmse"]) < 1.e-8
            compared += 1
    decision = decide(report)
    print("reproduced", compared, "station-control scores")
    print(decision)
    save(args.folder / "stations.csv", scores)
    save(args.folder / "summary.csv", report)
    (args.folder / "failed-checks.json").write_text(json.dumps(decision, indent=2) + "\n")


if __name__ == "__main__":
    main()
