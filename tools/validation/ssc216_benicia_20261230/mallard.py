"""Estimate the downstream effects of giving slower, deep water less weight."""

import json
import sys
from pathlib import Path

import anchor
import grade
import numpy as np
from weighted import LOWER_SHARE


def compare(folder, archive):
    modes = ("both", "wake", *LOWER_SHARE)
    data = grade.score(folder, archive, modes)
    summary = data["summary"]
    base = summary["both"]["grouped"]["all"]["by_site"]
    near = {}
    for d, site, lab, z, _, control in anchor.evidence(folder, archive):
        if site != "MAL":
            continue
        model = {"both": control}
        for mode in modes[1:]:
            with np.load(folder / f"{d}-{mode}.npz") as x:
                j = x["sites"].tolist().index(site)
                model[mode] = x["ssc"][:, j].astype(float)
        applied = {}
        for key, factor in {"nominal": 1.0, **lab["ratios"]}.items():
            x = z * factor
            last = x[:100][np.isfinite(x[:100])][-1]
            estimates = model | {"hold": np.full_like(control, last)}
            applied[key] = {
                mode: anchor.mud.errors(a, x[100:]) for mode, a in estimates.items()
            }
        near[d] = {
            "incoming_kg": json.loads((folder / f"{d}-depth.json").read_bytes()),
            "calibration": lab,
            "optical": applied,
        }
    aggregate = {}
    for q in near["11-19"]["optical"]:
        aggregate[q] = {
            mode: {
                metric: np.mean(
                    [row["optical"][q][mode][metric] for row in near.values()]
                )
                for metric in anchor.K
            }
            for mode in (*modes, "hold")
        }
    for mode in modes[1:]:
        row = summary[mode]
        row["guards"]["station_both_errors"] = all(
            v[k] <= 1.01 * base[s][k]
            for s, v in row["grouped"]["all"]["by_site"].items()
            for k in anchor.K
        )
        row["guards"]["calibrations"] = all(
            results[mode][k] < results["both"][k]
            for results in aggregate.values()
            for k in anchor.K
        )
        row["passes"] = all(row["guards"].values())
        assert row["quarter_hours"] == 17745
    data.update(near=near, near_summary=aggregate, lower_fraction=LOWER_SHARE)
    return data


if __name__ == "__main__":
    data = compare(*map(Path, sys.argv[1:3]))
    Path(sys.argv[3]).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    for q, v in data["near_summary"].items():
        print(q, {m: [round(float(r[k]), 3) for k in anchor.K] for m, r in v.items()})
    for m in LOWER_SHARE:
        row = data["summary"][m]
        print(m, row["matched"], row["guards"])
