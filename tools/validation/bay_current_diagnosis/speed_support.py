"""Predeclared speed/observation-availability diagnostic, never a score filter."""

from pathlib import Path
import argparse, json
import numpy as np
from native_compare import load_pairs, sha, write


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("study", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    a.output.mkdir(exist_ok=False)
    plan = a.study / "source/speed-support-plan.json"
    root = Path(
        "/srv/fdmr-compute/research/coastal-currents-20261204h/results/fields-h2"
    )
    series_path = root / "series.npz"
    geometry_path = root / "branches/control/geometry/bay.json"
    assert (
        sha(series_path)
        == "300054746441f531f7da0dd9a91b52942b61a6e86055198c83be02df9004b86c"
    )
    assert (
        sha(geometry_path)
        == "d1f129edcc89156c97da6b7adb027f7f223af2f7abd03277205867b693da294b"
    )
    series = np.load(series_path)
    geo = json.loads(geometry_path.read_text())
    used = series["bay_used"]
    cohorts = {
        "2km": Path(
            "/srv/fdmr-compute/research/bay-nearshore-current-20261205o/controls-o1"
        ),
        "500m": a.study / "radar-500m-r2",
    }
    result = {
        "plan_sha256": sha(plan),
        "source_sha256": sha(__file__),
        "inputs": {
            str(series_path): sha(series_path),
            str(geometry_path): sha(geometry_path),
        },
        "cohorts": {},
    }
    for name, path in cohorts.items():
        data, _ = load_pairs(path)
        wet = np.ones_like(data["mask"])
        for branch in ["raw", "control"]:
            depth = (
                np.asarray(geo["depth_m"])[None, :]
                + series["bay_" + branch + "_level"][:-1, used]
            )
            wet &= (depth[:, data["triangle"]] >= 0.1).all(axis=-1)
        assert not (data["mask"] & ~wet).any()
        fast = abs(data["model_raw_surface2m"]) > 1
        obs = data["mask"]
        covered = obs.sum(axis=0) >= 168
        near = (
            (data["lat"] >= 37.72)
            & (data["lat"] <= 37.90)
            & (data["lon"] >= -122.65)
            & (data["lon"] <= -122.4)
        )
        panels = {}
        for panel, loc in [
            ("all_Bay", np.ones(len(near), bool)),
            ("near_Gate", near),
            ("near_Gate_inside", near & data["gate_inside"]),
            ("near_Gate_outside", near & ~data["gate_inside"]),
        ]:
            panels[panel] = {}
            for support, chosen in [
                ("all_fixed_locations", loc),
                ("at_least168observations", loc & covered),
            ]:
                row = {"grid_cells": int(chosen.sum()), "bins": {}}
                for category, pick in [
                    ("model_at_most1mps", ~fast),
                    ("model_above1mps", fast),
                ]:
                    mask = wet & chosen[None, :] & pick
                    n = int(mask.sum())
                    seen = mask & obs
                    row["bins"][category] = {
                        "wet_model_pairs": n,
                        "observed_pairs": int(seen.sum()),
                        "missing_observation_pairs": int((mask & ~obs).sum()),
                        "observation_fraction": float(seen.sum() / n) if n else None,
                        "observed_speed_above1mps": int(
                            (seen & (abs(data["observation"]) > 1)).sum()
                        ),
                        "max_observed_speed_mps": float(
                            abs(data["observation"][seen]).max()
                        )
                        if seen.any()
                        else None,
                    }
                panels[panel][support] = row
        # Per-cell availability supports checking aggregation confounding.
        rows = []
        for j in range(len(near)):
            row = {
                "radar_flat_index": int(data["radar_flat_index"][j]),
                "lon": float(data["lon"][j]),
                "lat": float(data["lat"][j]),
                "inside_gate": bool(data["gate_inside"][j]),
                "paired_observations": int(obs[:, j].sum()),
                "bins": {},
            }
            for category, pick in [
                ("model_at_most1mps", ~fast[:, j]),
                ("model_above1mps", fast[:, j]),
            ]:
                mask = wet[:, j] & pick
                row["bins"][category] = {
                    "wet_model_pairs": int(mask.sum()),
                    "observed_pairs": int((mask & obs[:, j]).sum()),
                }
            rows.append(row)
        np.savez_compressed(
            a.output / (name + "-support.npz"), wet=wet, fast=fast, observed=obs
        )
        result["cohorts"][name] = {
            "original_results_sha256": sha(path / "results.json"),
            "support_sha256": sha(a.output / (name + "-support.npz")),
            "panels": panels,
            "cells": rows,
        }
    write(a.output / "results.json", result)
    print(
        json.dumps(
            {
                k: v["panels"]["near_Gate_inside"]["at_least168observations"]
                for k, v in result["cohorts"].items()
            }
        )
    )


if __name__ == "__main__":
    main()
