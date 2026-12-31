"""Recheck all earlier river controls and score the locked departures once."""
from collections import defaultdict
from contextlib import closing
import csv
import json
from pathlib import Path
import sys

from fdmr_runner import contest
from pairs import digest
from river_guidance_20261231.verify import station_table, summarize, save
from river_offset_20261231.score import verify
from waves import NAMES


def evaluation(folder, db, previous, names=NAMES):
    rows = folder / "predictions.jsonl"
    assert digest(rows) == json.loads((folder / "receipt.json").read_text())["output"]
    with closing(contest._read_only(db.resolve())) as raw:
        groups = verify(rows, raw)
    for (_, block, site, point), records in list(groups.items()):
        latest = {}
        for t, issue, lead, errors in records:
            if t not in latest or issue > latest[t][1]:
                latest[t] = (t, issue, lead, errors)
        groups["latest", block, site, point] = list(latest.values())
    scores = list(station_table(groups))
    report = list(summarize(scores))
    prior = {}
    with previous.open() as f:
        for s in csv.DictReader(f):
            prior[s["mode"], s["block"], s["site"], s["model"]] = s
    for s in scores:
        if s["mode"] == "exact" and s["model"] not in names:
            old = prior.pop((s["mode"], s["block"], s["site"], s["model"]))
            assert int(old["pairs"]) == s["pairs"]
            assert all(abs(float(old[k])-s[k]) < 1.e-9 for k in ("rmse", "mae", "bias"))
    assert not prior
    lookup = {(r["mode"], r["block"], r["model"]): r for r in report}
    index = {(r["mode"], r["block"], r["model"], r["site"]): r for r in scores}
    reject, warnings = defaultdict(list), defaultdict(list)
    for name in names:
        for ref in ("change", "sturgeon"):
            for block in ("shared", "early", "later", "laterLow", "laterHigh", "day1", "full14", "beyond_provider"):
                test, base = (lookup["exact", block, key] for key in (name, ref))
                if block in ("shared", "early", "later"):
                    for k in ("rmse", "mae"):
                        if test[k] >= base[k]:
                            reject[name].append([ref, block, k])
                elif test["rmse"] > 1.05 * base["rmse"]:
                    reject[name].append([ref, block, "protection"])
                if block == "shared" and test["wins_cnrfc_rmse"] < base["wins_cnrfc_rmse"]:
                    reject[name].append([ref, block, "agency wins"])
        for (mode, block, key, site), test in index.items():
            if key == name and mode == "exact":
                base = index[mode, block, "change", site]
                if test["rmse"] > 1.1 * base["rmse"]:
                    warnings[name].append([block, site, base["rmse"], test["rmse"]])
    save(folder / "stations.csv", scores)
    save(folder / "summary.csv", report)
    record = dict(reject={k: reject[k] for k in names}, warnings=warnings)
    (folder / "checks.json").write_text(json.dumps(record, indent=2) + "\n")
    for block in ("shared", "early", "later", "full14"):
        for name in ("sturgeon", "change", *names):
            r = lookup["exact", block, name]
            print(block, name, round(r["rmse"], 4), round(r["mae"], 4), r["wins_cnrfc_rmse"])
    print({k: len(reject[k]) for k in names})


if __name__ == "__main__":
    evaluation(*map(Path, sys.argv[1:]))
