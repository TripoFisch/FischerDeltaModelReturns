"""Independent QR-based descriptive harmonic-error audit; no producer imports."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ["plan", "result", "out"]:
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    if args.out.exists():
        raise ValueError("Preserve previous review")
    plan, result = (json.loads(p.read_text()) for p in [args.plan, args.result])
    if result["plan_sha256"] != sha(args.plan):
        raise ValueError("Frozen decomposition plan changed")
    root = Path(plan["inputs"]["pairs_root"])
    if sha(root / "results.json") != plan["inputs"]["results_sha256"]:
        raise ValueError("Original pair receipt changed")
    old = json.loads((root / "results.json").read_text())
    for row in old["pair_files"]:
        if sha(root / "pairs" / row["file"]) != row["sha256"]:
            raise ValueError("Original pairs changed")
    with np.load(root / "pairs/locations.npz") as z:
        data = dict(z)
    chunks = []
    for path in sorted((root / "pairs").glob("hours-*.npz")):
        with np.load(path) as z:
            chunks.append(dict(z))
    data.update(
        {key: np.concatenate([chunk[key] for chunk in chunks]) for key in chunks[0]}
    )
    clock = (data["t"] - data["t"][0]) / 3600
    columns = []
    for period in plan["period_hours"].values():
        columns.extend(
            [np.cos(2 * np.pi * clock / period), np.sin(2 * np.pi * clock / period)]
        )
    design = np.column_stack(columns)
    count, maximum, fitted = 0, 0.0, {}

    def check(expected, stored):
        nonlocal count, maximum
        diff = float(np.max(abs(np.asarray(expected) - np.asarray(stored)), initial=0))
        count += np.asarray(expected).size
        maximum = max(maximum, diff)
        if diff > 1e-10:
            raise ValueError(f"Independent decomposition mismatch {diff}")

    def basic(mask, row):
        check(mask.sum(), row["pairs"])
        for branch in plan["branches"]:
            obs, model = data["observation"][mask], data["model_" + branch][mask]
            if not len(obs):
                continue
            difference = model - obs
            mse = np.sum(difference.real**2 + difference.imag**2) / len(obs)
            score = row["branches"][branch]
            check(mse, score["vector_mse_m2s2"])
            check(np.sqrt(mse), score["vector_rmse_mps"])
            check(
                [difference.real.mean(), difference.imag.mean()],
                score["bias_east_north_mps"],
            )

    for cell, row in enumerate(result["cells"]):
        keep = data["mask"][:, cell]
        check(keep.sum(), row["pairs"])
        if keep.sum() < 168:
            continue
        x = design[keep] - design[keep].mean(axis=0)
        q, r = np.linalg.qr(x, mode="reduced")
        check(q.T @ q, np.eye(8))
        for branch in plan["branches"]:
            obs, model = (
                data["observation"][keep, cell],
                data["model_" + branch][keep, cell],
            )
            error = model - obs
            centered = error - error.mean()
            projected = q @ (q.T @ centered)
            residual = centered - projected
            pieces = {
                "mean_mse": abs(error.mean()) ** 2,
                "astronomical_mse": np.sum(projected.real**2 + projected.imag**2)
                / len(error),
                "remaining_mse": np.sum(residual.real**2 + residual.imag**2)
                / len(error),
            }
            stored = row["branches"][branch]["harmonics"]
            for key, value in pieces.items():
                check(value, stored[key])
            check(
                sum(pieces.values()), np.sum(error.real**2 + error.imag**2) / len(error)
            )
            fitted[cell, branch] = pieces
            observation_fit = np.linalg.solve(r, q.T @ (obs - obs.mean()))
            model_fit = np.linalg.solve(r, q.T @ (model - model.mean()))
            for index, key in enumerate(plan["period_hours"]):
                for name, fit in [
                    ("observation", observation_fit),
                    ("model", model_fit),
                ]:
                    values = [
                        [fit[2 * index].real, -fit[2 * index + 1].real],
                        [fit[2 * index].imag, -fit[2 * index + 1].imag],
                    ]
                    check(
                        values, stored["constituents"][key][name + "_phasor_east_north"]
                    )

    for panel, blocks in result["panels"].items():
        south, north, west, east = plan["boxes"].get(
            "near_Gate" if panel.startswith("near_Gate") else panel,
            [-90, 90, -180, 180],
        )
        cells = (
            (data["lat"] >= south)
            & (data["lat"] <= north)
            & (data["lon"] >= west)
            & (data["lon"] <= east)
        )
        if panel == "near_Gate_inside":
            cells &= data["gate_inside"]
        elif panel == "near_Gate_outside":
            cells &= ~data["gate_inside"]
        for key, (first, last) in [
            ("all", (0, 336)),
            *[(f"B{i + 1}", span) for i, span in enumerate(plan["blocks"])],
        ]:
            mask = data["mask"] & cells[None]
            mask[:first] = False
            mask[last:] = False
            basic(mask, blocks[key])
            check(mask.any(axis=0).sum(), blocks[key]["cells"])
            check(mask.any(axis=1).sum(), blocks[key]["hours"])
        for branch in plan["branches"]:
            selected = [
                cell for cell in np.flatnonzero(cells) if (cell, branch) in fitted
            ]
            if not selected:
                continue
            weights = data["mask"][:, selected].sum(axis=0)
            stored = blocks["all"]["branches"][branch]["orthogonal_decomposition"]
            check(weights.sum(), stored["pairs"])
            check(len(selected), stored["cells"])
            for key in ["mean_mse", "astronomical_mse", "remaining_mse"]:
                check(
                    sum(
                        weight * fitted[cell, branch][key]
                        for cell, weight in zip(selected, weights, strict=True)
                    )
                    / weights.sum(),
                    stored[key],
                )
    receipt = {
        "pass": True,
        "results_sha256": sha(args.result),
        "plan_sha256": sha(args.plan),
        "source_sha256": sha(__file__),
        "scalar_checks": int(count),
        "maximum_absolute_difference": maximum,
        "producer_imports": False,
        "method": "Independent centered QR projection and triangular solve; all eligible cells, four branches, fixed constituent phasors, weighted component identities, panel/block MSE/bias/counts. Diagnostic fit only, no corrected forecast or skill assertion.",
    }
    args.out.write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt), flush=True)


if __name__ == "__main__":
    main()
