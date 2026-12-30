"""Evaluate the paired case against both single components on matched support."""

import json
import shutil
import sys
from pathlib import Path
from unittest.mock import patch

import compare216
from combine268 import CASE
from jointwater import DATES


def paired(work, obs, out):
    folder = work / "together"
    control = folder / "control"
    control.mkdir(exist_ok=True)
    base = json.loads((out / "results.json").read_bytes())
    full = {}
    for day in DATES:
        for suffix in ("-7.json", "-7.npz", "-node.npz"):
            shutil.copyfile(work / "control" / (day + suffix), control / (day + suffix))
        data = compare216.evaluate_date(day, folder, obs, (CASE,))
        log = data["ledger"][CASE]["route"]
        assert (
            log["pool_updates"] == log["substeps"]
            and abs(sum(log["delta_kg_by_port"])) < 1.0e-7
        )
        data["water_override"] = base[day]["ledger"]["wave100"]["route"]
        assert data["water_override"]["water_pass"]
        for n, s in data["sites"].items():
            old = base[day]["sites"][n]
            assert old["observations"] == s["observations"]
            s["scores"]["combined"] = s["scores"].pop(CASE)
            for key in (CASE, "wave100"):
                s["scores"][key] = old["scores"][key]
        for name in ("ledger", "flux"):
            data[name]["combined"] = data[name].pop(CASE)
        full[day] = data
        print(
            day,
            "paired",
            s["observations"]["measured"],
            data["sites"]["HOL"]["scores"]["combined"]["error"]["all"],
            data["ledger"]["combined"]["closure"]["relative_error"],
        )
    scores = {}
    for key in ("original", CASE, "wave100"):
        matched = {}
        for d, v in full.items():
            matched[d] = {
                "sites": {
                    n: {
                        "scores": {
                            "original": r["scores"][key],
                            "combined": r["scores"]["combined"],
                        }
                    }
                    for n, r in v["sites"].items()
                }
            }
        with patch.object(compare216, "CASES", ("combined",)):
            item = compare216.grade(matched)["combined"]
            scores[key] = item
        print(
            key,
            item["all_errors_pass"],
            item["stations_better_both"],
            item["stations_worse_both"],
            item["errors"]["all"]["mae"],
            item["errors"]["all"]["rmse"],
            item["other_four"],
            item["losses"],
        )
        print(
            "worst",
            max(
                (value, n, k)
                for n, row in item["changes_percent"].items()
                for k, value in row.items()
            ),
        )
    (out / "paired.json").write_text(
        json.dumps({"cases": full, "comparisons": scores}, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    paired(*map(Path, sys.argv[1:4]))
