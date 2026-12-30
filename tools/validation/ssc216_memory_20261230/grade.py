"""Recompute on the original archive. Equal-period then equal-station weights."""

import json
import sys
from pathlib import Path

import assess
import replay
from memory import MODES


def score(folder, archive, modes=MODES):
    data = {d: assess.read(folder, archive, d, modes) for d in replay.DATES}
    summary = assess.summarize(data, modes, modes[1:])
    metrics = ("mae", "rmse")
    base = summary["both"]
    for mode in modes:
        row = summary[mode]
        row.pop("passes")  # The earlier study used a Holland-specific gate.
        passed = {
            "overall": all(
                row["grouped"]["all"][k] < base["grouped"]["all"][k] for k in metrics
            ),
            "weekly": all(
                row["grouped"][w][k] <= base["grouped"][w][k]
                for w in ("early", "late")
                for k in metrics
            ),
            "station_guard": all(
                pair["rmse"] <= 1.01 * base["grouped"]["all"]["by_site"][s]["rmse"]
                for s, pair in row["grouped"]["all"]["by_site"].items()
            ),
            "paired": all(row["matched"][k] < base["matched"][k] for k in metrics),
            "beats_hold": all(
                row["matched"][k] < summary["hold"]["matched"][k] for k in metrics
            ),
        }
        row["guards"] = passed
        row["passes"] = all(passed.values())
        row["holland"] = {d: r["ledger"][mode]["local"] for d, r in data.items()}
        row["worst_imbalance"] = max(
            r["ledger"][mode]["closure"]["relative_error"] for r in data.values()
        )
        row["quarter_hours"] = sum(
            st["scores"][mode]["error"]["all"]["n"]
            for r in data.values()
            for st in r["sites"].values()
        )
    return {"summary": summary, "periods": data}


if __name__ == "__main__":
    results = score(*map(Path, sys.argv[1:3]))
    Path(sys.argv[3]).write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")
    for key, v in results["summary"].items():
        print(key, v["matched"], v.get("guards"), v.get("grouped", {}).get("all"))
