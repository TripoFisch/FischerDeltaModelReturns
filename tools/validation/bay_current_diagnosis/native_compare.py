"""Fixed 24-hour native-face operator diagnosis; no tuning or replacement score.

Requires numpy and h5py. Each cohort keeps original locations and observations;
all operators share the explicitly reported native/coarse wet support.
"""

from pathlib import Path
from datetime import datetime, timezone
import argparse, hashlib, json
import numpy as np
import h5py


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def write(p, value):
    Path(p).write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def containing(xy, triangles, points):
    corners = xy[triangles]
    low = corners.min(axis=1)
    high = corners.max(axis=1)
    found = np.full(len(points), -1, int)
    weights = np.full((len(points), 3), np.nan)
    for j, point in enumerate(points):
        candidates = np.flatnonzero(
            ((point >= low - 1e-7) & (point <= high + 1e-7)).all(axis=1)
        )
        for face in candidates:
            a, b, c = corners[face]
            matrix = np.column_stack([b - a, c - a])
            if np.linalg.det(matrix) == 0:
                continue
            v, w = np.linalg.solve(matrix, point - a)
            bary = np.array([1 - v - w, v, w])
            if bary.min() >= -1e-10:
                found[j] = face
                weights[j] = bary
                break
    return found, weights


def surface(values, depth, sigma, metres):
    """Physical layer overlap; never claim resolution within the first layer."""
    top = sigma[:-1, None] * depth[None, :]
    bottom = sigma[1:, None] * depth[None, :]
    cutoff = np.minimum(depth, np.maximum(metres, bottom[0]))
    weights = np.maximum(0, np.minimum(bottom, cutoff[None, :]) - top) / np.maximum(
        cutoff, 1e-20
    )
    return np.sum(weights * values, axis=0)


def score(observation, model):
    error = model - observation
    return {
        "pairs": len(error),
        "vector_rmse_mps": float(np.sqrt(np.mean(abs(error) ** 2))),
        "bias_east_north_mps": [float(error.real.mean()), float(error.imag.mean())],
        "speed_bias_mps": float(np.mean(abs(model) - abs(observation))),
        "speed_mae_mps": float(np.mean(abs(abs(model) - abs(observation)))),
        "observed_rms_speed_mps": float(np.sqrt(np.mean(abs(observation) ** 2))),
        "model_rms_speed_mps": float(np.sqrt(np.mean(abs(model) ** 2))),
    }


def load_pairs(root):
    result = json.loads((root / "results.json").read_text())
    for row in result["pair_files"]:
        assert sha(root / "pairs" / row["file"]) == row["sha256"]
    with np.load(root / "pairs/locations.npz") as z:
        data = {k: z[k] for k in z.files}
    chunks = []
    for p in sorted((root / "pairs").glob("hours-*.npz")):
        with np.load(p) as z:
            chunks.append({k: z[k] for k in z.files})
    data.update({k: np.concatenate([z[k] for z in chunks]) for k in chunks[0]})
    return data, result["pair_files"]


