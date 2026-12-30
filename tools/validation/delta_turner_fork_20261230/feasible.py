"""Post-score compatibility test only. Never used as an input to a candidate."""

import json
import sys
from pathlib import Path

import numpy as np
from circuit import Response
from components import OMEGA, components, read, screen
from score import evaluate
from water import CASES


def inverse_response(resp, series, measure, ratio):
    """Which two real response components would exactly close the paired residual?"""
    station, _ = resp.station(resp.q, resp.head, resp.target, ratio)
    wave = station * np.exp(1j * OMEGA * np.arange(len(series)) * 900)
    mask = np.isfinite(measure)
    a, b, p, r = components(
        [
            series,
            measure,
            np.where(mask, wave.real, np.nan),
            np.where(mask, -wave.imag, np.nan),
        ]
    )
    basis = np.array([[p.real, r.real], [p.imag, r.imag]])
    d = np.linalg.solve(basis, [(b - a).real, (b - a).imag])
    delta = complex(*d)
    # Znew*(Q0+dQ)=Zold*Q0-Zload*dQ. This is a feasibility boundary,
    # never a coefficient proposal or another observation-derived replay.
    total = resp.q0 + delta
    if abs(total) < 1e-9:
        raise ValueError("Undefined zero-flow limit")
    required = (resp.z0 * resp.q0 - resp.load * delta) / total
    return {
        "resistance_ratio": float(required.real / resp.z0.real),
        "reactance_ratio": float(required.imag / resp.z0.imag),
        "passive_resistance": bool(required.real >= 0),
        "basis_condition": np.linalg.cond(basis),
    }


def report(folder, turner, dest):
    cases = json.loads((dest / "cases.json").read_bytes())
    data = {}
    for date in CASES:
        x = dict(np.load(folder / (date + ".npz")))
        records, _ = read(turner, date)
        obs, _ = screen(records, x["clock"])
        row = {}
        controls = {}
        trn = obs["TRN", 20]
        for code in ("HOL", "MDM", "OBI", "OH4"):
            measured = obs[code, 20]
            common = np.isfinite(trn + measured)
            if common.mean() < 0.75:
                continue
            a = evaluate(x["TRNq"], np.where(common, trn, np.nan), False)
            b = evaluate(x[code + "q"], np.where(common, measured, np.nan), False)
            controls[code] = a["delay_min"] - b["delay_min"]
        row["excess_relative_minutes"] = controls
        row["median_minutes"] = np.median(list(controls.values()))
        for mode in ("tangent", "finite"):
            if mode == "finite":
                x["abs_flow"] = x["effective"]
            resp = Response(x)
            row[mode] = inverse_response(
                resp, x["TRNq"], trn, 1571 * 0.3048 / resp.site.length
            )
            ref = dest if mode == "tangent" else dest / "finite"
            variants = (
                cases
                if mode == "tangent"
                else json.loads((ref / "cases.json").read_bytes())
            )[date]["variants"]
            ratios = np.array(
                [v["impedance"][1] / resp.z0.imag for v in variants.values()]
            )
            row[mode]["tested_reactance_ratios"] = [ratios.min(), ratios.max()]
        print(
            date,
            round(row["median_minutes"], 1),
            *[
                tuple(
                    round(row[m][k], 2) for k in ("resistance_ratio", "reactance_ratio")
                )
                for m in ("tangent", "finite")
            ],
            row["tangent"]["tested_reactance_ratios"],
        )
        data[date] = row
    return data


if __name__ == "__main__":
    output = report(*map(Path, sys.argv[1:4]))
    Path(sys.argv[4]).write_text(json.dumps(output, indent=2, allow_nan=False) + "\n")
