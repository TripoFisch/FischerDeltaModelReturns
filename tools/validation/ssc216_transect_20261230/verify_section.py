"""Check real-section integrations and contrasts to the previous comparison."""

import json
import sys
from pathlib import Path

import anchor
import grade
import numpy as np
import replay
from section_load import MODES

CASES = ("both", "wake", "toponly", "linear", *MODES)


def evidence(folder, archive):
    data = grade.score(folder, archive, CASES)
    basis = json.loads((folder / "basis.json").read_bytes())
    data["geometry"] = basis["geometries"]
    data["projection"] = {}
    for d in replay.DATES:
        loads = json.loads((folder / f"{d}-depth.json").read_bytes())
        bounds = json.loads((folder / f"{d}-bounds.json").read_bytes())
        checks = data["projection"][d] = {"loads_kg": loads, "checks": bounds}
        record = data["periods"][d]["ledger"]
        # Net incoming mass in concentration-volume units divided by 1000 is kg.
        checks["differences_kg"] = {}
        for k in MODES:
            change = record[k]["closure"]["in"] - record["both"]["closure"]["in"]
            residual = change / 1000 - (loads[k] - loads["both"])
            if abs(residual) > 1e-7 * max(loads[k], 1.0):
                raise ValueError("Integrated load did not reach transport")
            checks["differences_kg"][k] = residual
    data["shape"] = {}
    for k in MODES:
        p = np.array(basis["64"][k])
        f = np.linspace(0.0, 1.0, len(p))
        data["shape"][k] = {
            "mean_depth_fraction": float(p @ f),
            "below": p[-1],
            "above": p[0],
        }
    calibration = {}
    for d, site, sample, obs, *_ in anchor.evidence(folder, archive):
        if site != "MAL":
            continue
        forecasts = {}
        for mode in CASES:
            with np.load(folder / f"{d}-{mode}.npz") as state:
                j = state["sites"].tolist().index(site)
                forecasts[mode] = state["ssc"][:, j].astype(float)
        forecasts["hold"] = np.full(
            len(obs) - 100, obs[:100][np.isfinite(obs[:100])][-1]
        )
        for label, ratio in {"nominal": 1.0, **sample["ratios"]}.items():
            estimates = {
                k: anchor.mud.errors(v * ratio if k == "hold" else v, obs[100:] * ratio)
                for k, v in forecasts.items()
            }
            calibration.setdefault(label, {})[d] = estimates
    summary = {
        label: {
            k: {
                metric: np.mean([r[k][metric] for r in periods.values()])
                for metric in anchor.K
            }
            for k in (*CASES, "hold")
        }
        for label, periods in calibration.items()
    }
    data["mallard"] = {"by_start": calibration, "balanced": summary}
    for key in MODES:
        r = data["summary"][key]
        if r["quarter_hours"] != 17745 or r["matched"]["periods"] != 13:
            raise ValueError("Observation support changed")
        r["guards"]["station_periods"] = not r["regressions"]
        r["guards"]["mallard_calibration"] = all(
            row[key][k] < row["both"][k] for row in summary.values() for k in anchor.K
        )
        r["passes"] = all(r["guards"].values())
    return data


if __name__ == "__main__":
    output = evidence(*map(Path, sys.argv[1:3]))
    Path(sys.argv[3]).write_text(json.dumps(output, indent=2, allow_nan=False) + "\n")
    for k in CASES:
        row = output["summary"][k]
        balanced = row["grouped"]["all"]
        print(
            k,
            *[
                round(v[z], 4)
                for v in (balanced, balanced["by_site"]["MAL"], row["matched"])
                for z in anchor.K
            ],
            row["regressions"],
            row["passes"],
        )

    for d, r in output["projection"].items():
        print(
            d,
            [round(v / 1e6, 3) for v in r["loads_kg"].values()],
            r["checks"]["tr_wall"],
        )