def evaluate(study, original, native, fine_xy, fine_triangles, name, output, plan):
    data, hashes = load_pairs(original)
    hours = np.asarray(plan["hour_indices"], int)
    assert np.array_equal(data["t"][hours], 1795219200 + hours * 3600)
    data = {
        k: (
            v[hours]
            if k in ["t", "observation", "repeat24h", "mask"] or k.startswith("model_")
            else v
        )
        for k, v in data.items()
    }
    faces, weights = containing(fine_xy, fine_triangles, data["observation_xy"])
    data["native_face"] = faces
    data["native_barycentric"] = weights
    valid = faces >= 0
    ix = np.maximum(0, faces)
    depth = np.full(data["mask"].shape, np.nan)
    thickness = depth.copy()
    wet = np.zeros(data["mask"].shape, bool)
    layers = np.full((len(hours), 20, len(faces)), np.nan, complex)
    interfaces = []
    for field in ["native2m", "native1m", "nativeTop", "nativeMean"]:
        data["model_" + field] = np.full(data["mask"].shape, np.nan, complex)
    for j, hour in enumerate(hours):
        row = next(r for r in native["hours"] if r["hour_index"] == int(hour))
        assert row["success"]
        stamp = datetime.fromtimestamp(row["valid_unix"], timezone.utc).strftime(
            "%Y%m%dT%H%MZ"
        )
        path = study / "acquire-r2/native" / (stamp + ".npz")
        assert sha(path) == row["native_sha256"]
        with np.load(path) as z:
            uv = np.asarray(z["u_layers"], float) + 1j * np.asarray(
                z["v_layers"], float
            )
            h = np.asarray(z["depth"], float)
            sigma = z["sigma"]
            assert float(z["t"]) == data["t"][j] and np.isfinite(uv).all()
            layers[j, :, valid] = uv[:, ix[valid]].T
            interfaces.append(sigma)
            depth[j, valid] = h[ix[valid]]
            thickness[j, valid] = sigma[1] * h[ix[valid]]
            wet[j] = valid & (h[ix] >= 0.1)
            views = {
                "native2m": surface(uv, h, sigma, 2.0),
                "native1m": surface(uv, h, sigma, 1.0),
                "nativeTop": uv[0],
                "nativeMean": uv.mean(axis=0),
            }
            for key, values in views.items():
                data["model_" + key][j, valid] = values[ix[valid]]
    data["native_depth_m"] = depth
    data["native_top_thickness_m"] = thickness
    data["native_layers"] = layers
    data["native_sigma"] = np.asarray(interfaces)
    original_mask = data["mask"].copy()
    data["original_mask"] = original_mask
    data["native_wet"] = wet
    data["mask"] = original_mask & wet
    for k, v in data.items():
        if k.startswith("model_"):
            assert np.isfinite(v[data["mask"]]).all()
    data["model_zero"] = np.zeros_like(data["observation"])
    np.savez_compressed(output / (name + "-pairs.npz"), **data)
    boxes = {
        "all_Bay": [-90, 90, -180, 180],
        "near_Gate": [37.72, 37.90, -122.65, -122.40],
        "near_Gate_inside": [37.72, 37.90, -122.65, -122.40],
        "near_Gate_outside": [37.72, 37.90, -122.65, -122.40],
        "Pacifica_HalfMoon": [37.30, 37.72, -122.80, -122.35],
        "north_coast": [37.90, 38.30, -123.40, -122.40],
    }
    panels = {}
    blocks = {
        "all": (0, 336),
        "B1": (0, 72),
        "B2": (72, 144),
        "B3": (144, 216),
        "B4": (216, 288),
        "B5": (288, 336),
    }
    for panel, (s, n, w, e) in boxes.items():
        chosen = (
            (data["lat"] >= s)
            & (data["lat"] <= n)
            & (data["lon"] >= w)
            & (data["lon"] <= e)
        )
        if panel == "near_Gate_inside":
            chosen &= data["gate_inside"]
        if panel == "near_Gate_outside":
            chosen &= ~data["gate_inside"]
        panels[panel] = {}
        for block, (lo, hi) in blocks.items():
            subset = chosen[None, :] & ((hours >= lo) & (hours < hi))[:, None]
            initial = original_mask & subset
            common = data["mask"] & subset
            row = {
                "original_pairs": int(initial.sum()),
                "common_pairs": int(common.sum()),
                "distinct_hours": int(common.any(axis=1).sum()),
                "observed_cells": int(common.any(axis=0).sum()),
                "native_absent_pairs": int((initial & ~valid[None, :]).sum()),
                "native_dry_pairs": int((initial & valid[None, :] & ~wet).sum()),
                "metrics": {},
            }
            if common.any():
                for key, value in data.items():
                    if key.startswith("model_"):
                        row["metrics"][key[6:]] = score(
                            data["observation"][common], value[common]
                        )
                row["operator_difference_rms_mps"] = {
                    key: float(np.sqrt(np.mean(abs((data[a] - data[b])[common]) ** 2)))
                    for key, a, b in [
                        ("remap", "model_raw_surface2m", "model_native2m"),
                        ("1m_minus_2m", "model_native1m", "model_native2m"),
                        ("top_minus_2m", "model_nativeTop", "model_native2m"),
                    ]
                }
                row["first_layer_thickness_m_percentiles_0_50_95_100"] = np.percentile(
                    thickness[common], [0, 50, 95, 100]
                ).tolist()
            repeat = common & np.isfinite(data["repeat24h"])
            row["repeat_common_pairs"] = int(repeat.sum())
            row["repeat_common_metrics"] = {}
            if repeat.any():
                for key, value in data.items():
                    if key.startswith("model_"):
                        row["repeat_common_metrics"][key[6:]] = score(
                            data["observation"][repeat], value[repeat]
                        )
                row["repeat_common_metrics"]["repeat24h"] = score(
                    data["observation"][repeat], data["repeat24h"][repeat]
                )
            panels[panel][block] = row
    lost = np.argwhere(original_mask & ~wet)
    return {
        "original_results_sha256": sha(original / "results.json"),
        "original_pairs": hashes,
        "paired_file": name + "-pairs.npz",
        "paired_sha256": sha(output / (name + "-pairs.npz")),
        "locations": len(faces),
        "native_absent_grid_ids": data["radar_flat_index"][~valid].tolist(),
        "lost_observed_pairs": [
            {
                "hour_index": int(hours[t]),
                "radar_flat_index": int(data["radar_flat_index"][j]),
                "reason": "absent" if not valid[j] else "dry",
            }
            for t, j in lost
        ],
        "panels": panels,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("study", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    a.output.mkdir(exist_ok=False)
    plan = json.loads((a.study / "source/native-hours-plan.json").read_text())
    native = json.loads((a.study / "acquire-r2/results.json").read_text())
    assert (
        native["complete"]
        and native["all_coarse_parity_pass"]
        and [r["hour_index"] for r in native["hours"]] == plan["hour_indices"]
    )
    template = a.study / "template.nc"
    assert (
        sha(template)
        == "135accdc4e8543882c4ebc2dd41f0081b66775dfaa12424178d079f4d146b89c"
    )
    with h5py.File(template) as f:
        xy = np.c_[f["x"][:], f["y"][:]].astype(float)
        tri = f["nv"][:].T.astype(int) - 1
    original = Path(
        "/srv/fdmr-compute/research/bay-nearshore-current-20261205o/controls-o1"
    )
    assert (
        sha(original / "results.json")
        == "d2058bf2f045daa41f85899479298a9682da3ce6439c13e91d1835f9d6b0d87a"
    )
    cohorts = {"2km": original, "500m": a.study / "radar-500m-r2"}
    receipt = {
        "scope": "Fixed24 exposed hours; native source and observation-operator diagnosis, not a 14-day replacement score or forecast improvement. Every block including harms is descriptive; blocks may contain fewer than24 hours.",
        "source_sha256": sha(__file__),
        "plan_sha256": sha(a.study / "source/native-hours-plan.json"),
        "500m_plan_sha256": sha(a.study / "source/radar-500m-plan.json"),
        "acquisition_sha256": sha(a.study / "acquire-r2/results.json"),
        "cohorts": {},
    }
    for name, path in cohorts.items():
        receipt["cohorts"][name] = evaluate(
            a.study, path, native, xy, tri, name, a.output, plan
        )
    write(a.output / "results.json", receipt)
    print(
        json.dumps(
            {
                k: v["panels"]["near_Gate_inside"]["all"]
                for k, v in receipt["cohorts"].items()
            }
        )
    )


if __name__ == "__main__":
    main()
