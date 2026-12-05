"""Same-support numerical and output-operator diagnostics; retain every harm."""

from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np
import run

HERE = Path(__file__).resolve().parent


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


matched = load(
    HERE.parent / "salinity_matched_reference/score.py", "emmaton_matched_metrics"
)


def complete_model(values, expected_shape):
    if (
        values.shape != expected_shape
        or not np.isfinite(values).all()
        or (values < 0).any()
    ):
        raise ValueError(
            "Every model must provide the complete fixed target/time array"
        )


def differences(a, b, mask):
    return matched.metrics.errors(a[mask], b[mask])


def score(folder):
    folder = Path(folder)
    if (folder / "results.json").exists():
        raise FileExistsError("Preserve prior score")
    declaration = json.loads((folder / "declaration.json").read_text())
    plan = declaration["plan"]
    run.verify(folder, declaration)
    signature = run.digest(declaration)
    branch_data = {}
    receipts = {}
    for branch in plan["branches"]:
        receipt = json.loads((folder / branch / "complete.json").read_text())
        if (
            receipt["signature"] != signature
            or run.sha(folder / branch / "arrays.npz") != receipt["arrays_sha256"]
        ):
            raise ValueError("Branch source/array receipt differs")
        with np.load(folder / branch / "arrays.npz") as arrays:
            branch_data[branch] = {
                k: arrays[k].copy()
                for k in ("times", "samples", "adjacent", "final_channel_mean")
            }
        receipts[branch] = receipt
    if not receipts["baseline"]["baseline_parity"]["full_history"]["exact"]:
        raise ValueError("Prior baseline parity failed")
    analytic = json.loads((folder / "analytic.json").read_text())
    if analytic["signature"] != signature:
        raise ValueError("Analytic control source mismatch")
    reports = {}
    support = {}
    for event in plan["events"]:
        name = event["name"]
        with np.load(Path(declaration["reference"]) / (name + ".npz")) as arrays:
            t = arrays["times"]
            observed = arrays["observed"]
            raw = arrays["raw_qual"]
            flow = arrays["archive_flow"]
        expected = np.arange(
            run.stamp(event["origin"]) + 900, run.stamp(event["end"]) + 1, 900
        )
        if not np.array_equal(t, expected) or not np.isfinite(flow).all():
            raise ValueError("Fixed time/regime support changed")
        complete_model(raw, observed.shape)
        panels = {
            "node_output": {"raw_qual": raw},
            "channel_end_cell_diagnostic": {"raw_qual": raw},
        }
        for branch, values in branch_data.items():
            ix = np.searchsorted(values["times"], t)
            if not np.array_equal(values["times"][ix], t):
                raise ValueError("Branch clocks do not match")
            for panel, key in (
                ("node_output", "samples"),
                ("channel_end_cell_diagnostic", "adjacent"),
            ):
                selected = values[key][ix]
                complete_model(selected, observed.shape)
                panels[panel][branch] = selected
        panel_scores = {}
        previous_masks = None
        all_masks = []
        for panel, branches in panels.items():
            rows = {}
            masks = []
            for j, station in enumerate(plan["stations"]):
                rows[station], mask = matched.evaluate(
                    t,
                    observed[:, j],
                    {k: v[:, j] for k, v in branches.items()},
                    flow[:, j],
                )
                masks.append(mask)
            masks = np.column_stack(masks)
            if previous_masks is not None and not np.array_equal(masks, previous_masks):
                raise ValueError("Output-operator panels must share identical support")
            previous_masks = masks
            all_masks = masks
            comparisons = [
                matched.harms(rows, "baseline", candidate)
                for candidate in plan["branches"]
                if candidate != "baseline"
            ]
            comparisons.extend(
                matched.harms(rows, "raw_qual", candidate)
                for candidate in plan["branches"]
            )
            panel_scores[panel] = {
                "stations": rows,
                "all_stations": matched.aggregate(
                    rows, plan["stations"], list(branches)
                ),
                "comparisons": comparisons,
            }
        diagnostic = {}
        for j, station in enumerate(plan["stations"]):
            mask = all_masks[:, j]
            a = panels["node_output"]
            b = panels["channel_end_cell_diagnostic"]
            diagnostic[station] = {
                "time_half_minus_baseline": differences(
                    a["time_half"][:, j], a["baseline"][:, j], mask
                ),
                "time_quarter_minus_half": differences(
                    a["time_quarter"][:, j], a["time_half"][:, j], mask
                ),
                "space_half_minus_baseline": differences(
                    a["space_half"][:, j], a["baseline"][:, j], mask
                ),
                "cell_minus_node_by_branch": {
                    branch: differences(b[branch][:, j], a[branch][:, j], mask)
                    for branch in plan["branches"]
                },
                "model_minus_qual_by_panel": {
                    panel: {
                        branch: differences(values[branch][:, j], raw[:, j], mask)
                        for branch in plan["branches"]
                    }
                    for panel, values in panels.items()
                },
                "cell_minus_node_by_flow": {
                    regime: {
                        branch: differences(
                            b[branch][:, j], a[branch][:, j], mask & sel
                        )
                        for branch in plan["branches"]
                    }
                    for regime, sel in (
                        ("positive", flow[:, j] > 1),
                        ("negative", flow[:, j] < -1),
                        ("slack", abs(flow[:, j]) <= 1),
                    )
                },
            }
        reports[name] = {
            "panels": panel_scores,
            "convergence_and_operator": diagnostic,
            "common_samples": int(all_masks.sum()),
        }
        support[name + "_times"] = t
        support[name + "_mask"] = all_masks
    np.savez_compressed(folder / "shared-support.npz", **support)
    result = {
        "schema": 1,
        "signature": signature,
        "plan": plan,
        "branch_receipts": receipts,
        "events": reports,
        "analytic": analytic,
        "support_sha256": run.sha(folder / "shared-support.npz"),
        "final_channel_mean_differences": {
            branch: matched.metrics.errors(
                values["final_channel_mean"],
                branch_data["baseline"]["final_channel_mean"],
            )
            for branch, values in branch_data.items()
            if branch != "baseline"
        },
        "interpretation": "Published node output and diagnostic channel-end cells are different operators. No field or output timestamp moved; no parameter or observation chosen to improve a target score.",
    }
    run.verify(folder, declaration)
    run.save(folder / "results.json", result)
    print(
        json.dumps(
            {
                event: {
                    panel: rows["all_stations"]
                    for panel, rows in value["panels"].items()
                }
                for event, value in reports.items()
            },
            indent=2,
        )
    )
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    score(parser.parse_args().out)
