"""Score mobile fines, retaining the independent stationary control."""

import json
import sys
from pathlib import Path

import numpy as np
import replay
import score_wake as tag
from movable import MODES


def run(web, folder):
    cases, budgets = tag.compare(web, folder, MODES)
    results = tag.summarize(cases, MODES)
    results["replays"] = budgets
    old = json.loads(
        (
            Path(__file__).resolve().parents[1]
            / "ssc216_wake_bed_20261230/results.json"
        ).read_bytes()
    )
    refinement = {"cross": {}, "pulse": {}}
    check = {}
    for d in replay.DATES:
        reference = old["replays"][d]["isotropic"]
        current = budgets[d]["rest"]
        check[d] = {
            "stationary_hash": current["channel_hash"] == reference["channel_hash"],
            "initial": current["issue"] == reference["issue"],
        }
        for mode, table in refinement.items():
            with (
                np.load(folder / f"{d}-{mode}.npz") as coarse,
                np.load(folder / f"{d}-{mode}2.npz") as fine,
            ):
                np.testing.assert_array_equal(coarse["times"], fine["times"])
                difference = abs(coarse["ssc"].astype(float) - fine["ssc"])
                table[d] = {
                    s: v
                    for s, v in zip(
                        coarse["sites"].tolist(), difference.max(axis=0), strict=True
                    )
                }
    for mode, rows in refinement.items():
        r = results["all"]["all"]
        change = {
            k: abs(r[mode][k] - r[mode + "2"][k]) / r[mode + "2"][k]
            for k in ("mae", "rmse")
        }
        worst = max(max(sites.values()) for sites in rows.values())
        rows["summary"] = {
            "relative_error_shift": change,
            "peak_mg_L": worst,
            "passes": bool(worst <= 0.05 and max(change.values()) <= 0.001),
        }
    controls = all(all(row.values()) for row in check.values())
    for mode, meta in results["guards"].items():
        row = results["all"]["all"]
        better = all(row[mode][k] < row["rest"][k] for k in ("mae", "rmse"))
        base = mode.rstrip("2")
        meta.update(
            better_than_stationary=better,
            advances=bool(
                meta["passes"]
                and controls
                and better
                and base in refinement
                and refinement[base]["summary"]["passes"]
            ),
        )
    results.update(stationary_check=check, refinement=refinement)
    return results


if __name__ == "__main__":
    r = run(*map(Path, sys.argv[1:3]))
    Path(sys.argv[3]).write_text(json.dumps(r, allow_nan=False, indent=2) + "\n")
    tag.display(r)
    print(r["stationary_check"])
    for k, z in r["refinement"].items():
        print(k, z["summary"])
