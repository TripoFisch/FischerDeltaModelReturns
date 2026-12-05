"""Matched retained controls; no candidate fitting and no failed-candidate score."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


HERE = Path(__file__).resolve().parent
OLD = HERE.parent/"coastal_flux_e3_eval"
METRICS = module("contest_fixed_metrics", OLD/"score_radar.py")


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+"\n")


def arrays(path):
    with np.load(path) as z:
        return {key: z[key] for key in z.files if not key.startswith("model_E3_")}


def without_candidate(value):
    if isinstance(value, dict):
        return {k: without_candidate(v) for k, v in value.items() if not k.startswith("E3_")}
    return value


def compare(expected, actual, path="root"):
    """Every inherited scalar and support gate must survive, not just RMSE."""
    if isinstance(expected, dict):
        if expected.keys() != actual.keys():
            raise ValueError(f"Parity keys differ at {path}")
        rows = [compare(v, actual[k], path+"/"+k) for k, v in expected.items()]
        return sum(n for n, _ in rows), max((e for _, e in rows), default=0.)
    if isinstance(expected, (float, int)) and not isinstance(expected, bool):
        error = abs(expected-actual)
        if error > 1e-12:
            raise ValueError(f"Parity failure at {path}: {expected} != {actual}")
        return 1, error
    if expected != actual:
        raise ValueError(f"Parity failure at {path}")
    return 0, 0.


def common_time(data, kind):
    """Fixed Gaussian means of the piecewise-linear sampled control field.

    Barycentric evaluation is linear, so integrating its sampled knot values
    commutes with integrating nodal controls. Archived parity verifies this.
    A candidate with q/H must implement its own rational-field quadrature.
    """
    out = {**data}
    mask = np.zeros_like(data["mask"])
    adjacent = (np.diff(data["t"])[:-1] == 3600) & (np.diff(data["t"])[1:] == 3600)
    mask[1:-1] = data["mask"][:-2] & data["mask"][1:-1] & data["mask"][2:] & adjacent[:, None]
    out["mask"] = mask
    if kind == "instantaneous":
        return out
    points, weights = np.polynomial.legendre.leggauss(8)
    for key, value in data.items():
        if not key.startswith("model_"):
            continue
        means = np.full(value.shape, np.nan, complex)
        total = np.zeros_like(value[1:-1], dtype=complex)
        pieces = [(-3600., 0.)] if kind == "preceding_hour" else [(-1800., 0.), (0., 1800.)]
        for lo, hi in pieces:
            for point, weight in zip((lo+hi)/2+(hi-lo)*points/2, weights, strict=True):
                a = (point+3600)/3600 if point < 0 else point/3600
                left, right = (value[:-2], value[1:-1]) if point < 0 else (value[1:-1], value[2:])
                total += ((1-a)*left+a*right)*(hi-lo)*weight/2
        means[1:-1] = total/3600
        out[key] = means
    return out


def panels(data, comparison):
    return {"instantaneous": METRICS.panel(data, comparison),
            "time_operator_sensitivity": {kind: METRICS.panel(common_time(data, kind), comparison)
                                          for kind in ["instantaneous", "hour_centered", "preceding_hour"]}}


def save_pairs(out, data):
    out.mkdir()
    time_keys = {"observation", "repeat24h", "mask", "t"} | {k for k in data if k.startswith("model_")}
    static = {k: v for k, v in data.items() if k not in time_keys}
    np.savez_compressed(out/"locations.npz", **static)
    files = [{"file": "locations.npz", "sha256": sha(out/"locations.npz")}]
    for start in range(0, len(data["t"]), 16):
        path = out/f"hours-{start:03d}.npz"
        np.savez_compressed(path, **{k: data[k][start:start+16] for k in sorted(time_keys)})
        if path.stat().st_size >= 8_000_000:
            raise ValueError("Public pair chunk exceeds notebook cap")
        files.append({"file": path.name, "sha256": sha(path)})
    return files


def unique(reference, values, tolerance):
    near = abs(np.asarray(reference)[:, None]-np.asarray(values)[None, :]) <= tolerance
    if not np.all(near.sum(axis=1) == 1):
        raise ValueError("Reference location/time is not uniquely represented")
    return near.argmax(axis=1)


def provider_vectors(radar, times, yi, xi):
    """Use available prior-day observations before cropping the model window."""
    ti = unique(times, radar["t"], .01)
    full = np.asarray(radar["u"][:, yi, xi], float)+1j*np.asarray(radar["v"][:, yi, xi], float)
    previous = METRICS._model.interpolate_previous(radar["t"], full)
    return full[ti], previous[ti]


def restored_data(plan, old, radar):
    series = arrays(plan["frozen_inputs"]["series"]["path"])
    geo = json.loads(Path(plan["frozen_inputs"]["geometry"]["path"]).read_text())
    times = series["t"][:-1]
    yi, xi = unique(old["lat"], radar["lat"], 1e-5), unique(old["lon"], radar["lon"], 1e-5)
    observation, repeat = provider_vectors(radar, times, yi, xi)
    result = {key: old[key] for key in ["lat", "lon", "radar_flat_index", "observation_xy", "triangle", "weight", "triangle_id"]}
    result.update(t=times, observation=observation, repeat24h=repeat,
                  mask=np.isfinite(observation))
    nodes, weights = old["triangle"], old["weight"]
    # Every original physical coordinate is retained; coordinates are only
    # matched to provider grid identities, never moved to a different point.
    for branch in ["raw", "control"]:
        depth = np.asarray(geo["depth_m"], float)[None, :]+np.asarray(series[f"coast_{branch}_level"][:-1], float)
        result["mask"] &= (depth[:, nodes] >= .1).all(axis=-1)
        for operator in ["surface2m", "carrier", "top_level"]:
            suffix = "_views" if operator == "surface2m" else "_top" if operator == "top_level" else ""
            u, v = series[f"coast_{branch}_u{suffix}"], series[f"coast_{branch}_v{suffix}"]
            if operator == "surface2m":
                u, v = u[:, 0], v[:, 0]
            vector = np.asarray(u[:-1], float)+1j*np.asarray(v[:-1], float)
            if not np.isfinite(vector).all():
                raise ValueError("Frozen field support changed")
            result[f"model_{branch}_{operator}"] = np.sum(vector[:, nodes]*weights, axis=-1)
    old_t = unique(old["t"], result["t"], .01)
    for key in old:
        if key.startswith("model_") and not np.allclose(old[key], result[key][old_t], rtol=0, atol=1e-12):
            raise ValueError("Reconstructed control differs from retained exact geometry operator")
    before = np.isfinite(old["observation"])
    after = np.isfinite(observation[old_t])
    both = before & after
    delta = observation[old_t][both]-old["observation"][both]
    revision = {"matched_legacy_hours": len(old_t), "original_physical_locations": len(yi),
                "overlap_finite_pairs": int(both.sum()), "new_finite_pairs_on_old_clock": int((after & ~before).sum()),
                "lost_finite_pairs_on_old_clock": int((before & ~after).sum()),
                "max_vector_revision_mps": float(np.max(abs(delta))) if len(delta) else None,
                "rms_vector_revision_mps": float(np.sqrt(np.mean(abs(delta)**2))) if len(delta) else None,
                "additional_model_hours": len(times)-len(old_t), "provider_histories_merged": False}
    return result, revision


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("acquisition", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    plan = json.loads(args.plan.read_text())
    sources = {k: {**v, "actual_sha256": sha(v["path"])} for k, v in plan["frozen_inputs"].items()}
    if any(v["sha256"] != v["actual_sha256"] for v in sources.values()):
        raise ValueError("Frozen input identity failure")
    comparison_path = HERE.parent/"coastal_currents/plan.json"
    comparison = json.loads(comparison_path.read_text())
    preparation = {"plan_sha256": sha(args.plan), "sources": sources,
                   "code": {str(p): sha(p) for p in [Path(__file__), OLD/"score_radar.py", HERE.parent/"coastal_currents/model.py", comparison_path]}}
    write(args.out/"preparation.json", preparation)
    legacy = arrays(sources["legacy_pairs"]["path"])
    result = {"scope": "Retrospective exposed development periods; no forecast or independent-model superiority claim", "plan_sha256": sha(args.plan)}
    result["legacy"] = panels(legacy, comparison)
    old_result = json.loads(Path(sources["legacy_results"]["path"]).read_text())
    expected = without_candidate({key: old_result[key] for key in ["instantaneous", "time_operator_sensitivity"]})
    count, error = compare(expected, result["legacy"])
    counts = [result["legacy"]["instantaneous"][g]["all"]["all"]["pairs"] for g in ["all_models", "repeat_common"]]
    if counts != [258016, 182723]:
        raise ValueError("Declared legacy support changed")
    result["legacy_parity"] = {"pass": True, "scalars": count, "maximum_absolute_error": error, "counts": counts}
    result["legacy_pair_files"] = save_pairs(args.out/"legacy-pairs", legacy)
    write(args.out/"results.json", result)
    acquisition = json.loads((args.acquisition/"results.json").read_text())
    if acquisition.get("success") is not True or sha(args.acquisition/"normalized.npz") != acquisition["normalized_sha256"]:
        raise ValueError("Fresh acquisition is unsuccessful or not byte-bound")
    restored, revisions = restored_data(plan, legacy, arrays(args.acquisition/"normalized.npz"))
    result["restored_provider"] = panels(restored, comparison)
    result["provider_revisions"] = revisions
    result["restored_pair_files"] = save_pairs(args.out/"restored-pairs", restored)
    result["acquisition"] = {"results_sha256": sha(args.acquisition/"results.json"), **acquisition}
    result["candidate"] = {"status": "not_scored", "reason": "Awaiting full physical-gate and independent P2 sampling receipt"}
    result["independent_event"] = {"status": "unavailable", "reason": "No declared later complete transformed model issue archive; post-window radar is coverage only"}
    write(args.out/"results.json", result)
    print(json.dumps({"legacy_parity": result["legacy_parity"], "revisions": revisions,
                      "restored_primary": result["restored_provider"]["instantaneous"]["all_models"]["all"]["all"]}), flush=True)


if __name__ == "__main__":
    main()
