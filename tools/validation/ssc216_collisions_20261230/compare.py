"""Compare the three encounter laws with each constant-speed control."""

import json
import sys
from pathlib import Path

import grade
import replay
from collide import MODES


def run(folder, archive):
    out = grade.score(folder, archive, ("both", *MODES))
    speed = {}
    for day in replay.DATES:
        speed[day] = {
            mode: json.loads((folder / f"{day}-{mode}-speed.json").read_bytes())
            for mode in MODES
        }
    out["speeds"] = speed
    summary = out["summary"]
    for mode in MODES[2:]:
        row = summary[mode]
        row["guards"]["constant_bounds"] = all(
            row["grouped"]["all"][k] < summary[p]["grouped"]["all"][k]
            for p in ("lower", "upper")
            for k in ("mae", "rmse")
        )
        row["passes"] = all(row["guards"].values())
    return out


if __name__ == "__main__":
    data = run(*map(Path, sys.argv[1:3]))
    Path(sys.argv[3]).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    for key in ("both", *MODES):
        v = data["summary"][key]
        print(
            key,
            *[round(float(v["grouped"]["all"][k]), 4) for k in ("mae", "rmse")],
            *[
                round(float(r["rmse"]), 4)
                for r in v["grouped"]["all"]["by_site"].values()
            ],
            v["matched"],
            v["guards"],
        )
