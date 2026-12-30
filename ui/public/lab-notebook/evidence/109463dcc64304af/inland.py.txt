"""Quantify what the three supply alternatives changed at the inland optical sites."""

import json
import sys
from pathlib import Path

import grade
import numpy as np
import replay
from propagate import MODES


def compare(folder, archive):
    data = grade.score(folder, archive, ("both", *MODES))
    summary = data["summary"]
    baseline = summary["both"]["grouped"]["all"]["by_site"]
    stats = {}
    for day in replay.DATES:
        stats[day] = {
            "nominal_incoming_kg": json.loads(
                (folder / f"{day}-incoming.json").read_bytes()
            )
        }
        with np.load(folder / f"{day}-both.npz") as f:
            x = f["ssc"].astype(float)
            sites = f["sites"].tolist()
        delta = stats[day]["changes"] = {}
        for mode in MODES:
            with np.load(folder / f"{day}-{mode}.npz") as f:
                a = f["ssc"].astype(float) - x
            delta[mode] = {
                s: {
                    "mean": v.mean(),
                    "max_absolute": abs(v).max(),
                    "first_over_point_one": int(1 + np.flatnonzero(abs(v) > 0.1)[0])
                    if np.any(abs(v) > 0.1)
                    else None,
                }
                for s, v in zip(sites, a.T, strict=True)
            }
    for mode in MODES:
        row = summary[mode]
        row["guards"]["station_both_errors"] = all(
            v[k] <= 1.01 * baseline[s][k]
            for s, v in row["grouped"]["all"]["by_site"].items()
            for k in ("mae", "rmse")
        )
        row["passes"] = all(row["guards"].values())
        assert row["quarter_hours"] == 17745
    data["transport"] = stats
    return data


if __name__ == "__main__":
    data = compare(*map(Path, sys.argv[1:3]))
    Path(sys.argv[3]).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    for k in ("both", *MODES):
        row = data["summary"][k]
        print(k, row["grouped"]["all"], row["matched"], row["guards"])
    for d, stats in data["transport"].items():
        print(d, stats["nominal_incoming_kg"], stats["changes"]["wake"]["MAL"])
