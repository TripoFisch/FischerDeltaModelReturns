"""Independent direct arithmetic/mask audit of retained coastal candidate vectors.

No producer/scorer imports. Uses closed-form piecewise-linear control averages.
The added q/H vectors are hash-bound inputs, not independently rederived here.
Requires NumPy; does not run a model, fetch observations or admit a candidate.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime
from pathlib import Path

import numpy as np


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def load(path):
    with np.load(path) as z:
        return {key: z[key] for key in z.files}


def pairs(folder, records):
    inventory = {record["file"]: record["sha256"] for record in records}
    assert len(inventory) == len(records)
    assert set(inventory) == {p.name for p in folder.glob("*.npz")}
    for name, expected in inventory.items():
        assert sha(folder / name) == expected, name
    static = load(folder / "locations.npz")
    chunks = [
        load(folder / name) for name in sorted(inventory) if name.startswith("hours-")
    ]
    assert all(z.keys() == chunks[0].keys() for z in chunks)
    static.update({key: np.concatenate([z[key] for z in chunks]) for key in chunks[0]})
    return static


def metrics(observation, predicted):
    error = predicted - observation
    speed_error = np.hypot(predicted.real, predicted.imag) - np.hypot(
        observation.real, observation.imag
    )
    return {
        "pairs": len(observation),
        "vector_rmse_mps": float(np.sqrt(np.mean(error.real**2 + error.imag**2))),
        "east_bias_mps": float(np.mean(error.real)),
        "north_bias_mps": float(np.mean(error.imag)),
        "speed_bias_mps": float(np.mean(speed_error)),
        "speed_mae_mps": float(np.mean(np.abs(speed_error))),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("controls", type=Path)
    ap.add_argument("candidate", type=Path)
    ap.add_argument("comparison", type=Path)
    ap.add_argument("contract", type=Path)
    ap.add_argument("output", type=Path)
    a = ap.parse_args()
    assert not a.output.exists(), "Preserve the prior independent audit"
    result = json.loads((a.candidate / "results.json").read_text())
    controls = json.loads((a.controls / "results.json").read_text())
    comparison = json.loads(a.comparison.read_text())
    contract = json.loads(a.contract.read_text())
    assert sha(a.controls / "results.json") == contract["controls_results_sha256"]
    assert sha(a.contract) == result["contract_sha256"]
    assert (
        controls["plan_sha256"]
        == result["plan_sha256"]
        == contract["parent_plan_sha256"]
    )
    inventory = result["added_vector_files"]
    assert set(inventory) == {
        p.name for p in (a.candidate / "added-vectors").glob("*.npz")
    }
    chunks = []
    for name, record in sorted(inventory.items()):
        path = a.candidate / "added-vectors" / name
        assert sha(path) == record["sha256"] and path.stat().st_size == record["bytes"]
        chunks.append(load(path))
    added = {key: np.concatenate([z[key] for z in chunks]) for key in chunks[0]}
    assert len(added["t"]) == 336 and np.all(np.diff(added["t"]) == 3600)
    checks, maximum, parity_checks, parity_maximum = 0, 0.0, 0, 0.0
    findings = {}

    def check(expected, actual):
        nonlocal checks, maximum
        error = abs(expected - actual)
        checks += 1
        maximum = max(maximum, error)
        assert np.isfinite(error) and error < 1e-12, (expected, actual)

    def parity(old, new):
        nonlocal parity_checks, parity_maximum
        if isinstance(old, dict):
            present = {k: v for k, v in new.items() if not k.startswith("candidate_")}
            assert old.keys() == present.keys()
            for k in old:
                parity(old[k], present[k])
        elif isinstance(old, (int, float)) and not isinstance(old, bool):
            error = abs(old - new)
            parity_checks += 1
            parity_maximum = max(parity_maximum, error)
            assert np.isfinite(error) and error < 1e-12
        else:
            assert old == new

    reference = None
    for cohort, folder, manifest in [
        ("legacy", "legacy-pairs", "legacy_pair_files"),
        ("restored_provider", "restored-pairs", "restored_pair_files"),
    ]:
        data = pairs(a.controls / folder, controls[manifest])
        location = {
            k: data[k]
            for k in (
                "lat",
                "lon",
                "radar_flat_index",
                "observation_xy",
                "triangle",
                "weight",
                "triangle_id",
            )
        }
        if reference is None:
            reference = location
        else:
            for key in location:
                np.testing.assert_array_equal(location[key], reference[key])
        ix = np.searchsorted(added["t"], data["t"])
        np.testing.assert_array_equal(added["t"][ix], data["t"])
        assert np.all(np.diff(data["t"]) > 0)
        assert all(added[k].shape == (336, len(data["lat"])) for k in added if k != "t")
        current = result["cohorts"][cohort]
        parity(
            controls[cohort],
            {k: current[k] for k in ("instantaneous", "time_operator_sensitivity")},
        )
        base = data["mask"]
        assert np.isfinite(data["observation"][base]).all()
        adjacent = np.zeros_like(base)
        adjacent[1:-1] = (
            base[:-2]
            & base[1:-1]
            & base[2:]
            & ((np.diff(data["t"])[:-1] == 3600) & (np.diff(data["t"])[1:] == 3600))[
                :, None
            ]
        )
        for clock in ("primary", "instantaneous", "hour_centered", "preceding_hour"):
            support = base if clock == "primary" else adjacent
            panel = (
                current["instantaneous"]
                if clock == "primary"
                else current["time_operator_sensitivity"][clock]
            )
            models = {
                key.removeprefix("model_"): values.copy()
                for key, values in data.items()
                if key.startswith("model_")
            }
            if clock in ("hour_centered", "preceding_hour"):
                for values in models.values():
                    values[1:-1] = (
                        (values[:-2] + 6 * values[1:-1] + values[2:]) / 8
                        if clock == "hour_centered"
                        else (values[:-2] + values[1:-1]) / 2
                    )
            delta = added[
                "instantaneous" if clock in ("primary", "instantaneous") else clock
            ][ix]
            for operator in ("surface2m", "top_level", "carrier"):
                models["candidate_" + operator] = models["raw_" + operator] + delta
            assert all(
                np.isfinite(values[support]).all() for values in models.values()
            ), "A candidate may not censor existing pairs"
            for group in ("all_models", "repeat_common"):
                common = support & (
                    np.isfinite(data["repeat24h"]) if group == "repeat_common" else True
                )
                for block in [
                    {
                        "id": "all",
                        "start": comparison["inputs"]["start_utc"],
                        "end": comparison["inputs"]["end_utc"],
                    },
                    *comparison["blocks"],
                ]:
                    lo, hi = (
                        datetime.fromisoformat(block[k]).timestamp()
                        for k in ("start", "end")
                    )
                    clock_mask = (data["t"] >= lo) & (data["t"] < hi)
                    for region, (south, north, west, east) in comparison[
                        "regions"
                    ].items():
                        spatial = (
                            (data["lat"] >= south)
                            & (data["lat"] <= north)
                            & (data["lon"] >= west)
                            & (data["lon"] <= east)
                        )
                        take = common & clock_mask[:, None] & spatial[None]
                        row = panel[group][block["id"]][region]
                        n, hours, cells = (
                            int(take.sum()),
                            int(take.any(axis=1).sum()),
                            int(take.any(axis=0).sum()),
                        )
                        for name, value in (
                            ("pairs", n),
                            ("hours", hours),
                            ("cells", cells),
                        ):
                            check(row[name], value)
                        eligible = n >= 24 and hours >= 24
                        assert row["gate"] == (
                            "pass" if eligible else "insufficient support"
                        )
                        if not eligible:
                            assert not row["scores"]
                            continue
                        observation = data["observation"][take]
                        predictions = {k: v[take] for k, v in models.items()}
                        predictions["zero_current"] = np.zeros(
                            len(observation), complex
                        )
                        if group == "repeat_common":
                            predictions["observed_repeat24h"] = data["repeat24h"][take]
                        assert predictions.keys() == row["scores"].keys()
                        for name, values in predictions.items():
                            for key, value in metrics(observation, values).items():
                                check(row["scores"][name][key], value)
        screens = []
        for row in current["declared_screens"]:
            panel = current["instantaneous"]["all_models"][row["block"]][row["region"]]
            if panel["gate"] != "pass":
                assert row["gate"] == "insufficient support"
                continue
            old, new = (
                panel["scores"][key]["vector_rmse_mps"]
                for key in ("control_surface2m", "candidate_surface2m")
            )
            limit = 0.0 if row["region"] == "all" else 0.05
            for key, value in (
                ("existing_rmse", old),
                ("candidate_rmse", new),
                ("relative_change", new / old - 1),
                ("maximum_increase", limit),
            ):
                check(row[key], value)
            assert row["gate"] == ("pass" if new <= old * (1 + limit) else "fail")
            screens.append(row)
        findings[cohort] = {
            "primary_pairs": int(base.sum()),
            "primary_hours": int(base.any(axis=1).sum()),
            "failed_screens": [r for r in screens if r["gate"] == "fail"],
            "near_Gate_primary_pairs": current["instantaneous"]["all_models"]["all"][
                "near_Gate"
            ]["pairs"],
        }
    report = {
        "pass": True,
        "results_sha256": sha(a.candidate / "results.json"),
        "control_results_sha256": sha(a.controls / "results.json"),
        "audit_source_sha256": sha(__file__),
        "comparison_sha256": sha(a.comparison),
        "contract_sha256": sha(a.contract),
        "direct_scalar_checks": checks,
        "maximum_absolute_metric_difference": maximum,
        "unchanged_control_scalar_checks": parity_checks,
        "maximum_control_parity_difference": parity_maximum,
        "added_vector_inventory_sha256": hashlib.sha256(
            json.dumps(inventory, sort_keys=True).encode()
        ).hexdigest(),
        "cohorts": findings,
        "producer_imports": False,
        "candidate_dye_admitted": False,
        "scope": "Independent arithmetic for both cohorts, every region/block/support group and all four time panels; exact existing masks, no candidate censoring, vector RMSE, east/north and speed bias, speed MAE, counts and declared screens. All pre-existing control scalars retain parity. Candidate added vectors are hash-bound retained inputs; q/H evaluation, native transport, correlation and direction arithmetic are not independently rederived by this audit.",
    }
    a.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(json.dumps(report), flush=True)


if __name__ == "__main__":
    main()
