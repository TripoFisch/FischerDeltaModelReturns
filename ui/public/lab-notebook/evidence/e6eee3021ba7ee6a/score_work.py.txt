"""Evaluate confluence trials without using station data as a driver."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import analyze
import numpy as np
import replay
import score_wake
from mixing_work import MODES


def better(row, name, against="both"):
    return all(row[name][metric] < row[against][metric] for metric in ("mae", "rmse"))


def evaluate(obs, folder, modes):
    # Restrict file access in this trial to the three predeclared water windows.
    with patch.object(analyze, "DATES", replay.DATES):
        rows, sims = score_wake.compare(obs, folder, modes)
    scores = score_wake.summarize(rows, modes)
    scores["replays"] = sims
    scores["work"] = {}
    for d in replay.DATES:
        dmeta = json.loads((folder / f"{d}-power.json").read_bytes())
        if (
            dmeta["geometry"]
            != json.loads((Path(__file__).with_name("power.json")).read_bytes())[
                "geometry"
            ]
        ):
            raise ValueError("Map not reproduced")
        scores["work"][d] = dmeta["cases"]
    # The previous protocol's Old River gate is diagnostic here.
    for name, g in scores["guards"].items():
        old = g["checks"].pop("old")
        g["old_river_secondary"] = old
        for site in ("MAL", "RVB"):
            means = {
                key: {
                    metric: np.mean(
                        [
                            r["scores"]["all"][key][metric]
                            for (d, s), r in rows.items()
                            if s == site and r["n"]
                        ]
                    )
                    for metric in ("mae", "rmse")
                }
                for key in (name, "both")
            }
            g["checks"][site] = better(means, name)
        g["passes"] = all(g["checks"].values())
    return scores


def main(obs, folder):
    scores = evaluate(obs, folder, MODES)
    r = scores["all"]["all"]
    main = scores["guards"]["directed"]
    checks = {
        "main": main["passes"],
        "beats_aligned": better(r, "directed", "aligned"),
        "angles": all(better(r, k) for k in ("short", "long")),
        "footprint": better(r, "spread"),
        "less_power": better(r, "partial"),
    }
    summary = {}
    earlier = json.loads(Path(__file__).with_name("power.json").read_bytes())
    for d in replay.DATES:
        primary = scores["work"][d]["directed"]["network"]["supply_GJ"]
        original = earlier[d]["exposures"]["heading250_ends250"]["network_GJ"][1]
        summary[d] = {
            "realized_GJ": primary,
            "archived_GJ": original,
            "relative_difference": abs(primary / original - 1),
        }
    scores["power_comparison"] = summary
    scores["decision"] = {"tests": checks, "advance": all(checks.values())}
    return scores


def emit(scores, target):
    payload = (
        json.dumps(scores, allow_nan=False, indent=2, default=lambda x: x.item()) + "\n"
    )
    with target.open("x") as f:
        f.write(payload)
    report = scores["all"]["all"]
    for name, value in report.items():
        print(
            name,
            round(value["mae"], 5),
            round(value["rmse"], 5),
            [
                round(
                    np.mean(
                        [
                            z["scores"]["all"][name]["rmse"]
                            for k, z in scores["stations"].items()
                            if k.endswith(site) and z["n"]
                        ]
                    ),
                    5,
                )
                for site in ("MAL", "RVB")
            ],
            scores["guards"].get(name, {}).get("losses", []),
        )
    print(scores["decision"])


if __name__ == "__main__":
    result = main(Path(sys.argv[1]), Path(sys.argv[2]))
    emit(result, Path(sys.argv[3]))
    print(result["power_comparison"])
