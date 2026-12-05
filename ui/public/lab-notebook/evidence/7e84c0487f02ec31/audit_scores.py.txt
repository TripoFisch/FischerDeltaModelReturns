"""Recalculate every radar panel without importing the experiment's scorer."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime
from pathlib import Path

import numpy as np


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def independent_metrics(observed, modeled):
    u, v, x, y = (np.asarray(a, dtype=np.float64) for a in (observed.real, observed.imag, modeled.real, modeled.imag))
    du, dv = x - u, y - v
    os, ms = np.hypot(u, v), np.hypot(x, y)
    ou, ov, mx, my = u - u.mean(), v - v.mean(), x - x.mean(), y - y.mean()
    numerator_real = np.mean(ou * mx + ov * my)
    numerator_imag = np.mean(ou * my - ov * mx)
    denominator = np.sqrt(np.mean(ou * ou + ov * ov) * np.mean(mx * mx + my * my))
    directional = (os >= .1) & (ms > 0)
    turn = np.arctan2(y[directional], x[directional]) - np.arctan2(v[directional], u[directional])
    turn = np.arctan2(np.sin(turn), np.cos(turn))
    return {"pairs": observed.size, "vector_rmse_mps": float(np.sqrt(np.mean(du * du + dv * dv))),
            "east_bias_mps": float(du.mean()), "north_bias_mps": float(dv.mean()),
            "speed_bias_mps": float(np.mean(ms - os)), "speed_mae_mps": float(np.mean(abs(ms - os))),
            "demeaned_complex_correlation_magnitude": float(np.hypot(numerator_real, numerator_imag) / denominator) if denominator else None,
            "demeaned_complex_correlation_angle_degrees": float(np.degrees(np.arctan2(numerator_imag, numerator_real))) if denominator else None,
            "direction_pairs": int(directional.sum()),
            "direction_mae_degrees": float(np.degrees(abs(turn)).mean()) if directional.any() else None}


def run(folder: Path, plan_path: Path, fields: Path | None = None) -> dict:
    published = json.loads((folder / "results.json").read_text())
    plan = json.loads(plan_path.read_text())
    assert published["plan_sha256"] == digest(plan_path)
    series = None
    if fields:
        assert published["series_sha256"] == digest(fields)
        series = dict(np.load(fields, allow_pickle=False))
    count, panels, maximum_error = 0, 0, 0.

    def same(actual, expected, context):
        nonlocal count, maximum_error
        count += 1
        if actual is None or expected is None or isinstance(actual, str):
            assert actual == expected, (context, actual, expected)
        else:
            error = abs(actual - expected)
            maximum_error = max(maximum_error, error)
            assert error <= 1e-10 * max(1, abs(expected)), (context, actual, expected)

    blocks = {b["id"]: b for b in [{"id": "all", "start": plan["inputs"]["start_utc"], "end": plan["inputs"]["end_utc"]}, *plan["blocks"]]}
    datasets = []
    pairs_hashes = {}
    for reach, groups in published["panels"].items():
        pair_path = folder / f"{reach}-pairs.npz"
        if reach == "source_overlap":
            pair_path = folder / "source-overlap-pairs.npz"
        pairs_hashes[reach] = digest(pair_path)
        if reach in published["support"]:
            assert digest(pair_path) == published["support"][reach]["pairs_sha256"]
        z = dict(np.load(pair_path, allow_pickle=False))
        datasets.append((reach, groups, z, True))
        if reach in published.get("time_operator_sensitivity", {}):
            inner = np.zeros_like(z["mask"])
            adjacent = (z["t"][1:-1] - z["t"][:-2] == 3600) & (z["t"][2:] - z["t"][1:-1] == 3600)
            inner[1:-1] = z["mask"][:-2] & z["mask"][1:-1] & z["mask"][2:] & adjacent[:, None]
            for convention, by_block in published["time_operator_sensitivity"][reach].items():
                changed = {**z, "mask": inner}
                for key, value in z.items():
                    if key.startswith("bary_"):
                        value = value.copy()
                        if convention == "hour_centered":
                            value[1:-1] = (z[key][:-2] + 6 * z[key][1:-1] + z[key][2:]) / 8
                        elif convention == "preceding_hour":
                            value[1:-1] = (z[key][:-2] + z[key][1:-1]) / 2
                        else:
                            assert convention == "instantaneous"
                        changed[key] = value
                datasets.append((reach + "/time/" + convention, {"bary": by_block}, changed, False))
    for reach, groups, z, primary in datasets:
        assert np.all(np.diff(z["t"]) > 0) and np.all(z["t"] % 3600 == 0)
        assert np.allclose(z["weight"].sum(axis=1), 1, rtol=0, atol=1e-10)
        assert (z["weight"] >= -1e-10).all()
        if series is not None and primary and reach in ("coast", "bay"):
            prefix = "coast" if reach == "coast" else "full_bay"
            index = np.searchsorted(series["t"], z["t"])
            assert np.array_equal(series["t"][index], z["t"])
            expected_mask = np.isfinite(z["observation"])
            nearest_mask = np.isfinite(z["observation"]) & (z["nearest_distance_m"][None] <= 2000)
            for branch in (["raw", "control", "E1"] if reach == "coast" else ["raw", "control"]):
                stem = reach + "_" + branch + "_"
                depth = series[prefix + "_depth"][None] + series[stem + "level"][index]
                wet = (depth[:, z["triangle"]] > 0).all(axis=-1)
                expected_mask &= wet
                nearest_mask &= wet
                for operator in (["surface2m", "carrier", "top_level"] if reach == "coast" else ["surface2m", "carrier"]):
                    if operator == "surface2m":
                        vector = series[stem + "u_views"][index, 0] + 1j * series[stem + "v_views"][index, 0]
                    else:
                        suffix = "_top" if operator == "top_level" else ""
                        vector = series[stem + "u" + suffix][index] + 1j * series[stem + "v" + suffix][index]
                    sampled = np.einsum("tij,ij->ti", vector[:, z["triangle"]], z["weight"])
                    nearest = vector[:, z["nearest_node"]]
                    assert np.allclose(sampled, z[f"bary_{branch}_{operator}"], rtol=0, atol=2e-15, equal_nan=True)
                    assert np.array_equal(nearest, z[f"nearest_{branch}_{operator}"], equal_nan=True)
                    expected_mask &= np.isfinite(sampled)
                    nearest_mask &= np.isfinite(nearest)
            nearest_mask &= expected_mask
            assert np.array_equal(expected_mask, z["mask"])
            assert np.array_equal(nearest_mask, z["nearest_mask"])
        for group, by_block in groups.items():
            operator = group.split("_")[0]
            base = z["mask"] if operator == "bary" else z["nearest_mask"]
            if "repeat" in group:
                base = base & np.isfinite(z["repeat24h"])
            for block, by_region in by_block.items():
                start, end = (datetime.fromisoformat(blocks[block][k]).timestamp() for k in ("start", "end"))
                time_mask = (z["t"] >= start) & (z["t"] < end)
                for region, row in by_region.items():
                    s, n, w, e = plan["regions"][region]
                    cell_mask = (z["lat"] >= s) & (z["lat"] <= n) & (z["lon"] >= w) & (z["lon"] <= e)
                    mask = base & time_mask[:, None] & cell_mask[None]
                    hours, cells, pairs = int(mask.any(axis=1).sum()), int(mask.any(axis=0).sum()), int(mask.sum())
                    context = (reach, group, block, region)
                    for key, actual in {"pairs": pairs, "hours": hours, "cells": cells, "eligible_clock_hours": int(time_mask.sum()),
                                        "potential_contained_pairs": int(time_mask.sum() * cell_mask.sum()),
                                        "gate": "pass" if hours >= 24 and pairs >= 24 else "insufficient support"}.items():
                        same(actual, row[key], (*context, key))
                    if row["gate"] != "pass":
                        assert row["scores"] == {}
                        continue
                    obs = z["observation"][mask]
                    for branch, metrics in row["scores"].items():
                        if branch == "zero_current":
                            model = np.zeros(obs.shape, complex)
                        elif branch == "observed_repeat24h":
                            model = z["repeat24h"][mask]
                        else:
                            model = z[f"{operator}_{branch}"][mask]
                        assert np.isfinite(obs).all() and np.isfinite(model).all()
                        panels += 1
                        calculated = independent_metrics(obs, model)
                        if "per_cell_temporal_anomaly_correlation_magnitude" in metrics:
                            cell_ids = np.nonzero(mask)[1]
                            samples = np.bincount(cell_ids, minlength=mask.shape[1])
                            denom = np.maximum(samples, 1)
                            means = []
                            for values in (obs, model):
                                real = np.bincount(cell_ids, weights=values.real, minlength=len(denom)) / denom
                                imag = np.bincount(cell_ids, weights=values.imag, minlength=len(denom)) / denom
                                means.append(real + 1j * imag)
                            anomaly = independent_metrics(obs - means[0][cell_ids], model - means[1][cell_ids])
                            calculated["per_cell_temporal_anomaly_correlation_magnitude"] = anomaly["demeaned_complex_correlation_magnitude"]
                            calculated["per_cell_temporal_anomaly_correlation_angle_degrees"] = anomaly["demeaned_complex_correlation_angle_degrees"]
                        assert set(calculated) == set(metrics)
                        for key, actual in calculated.items():
                            same(actual, metrics[key], (*context, branch, key))
    for row in published["declared_observation_gate"]:
        scores = published["panels"]["coast"]["bary"][row["block"]][row["region"]]
        if scores["gate"] != "pass":
            same("no support", row["gate"], row)
            continue
        old = scores["scores"]["control_surface2m"]["vector_rmse_mps"]
        new = scores["scores"]["E1_surface2m"]["vector_rmse_mps"]
        limit = 0 if row["region"] == "all" else .05
        same(new / old - 1, row["relative_rmse_change"], row)
        same(limit, row["maximum_allowed_increase"], row)
        same("pass" if new <= old * (1 + limit) else "fail", row["gate"], row)
    return {"passed": True, "scalar_checks": count, "scored_branch_panels": panels,
            "maximum_scalar_error": maximum_error, "results_sha256": digest(folder / "results.json"),
            "plan_sha256": digest(plan_path), "audit_source_sha256": digest(__file__),
            "pair_array_sha256": pairs_hashes,
            "independent_sample_and_mask_reconstruction": series is not None,
            "scope": "Independent component-form vector arithmetic, block/region/support counts and declared observation-gate reconstruction. Does not prove sensor quality, full-model physical skill or independent forecast skill."}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--scores", type=Path, required=True)
    p.add_argument("--plan", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--fields", type=Path)
    a = p.parse_args()
    a.output.write_text(json.dumps(run(a.scores, a.plan, a.fields), indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
