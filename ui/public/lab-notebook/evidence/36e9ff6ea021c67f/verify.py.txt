"""Inland and whole-system verification of the returned sediment load."""

import json
import sys
from pathlib import Path

import anchor
import benicia
import grade
import numpy as np
import replay
from excess import MODES

CASES = ("both", "wake", "toponly", *MODES)


def excursions(water, date, capacity):
    """Exclude incomplete end tides from the excursion diagnostic only."""
    issue, clock, flow, _ = benicia.load(water, date)
    lower = flow[clock > issue].astype(float) * 300 / 2
    turns = np.flatnonzero(np.diff(np.signbit(lower))) + 1
    complete = np.split(lower, turns)[1:-1]
    record = {}
    for key, sign in (("in", 1), ("out", -1)):
        volumes = [sign * part.sum() for part in complete if sign * part.sum() > 0]
        record[key] = {
            "complete": len(volumes),
            "median_lower_m3": np.median(volumes),
            "median_ratio": np.median(volumes) / capacity,
            "over_capacity": int(sum(v > capacity for v in volumes)),
        }
    return record


def evidence(folder, archive, water):
    data = grade.score(folder, archive, CASES)
    store = {}
    for d in replay.DATES:
        book = data["periods"][d]["ledger"]
        if book["through"]["channel_hash"] != book["wake"]["channel_hash"]:
            raise ValueError("Undelayed transport changed")
        record = store[d] = json.loads((folder / f"{d}-edge.json").read_bytes())
        record["displacement"] = excursions(water, d, record["section"]["volume_m3"])
        control = record["trials"]["through"]["combined"]
        for mode, row in record["trials"].items():
            np.testing.assert_allclose(
                row["combined"]["in_kg"], control["in_kg"], rtol=1e-10
            )
            for segment in [row["combined"], *row["interval_balances"]]:
                gross = segment["in_kg"] + segment["initial_kg"]
                err = gross - segment["final_kg"] - segment["out_kg"]
                if abs(err) > gross * 1e-7:
                    raise ValueError("External budget")
            totals = row["store"]["full"]
            np.testing.assert_allclose(
                totals["gross_sea_in_kg"] + totals["initial_kg"],
                totals["delivered_kg"] + totals["returned_kg"] + totals["final_kg"],
                rtol=1e-10,
            )
    data["edge"] = store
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
    output = evidence(*map(Path, sys.argv[1:4]))
    Path(sys.argv[4]).write_text(json.dumps(output, indent=2, allow_nan=False) + "\n")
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
    for d, ledger in output["edge"].items():
        print(d, "area", ledger["section"]["mean_area_m2"])
        for key, x in ledger["trials"].items():
            row = x["store"]["full"]
            print(
                key,
                *[
                    round(row[k] / 1.0e6, 3)
                    for k in (
                        "gross_sea_in_kg",
                        "held_feed_kg",
                        "released_inland_kg",
                        "returned_kg",
                        "final_kg",
                    )
                ],
                x["combined"]["relative"],
            )
