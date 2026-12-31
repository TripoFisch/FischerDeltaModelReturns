"""Calculate measurement sensitivity without changing any recorded forecasts."""

import argparse
import csv
from collections import defaultdict
from math import isclose
from pathlib import Path
from statistics import median
from unittest.mock import patch

import score_salt
from drift_margin import assess
from score_context import PIN


def summarize(source):
    paired = defaultdict(list)
    for r, day, obs, target, e in source:
        if r["param"] != "specific_conductance":
            continue
        i = r["index"][target]
        y = r["forecast"]["issued"][i] - e["issued"]
        for window in score_salt.bands(r, day, obs, target):
            if window not in {"full", "d01", "d14", "late", "latest"}:
                continue
            for control in ("issued", "DSM2", "hold"):
                if control in e:
                    paired[window, control, r["site"]].append(
                        (r["pub"], obs, y, e.get("lasting", e["issued"]), e[control])
                    )
    results = []
    by_panel = defaultdict(list)
    for (w, c, site), rows in sorted(paired.items()):
        record = dict(window=w, control=c, site=site, **assess(rows))
        results.append(record)
        by_panel[w, c].append(record)
    summary = []
    # Reconcile the new grouping against the published study's entire station table.
    reference = (
        Path(__file__).resolve().parent.parent
        / "delta_drift_context_20261231"
        / "stations.csv"
    )
    with reference.open() as f:
        earlier = {
            (r["window"], r["view"], r["site"], r["method"]): r
            for r in csv.DictReader(f)
            if r["quantity"] == "specific_conductance"
        }
    assert len(by_panel) == 15
    for (w, c), group in sorted(by_panel.items()):
        view = "eligible" if c == "hold" else "all"
        assert {v["site"] for v in group} == {
            k[2] for k in earlier if k[0] == w and k[1] == view and k[3] == "lasting"
        }
        for v in group:
            for m, field in ((c, "reference_rmse"), ("lasting", "candidate_rmse")):
                row = earlier[w, view, v["site"], m]
                assert int(row["pairs"]) == v["pairs"] and isclose(
                    float(row["rmse"]), v[field], rel_tol=1e-11
                )
        record = {
            "window": w,
            "control": c,
            "gauges": len(group),
            "pairs": sum(v["pairs"] for v in group),
            "readings": sum(v["readings"] for v in group),
            "candidate_rmse": median(v["candidate_rmse"] for v in group),
            "reference_rmse": median(v["reference_rmse"] for v in group),
            "wins": sum(v["mse_gain"] > 0 for v in group),
            "distinct": sum(v["distinct_gain"] > 0 for v in group),
            "majority": sum(
                2 * v["winning_dates"] > v["publication_dates"] for v in group
            ),
        }
        for test in ("reading", "launch", "date", "three_dates"):
            record[test] = sum(
                not v[test + "_empty"] and v[test + "_min_gain"] > 0 for v in group
            )
            record[test + "_incomplete"] = sum(v[test + "_empty"] > 0 for v in group)
        record.update(
            {
                key: sum(v[key] for v in group)
                for key in ("win_1pct", "win_2pct", "win_5pct", "stable")
            }
        )
        record["unstable_wins"] = "|".join(
            v["site"] for v in group if v["mse_gain"] > 0 and not v["stable"]
        )
        summary.append(record)
    return results, summary


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("store", "experiment", "dest"):
        p.add_argument(arg, type=Path)
    a = p.parse_args()
    with patch.object(score_salt, "PIN", PIN):
        sample = score_salt.recover(a.store, a.experiment)
        n = score_salt.reproduce(sample)
    assert n == 56418, n
    detail, summary = summarize(sample)
    a.dest.mkdir(mode=0o700)
    score_salt.save(a.dest / "influence.csv", detail)
    score_salt.save(a.dest / "summary.csv", summary)
    print("Reproduced", n, "comparisons.", len(detail), "gauge comparisons.")
    for r in summary:
        print(r["window"], r["control"], r["wins"], r["stable"], r["gauges"])


if __name__ == "__main__":
    main()
