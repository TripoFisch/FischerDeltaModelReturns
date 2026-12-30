"""Match every gauge and require gains across the four independently of Holland."""

import json
import sys
from pathlib import Path

import numpy as np
from current import CASES
from forms import LEGACY
from grade import evaluate_date, summary
from replay import DATES


def others(row):
    other = [r for n, r in row["errors"]["all"]["by_site"].items() if n != "HOL"]
    if len(other) != 4:
        raise ValueError("The comparison lacks a station")
    return {k: float(np.mean([v[k] for v in other])) for k in ("mae", "rmse")}


def grade(data):
    metrics = summary(data, CASES)
    baseline = others(metrics["original"])
    metrics["original"]["other_four"] = baseline
    for mode in CASES:
        change = {}
        for d, r in data.items():
            for site, record in r["sites"].items():
                a = record["scores"]["original"]["error"]["all"]
                b = record["scores"][mode]["error"]["all"]
                if a["n"] != b["n"]:
                    raise ValueError("Unpaired comparison")
                if a["n"]:
                    change[d + " " + site] = {
                        k: float(100.0 * (b[k] / a[k] - 1.0)) for k in ("mae", "rmse")
                    }
        row = metrics[mode]
        row["changes_percent"] = change
        row["stations_better_both"] = sum(
            max(r.values()) < 0.0 for r in change.values()
        )
        row["stations_worse_both"] = sum(min(r.values()) > 0.0 for r in change.values())
        row["other_four"] = others(row)
        row["all_errors_pass"] = row["passes_errors"] and all(
            row["other_four"][k] < v for k, v in baseline.items()
        )
    return metrics


def compare_all(runs, observations, out):
    previous = json.loads(LEGACY.read_bytes())
    data = {d: evaluate_date(d, runs, observations, CASES) for d in DATES}
    for day in data:
        ctrl = json.loads((runs / "control" / (day + "-7.json")).read_bytes())
        assert ctrl == previous[day]["runs"]["7"]
    metrics = grade(data)
    for mode, row in metrics.items():
        h = [
            r["sites"]["HOL"]["scores"][mode]["error"]["all"]["rmse"]
            for r in data.values()
        ]
        short = [
            r["sites"]["HOL"]["scores"][mode]["blocks"]["all"]["fast_rmse"]
            for r in data.values()
        ]
        print(
            mode,
            "HOL",
            np.round(h, 5),
            "fast",
            np.round(short, 5),
            "five",
            row["errors"]["all"]["mae"],
            row["errors"]["all"]["rmse"],
            "other",
            row["other_four"],
            row.get("stations_better_both"),
            row.get("stations_worse_both"),
            row.get("passes_errors"),
            row.get("all_errors_pass"),
        )
        if mode != "original":
            print(
                "max loss",
                max(
                    (q, k, m)
                    for k, r in row["changes_percent"].items()
                    for m, q in r.items()
                ),
            )
    (out / "summary.json").write_text(
        json.dumps(metrics, indent=2, allow_nan=False) + "\n"
    )
    (out / "results.json").write_text(
        json.dumps(data, separators=(",", ":"), allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    compare_all(*map(Path, sys.argv[1:4]))
