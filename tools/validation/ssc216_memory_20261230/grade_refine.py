"""Check that increasing numerical accuracy changes the verdict or leaves it intact."""

import json
import sys
from pathlib import Path

import grade
import numpy as np
import replay
from refine import REFINE, slack


def compare(folder, archive):
    modes = ("both", "cascade", *REFINE)
    data = grade.score(folder, archive, modes)
    peaks = {}
    for day in replay.DATES:
        peaks[day] = {}
        values = {}
        for mode in modes:
            with np.load(folder / f"{day}-{mode}.npz") as state:
                values[mode] = state["ssc"].astype(float)
                peaks[day][mode] = dict(
                    zip(
                        state["sites"].tolist(),
                        values[mode].max(axis=0).tolist(),
                        strict=True,
                    )
                )
        peaks[day]["largest_absolute_change_mid4_to_mid8"] = float(
            np.max(abs(values["mid4"] - values["mid8"]))
        )
    errors = slack()
    a, b = [data["summary"][k]["grouped"] for k in ("mid4", "mid8")]
    relative = {}
    for period in a:
        v, w = a[period], b[period]
        relative[period] = {
            s: max(abs(x[k] / y[k] - 1) for k in ("mae", "rmse"))
            for s, x, y in [
                ("balanced", v, w),
                *[(site, r, w["by_site"][site]) for site, r in v["by_site"].items()],
            ]
        }
    converged = max(abs(errors[k]) for k in ("mid4", "mid8")) < 0.001 and all(
        max(row.values()) <= 0.001 for row in relative.values()
    )
    data.update(
        slack_relative_error=errors,
        peaks_mg_l=peaks,
        relative_error_change=relative,
        numerically_stable=converged,
    )
    return data


if __name__ == "__main__":
    out = compare(*map(Path, sys.argv[1:3]))
    Path(sys.argv[3]).write_text(json.dumps(out, indent=2, allow_nan=False) + "\n")
    for k, v in out["summary"].items():
        print(k, v["matched"], v.get("grouped", {}).get("all", {}).get("rmse"))
    print(
        "Maximum change",
        max(max(x.values()) for x in out["relative_error_change"].values()),
    )
    print(
        "Maximum peak gap",
        max(
            x["largest_absolute_change_mid4_to_mid8"]
            for x in out["peaks_mg_l"].values()
        ),
    )
