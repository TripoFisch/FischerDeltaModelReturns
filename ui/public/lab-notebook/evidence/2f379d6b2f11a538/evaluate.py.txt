"""Inland and whole-system verification of the returned sediment load."""

import json
import sys
from pathlib import Path

import anchor
import grade
import numpy as np
import replay
from interface import MODES

CASES = ("both", "wake", "toponly", "parcels", "longer", *MODES)


def evidence(folder, archive):
    data = grade.score(folder, archive, CASES)
    store = {}
    for d in replay.DATES:
        book = data["periods"][d]["ledger"]
        if book["plain"]["channel_hash"] != book["wake"]["channel_hash"]:
            raise ValueError("Undelayed transport changed")
        record = store[d] = json.loads((folder / f"{d}-interface.json").read_bytes())
        control = record["trials"]["plain"]["combined"]
        for mode, row in record["trials"].items():
            np.testing.assert_allclose(
                row["combined"]["in_kg"], control["in_kg"], rtol=1e-10
            )
            for segment in [row["combined"], *row["interval_balances"]]:
                gross = segment["in_kg"] + segment["initial_kg"]
                err = gross - segment["final_kg"] - segment["out_kg"]
                if abs(err) > gross * 1e-7:
                    raise ValueError("External budget")
            for account in row["stock_kg"]:
                np.testing.assert_allclose(
                    account["feed"],
                    account["release"] + account["held"] + account["grains"],
                    rtol=1e-10,
                    atol=1e-6,
                )
            settled = book["settling"]["channel_hash"]
            for key, jump in record["gradients"].items():
                if jump <= 0 and book[key]["channel_hash"] != settled:
                    raise ValueError("Neutral reference changed")
            for candidate, ref in zip(
                row["interval_balances"],
                record["trials"]["plain"]["interval_balances"],
                strict=True,
            ):
                np.testing.assert_allclose(candidate["in_kg"], ref["in_kg"], rtol=1e-10)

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
    for d, ledger in output["edge"].items():
        print(d, "area", ledger["section"]["mean_area_m2"], ledger["gradients"])
        for key, x in ledger["trials"].items():
            row = x["stock_kg"][-1]
            print(
                key,
                *[
                    round(row[k] / 1.0e6, 3)
                    for k in ("feed", "release", "ebb_release", "held", "grains")
                ],
                x["combined"]["relative"],
            )
