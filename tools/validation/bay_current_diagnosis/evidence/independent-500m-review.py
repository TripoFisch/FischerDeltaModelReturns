"""Independent source/mask and direct-metric audit of the Bay-owned contest.

No imports from either contest producer, shared metrics or interpolation code.
Closed-form time averages are used instead of the producer's Gaussian loop.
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
        return {k: z[k] for k in z.files}


def metric(obs, model):
    difference = model-obs
    return {"pairs": len(obs), "vector_rmse_mps": float(np.sqrt(np.dot(difference.real, difference.real)/len(obs)+np.dot(difference.imag, difference.imag)/len(obs))),
            "east_bias_mps": float(np.sum(difference.real)/len(obs)), "north_bias_mps": float(np.sum(difference.imag)/len(obs)),
            "speed_bias_mps": float(np.sum(np.hypot(model.real, model.imag)-np.hypot(obs.real, obs.imag))/len(obs)),
            "speed_mae_mps": float(np.sum(abs(np.hypot(model.real, model.imag)-np.hypot(obs.real, obs.imag)))/len(obs))}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root", type=Path)
    ap.add_argument("out", type=Path)
    a = ap.parse_args()
    if a.out.exists():
        raise ValueError("Preserve prior review")
    result = json.loads((a.root/"results.json").read_text())
    plan = json.loads((a.root/"plan.json").read_text())
    comparison = json.loads((a.root/"methods/tools/validation/coastal_currents/plan.json").read_text())
    for record in plan["inputs"].values():
        if sha(record["path"]) != record["sha256"]:
            raise ValueError("Source hash changed")
    for record in result["pair_files"]:
        if sha(a.root/"pairs"/record["file"]) != record["sha256"]:
            raise ValueError("Pair bytes changed")
    data = load(a.root/"pairs/locations.npz")
    chunks = [load(p) for p in sorted((a.root/"pairs").glob("hours-*.npz"))]
    data.update({key: np.concatenate([z[key] for z in chunks]) for key in chunks[0]})
    geom = json.loads(Path(plan["inputs"]["bay_geometry"]["path"]).read_text())
    radar = load(plan["inputs"]["radar"]["path"])
    with np.load(plan["inputs"]["series"]["path"]) as z:
        source = {k: z[k] for k in z.files if k.startswith("bay_") or k in ["t", "full_bay_x", "full_bay_y"]}
    used, tri = source["bay_used"], np.asarray(geom["triangles"], int)
    np.testing.assert_array_equal(source["t"][:-1], data["t"])
    np.testing.assert_array_equal(tri[data["triangle_id"]], data["triangle"])
    actual_gate = np.array([geom["mouth"]["inside"][i] == "1" for i in data["triangle_id"]])
    np.testing.assert_array_equal(actual_gate, data["gate_inside"])
    xy = np.column_stack([geom["x"], geom["y"]])
    np.testing.assert_allclose(np.sum(xy[data["triangle"]]*data["weight"][..., None], axis=1), data["observation_xy"], rtol=0, atol=1e-8)
    if np.any(data["weight"] < -1e-10) or not np.allclose(data["weight"].sum(axis=1), 1, rtol=0, atol=1e-10):
        raise ValueError("Uncontained sampled location")
    time_lookup = {int(t): i for i, t in enumerate(radar["t"])}
    rows = np.array([time_lookup[int(t)] for t in data["t"]])
    full = (radar["u"]+1j*radar["v"]).reshape(len(radar["t"]), -1)
    obs = full[rows][:, data["radar_flat_index"]]
    repeated = np.full(obs.shape, np.nan, complex)
    for i, t in enumerate(data["t"]):
        if int(t)-86400 in time_lookup:
            repeated[i] = full[time_lookup[int(t)-86400], data["radar_flat_index"]]
    np.testing.assert_array_equal(obs, data["observation"])
    np.testing.assert_array_equal(repeated, data["repeat24h"])
    mask = np.isfinite(obs)
    maximum_vector_error = 0.
    for branch in ["raw", "control"]:
        h = np.asarray(geom["depth_m"], float)[None]+np.asarray(source[f"bay_{branch}_level"][:-1, used], float)
        mask &= np.all(h[:, data["triangle"]] >= .1, axis=2)
        for operator, suffix in [("surface2m", "_views"), ("carrier", "")]:
            u, v = source[f"bay_{branch}_u{suffix}"], source[f"bay_{branch}_v{suffix}"]
            if suffix:
                u, v = u[:, 0], v[:, 0]
            vector = np.asarray(u, float)[:, used]+1j*np.asarray(v, float)[:, used]
            expected = (vector[:-1, data["triangle"]]*data["weight"]).sum(axis=2)
            retained = data[f"model_{branch}_{operator}"]
            error = float(np.max(abs(retained-expected)))
            maximum_vector_error = max(maximum_vector_error, error)
            if error > 1e-12:
                raise ValueError("Source to paired-vector mismatch")
            mask &= np.isfinite(expected)
    np.testing.assert_array_equal(mask, data["mask"])
    checks, maximum = 0, 0.

    def check(expected, actual):
        nonlocal checks, maximum
        error = abs(expected-actual)
        checks += 1
        maximum = max(maximum, error)
        if error > 1e-12:
            raise ValueError(f"Independent arithmetic mismatch: {expected} versus {actual}")

    domains = {"bay_owned_all": np.ones(len(actual_gate), bool), "bay_inside_Gate": actual_gate, "bay_outside_Gate": ~actual_gate}
    keys = [k for k in data if k.startswith("model_")]
    for domain, cells in domains.items():
        base = mask & cells[None]
        adjacent = np.zeros(base.shape, bool)
        adjacent[1:-1] = base[:-2] & base[1:-1] & base[2:] & ((np.diff(data["t"])[:-1] == 3600) & (np.diff(data["t"])[1:] == 3600))[:, None]
        clocks = [("primary", base)] + [(name, adjacent) for name in ["instantaneous", "hour_centered", "preceding_hour"]]
        for clock_name, supported in clocks:
            expected_panel = result["panels"][domain]["instantaneous"] if clock_name == "primary" else result["panels"][domain]["time_operator_sensitivity"][clock_name]
            models = {key.removeprefix("model_"): value.copy() for key, value in data.items() if key in keys}
            if clock_name in ("hour_centered", "preceding_hour"):
                for value in models.values():
                    value[1:-1] = (value[:-2]+6*value[1:-1]+value[2:])/8 if clock_name == "hour_centered" else (value[:-2]+value[1:-1])/2
            for group in ["all_models", "repeat_common"]:
                common = supported & (np.isfinite(repeated) if group == "repeat_common" else True)
                for block in [{"id": "all", "start": comparison["inputs"]["start_utc"], "end": comparison["inputs"]["end_utc"]}, *comparison["blocks"]]:
                    lo, hi = (datetime.fromisoformat(block[k]).timestamp() for k in ["start", "end"])
                    time_mask = (data["t"] >= lo) & (data["t"] < hi)
                    for region, (south, north, west, east) in comparison["regions"].items():
                        spatial = (data["lat"] >= south) & (data["lat"] <= north) & (data["lon"] >= west) & (data["lon"] <= east)
                        take = common & time_mask[:, None] & spatial[None]
                        row = expected_panel[group][block["id"]][region]
                        n, hours = int(take.sum()), int(take.any(axis=1).sum())
                        for name, value in [("pairs", n), ("hours", hours), ("cells", int(take.any(axis=0).sum()))]:
                            check(row[name], value)
                        eligible = n >= 24 and hours >= 24
                        if row["gate"] != ("pass" if eligible else "insufficient support"):
                            raise ValueError("Support eligibility changed")
                        if not eligible:
                            if row["scores"]:
                                raise ValueError("Unsupported scores present")
                            continue
                        candidates = {**models, "zero_current": np.zeros(obs.shape, complex)}
                        if group == "repeat_common":
                            candidates["observed_repeat24h"] = repeated
                        for name, predicted in candidates.items():
                            for quantity, value in metric(obs[take], predicted[take]).items():
                                check(row["scores"][name][quantity], value)
    report = {"pass": True, "results_sha256": sha(a.root/"results.json"), "audit_source_sha256": sha(__file__),
              "direct_scalar_checks": checks, "maximum_absolute_metric_difference": maximum,
              "maximum_reconstructed_vector_error_mps": maximum_vector_error,
              "source_masks_exact": True, "actual_geometry_and_Gate_classification_exact": True,
              "prior_day_before_crop_exact": True, "producer_imports": False,
              "scope": "Allthree Bay ownership/Gate panels, allblocks/regions, counts/gates, vectorRMSE, componentbias, speedbias/MAE and allthree time operators. Correlations and direction metrics are not independently recomputed here. Source vectors and every common mask reconstructed independently from frozenfields/normalizedradar."}
    a.out.write_text(json.dumps(report, indent=2)+"\n")
    print(json.dumps(report), flush=True)


if __name__ == "__main__":
    main()
