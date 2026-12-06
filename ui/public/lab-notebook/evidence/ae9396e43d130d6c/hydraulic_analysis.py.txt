"""Read retained synthetic Gate witnesses; no model execution or interpolation.

Example from workspace root:
  python outputs/gate-transport-controls-20261206/hydraulic-analysis/analyze.py \
    --inputs outputs/gate-coupling-prototype-20261206 \
    --manifest work/FischerDeltaModelReturns/tools/validation/gate_coupling_prototype/evidence/manifest.json

The diagnostics are post hoc descriptions of already exposed runs. Thresholds
are reported together, not used to select or discard a case. Face zero is the
Bay port; face32 is the coastal port. Layer zero is the surface layer. Native
substep trajectories/durations and rejected iteration states were not retained.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

RUNS = [("c30", "c", "30"), ("c60", "c", "60"),
        ("f15", "f", "15"), ("f7.5", "f", "7.5"),
        ("g30", "g", "30"), ("g15", "g", "15")]
KEYS = ["time_s", "gate_face_velocity_ms", "gate_face_flow_m3s",
        "gate_volume_m3", "basin_volume_m3", "gate_salt_psum3",
        "substeps", "iterations", "coupling_residual"]


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def native(value):
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(type(value).__name__)


def histogram(value):
    keys, counts = np.unique(value, return_counts=True)
    return [{"value": float(k), "count": int(c)} for k, c in zip(keys, counts)]


def location(value, times):
    ix = np.unravel_index(np.argmax(np.abs(value)), value.shape)
    return {"time_s": float(times[ix[0]]), "indices": [int(x) for x in ix[1:]],
            "signed_value": float(value[ix]), "absolute_value": float(abs(value[ix]))}


def levels(volume, area, bed):
    thickness = volume / np.asarray(area)[None, :, None]
    z = bed + np.flip(np.cumsum(np.flip(thickness, axis=2), axis=2), axis=2)
    return np.concatenate((z, np.full((*z.shape[:2], 1), bed)), axis=2)


def thresholds(value, times, limits):
    envelope = np.max(abs(value), axis=tuple(range(1, value.ndim)))
    rows = []
    for limit in limits:
        found = np.flatnonzero(envelope > limit)
        row = {"threshold": limit, "first_exceedance": None}
        if len(found):
            i = int(found[0])
            row["first_exceedance"] = location(value[i:i + 1], times[i:i + 1])
        rows.append(row)
    return rows


def common(a, b):
    t, ia, ib = np.intersect1d(a["time_s"], b["time_s"], return_indices=True)
    assert len(t) > 1 and t[0] == 0 and t[-1] == 89424
    return t, ia, ib


def compare(a, b):
    t, ia, ib = common(a, b)
    result = {"common_samples": len(t), "common_interval_s": histogram(np.diff(t)),
              "method": "exact shared timestamps; no interpolation; final shortened interval retained"}
    for key in ["gate_face_velocity_ms", "gate_face_flow_m3s", "gate_levels_m", "basin_levels_m"]:
        d = a[key][ia] - b[key][ib]
        result[key] = {"rms": float(np.sqrt(np.mean(d * d))), "maximum": location(d, t)}
        if key in ("gate_face_velocity_ms", "gate_levels_m"):
            result[key]["first_threshold_exceedances"] = thresholds(
                d, t, [1e-6, 1e-4, 0.001, 0.01, 0.05, 0.1])
    # Native substeps are counts for an accepted coupling interval, not the
    # sum over rejected Picard guesses. Aggregate across exact common spans.
    ca = np.r_[0, np.cumsum(a["substeps"])]
    cb = np.r_[0, np.cumsum(b["substeps"])]
    result["native_substeps_per_common_interval"] = {
        "a": histogram(np.diff(ca[ia])), "b": histogram(np.diff(cb[ib])),
        "first_intervals": [{"start_s": float(t[i]), "end_s": float(t[i + 1]),
                             "a": int(ca[ia[i + 1]] - ca[ia[i]]),
                             "b": int(cb[ib[i + 1]] - cb[ib[i]])}
                            for i in range(min(4, len(t) - 1))]}
    return result


def alternation_run(values, times, min_change=0.001):
    change = np.diff(values)
    eligible = (abs(change[:-1]) >= min_change) & (abs(change[1:]) >= min_change)
    alternate = eligible & (change[:-1] * change[1:] < 0)
    best_start = best_length = start = length = 0
    for i, passed in enumerate(alternate):
        if passed:
            if length == 0:
                start = i
            length += 1
            if length > best_length:
                best_start, best_length = start, length
        else:
            length = 0
    return {"minimum_adjacent_change_ms": min_change,
            "consecutive_alternating_change_pairs": best_length,
            "start_s": float(times[best_start]) if best_length else None,
            "end_s": float(times[best_start + best_length + 1]) if best_length else None}


def oscillation_window(a, b, start, end):
    t, ia, ib = common(a, b)
    use = (t >= start) & (t <= end) & (np.remainder(t, 30) == 0)
    t, ia, ib = t[use], ia[use], ib[use]
    assert np.all(np.diff(t) == 30)
    d = a["gate_face_velocity_ms"][ia] - b["gate_face_velocity_ms"][ib]
    peak = np.unravel_index(np.argmax(abs(d)), d.shape)
    face, layer = map(int, peak[1:])
    err = d[:, face, layer]
    candidate = a["gate_face_velocity_ms"][ia, face, layer]
    reference = b["gate_face_velocity_ms"][ib, face, layer]
    full = {"start_s": start, "end_s": end, "samples": len(t),
            "selection": "fixed face/layer selected by maximum absolute velocity difference within this declared reporting window",
            "face": face, "layer": layer, "peak_difference": location(d, t),
            "adjacent_error_correlation": float(np.corrcoef(err[:-1], err[1:])[0, 1]),
            "error_sign_changes": int(np.sum(err[:-1] * err[1:] < 0)),
            "candidate_velocity_sign_changes": int(np.sum(candidate[:-1] * candidate[1:] < 0)),
            "reference_velocity_sign_changes": int(np.sum(reference[:-1] * reference[1:] < 0)),
            "longest_alternating_velocity_change_run": alternation_run(candidate, t),
            "series": {"time_s": t, "candidate_ms": candidate, "reference_ms": reference,
                       "difference_ms": err}}
    return full


def snapshot(a, b, time):
    t, ia, ib = common(a, b)
    k = int(np.flatnonzero(t == time)[0])
    i, j = int(ia[k]), int(ib[k])
    u, v = a["gate_face_velocity_ms"][i], b["gate_face_velocity_ms"][j]
    d = u - v
    spatial = []
    for layer in range(d.shape[1]):
        col = d[:, layer]
        substantial = (abs(col[:-1]) > 0.001) & (abs(col[1:]) > 0.001)
        spatial.append({"layer": layer,
                        "adjacent_face_error_correlation": float(np.corrcoef(col[:-1], col[1:])[0, 1]),
                        "adjacent_faces_opposite_error_above_001ms": int(np.sum(substantial & (col[:-1] * col[1:] < 0)))})
    return {"time_s": time, "candidate_face_velocity_ms": u, "reference_face_velocity_ms": v,
            "candidate_gate_levels_m": a["gate_levels_m"][i],
            "reference_gate_levels_m": b["gate_levels_m"][j],
            "candidate_basin_levels_m": a["basin_levels_m"][i],
            "reference_basin_levels_m": b["basin_levels_m"][j],
            "maximum_velocity_difference": location(d[None], np.array([time])),
            "maximum_gate_level_difference": location((a["gate_levels_m"][i] - b["gate_levels_m"][j])[None], np.array([time])),
            "spatial_error_structure": spatial,
            "candidate_preceding_substeps": int(a["substeps"][i - 1]),
            "reference_preceding_substeps": int(b["substeps"][j - 1]),
            "preceding_counts_caveat": "These individual preceding intervals have different durations; aggregated common-span counts appear in comparisons."}


def analyze(inputs, manifest_path):
    manifest = json.loads(manifest_path.read_bytes())
    retained = {m["path"]: m for group in manifest["groups"] for m in group["members"]}
    sources, runs, summaries = [], {}, {}
    for label, tag, dt in RUNS:
        name = f"tide_dx125-l4-dt{dt}"
        path = inputs / f"harness-{tag}/returned/results" / name
        for filename in ["witness.npz", "declaration.json", "results.json"]:
            member = f"matrix-{tag}/results/{name}/{filename}"
            p = path / filename
            h = digest(p)
            assert h == retained[member]["sha256"] and p.stat().st_size == retained[member]["bytes"], member
            sources.append({"path": f"harness-{tag}/returned/results/{name}/{filename}",
                            "retained_member": member, "bytes": p.stat().st_size, "sha256": h})
        declaration = json.loads((path / "declaration.json").read_bytes())
        result = json.loads((path / "results.json").read_bytes())
        assert result["status"] == "completed"
        with np.load(path / "witness.npz") as z:
            d = {key: z[key] for key in KEYS}  # materialize each required array once
        assert all(np.isfinite(value).all() for value in d.values())
        assert np.all(np.diff(d["time_s"]) > 0) and d["time_s"][-1] == declaration["duration_s"]
        assert len(d["substeps"]) + 1 == len(d["time_s"])
        assert np.array_equal(d["substeps"], [v["substeps"] for v in result["accepted"]])
        assert np.array_equal(d["iterations"], [v["iterations"] for v in result["accepted"]])
        lengths = np.asarray(declaration["cell_lengths_m"])
        assert np.all(lengths == 125) and declaration["geometry"]["width_m"] == 500
        d["gate_levels_m"] = levels(d["gate_volume_m3"], lengths * 500, -40)
        d["basin_levels_m"] = levels(d["basin_volume_m3"], declaration["basin_area_m2"], -40)
        assert np.allclose(-np.diff(d["gate_levels_m"], axis=2) * (lengths * 500)[None, :, None],
                           d["gate_volume_m3"], rtol=1e-13, atol=1e-6)
        runs[label] = d
        regular = np.remainder(d["time_s"], float(dt)) == 0
        uniform60 = np.remainder(d["time_s"], 60) == 0
        summaries[label] = {"matrix": tag, "case_id": name, "dt_s": float(dt),
                            "courant": declaration["laws"]["courant"],
                            "own_samples": len(d["time_s"]),
                            "velocity_peak_all_retained_endpoints": location(d["gate_face_velocity_ms"], d["time_s"]),
                            "velocity_peak_regular_own_cadence": location(d["gate_face_velocity_ms"][regular], d["time_s"][regular]),
                            "velocity_peak_common_regular_60s_grid": location(d["gate_face_velocity_ms"][uniform60], d["time_s"][uniform60]),
                            "native_substeps_per_accepted_interval": histogram(d["substeps"]),
                            "iteration_count": histogram(d["iterations"]),
                            "final_interval_s": float(np.diff(d["time_s"])[-1]),
                            "final_native_substeps": int(d["substeps"][-1]),
                            "minimum_gate_layer_thickness_m": float(np.min(-np.diff(d["gate_levels_m"], axis=2))),
                            "max_absolute_salinity_deviation_from_30": float(np.max(abs(d["gate_salt_psum3"] / d["gate_volume_m3"] - 30))),
                            "max_coupling_residual": d["coupling_residual"].max(axis=0)}
    pairs = [("c30", "f7.5"), ("c30", "f15"), ("c30", "g30"),
             ("c60", "f7.5"), ("f15", "f7.5"), ("g30", "g15")]
    a, b = runs["c30"], runs["f7.5"]
    return {"classification": "post hoc hydraulic diagnostics of exposed synthetic runs; no new simulation or causal/observational skill claim",
            "source_sha256": digest(Path(__file__)), "frozen_manifest_sha256": digest(manifest_path),
            "sources": sources, "runs": summaries,
            "comparisons": {left + "_minus_" + right: compare(runs[left], runs[right]) for left, right in pairs},
            "oscillation_windows_c30_minus_f7p5": [oscillation_window(a, b, 7200, 9000),
                                                   oscillation_window(a, b, 87600, 89400)],
            "snapshots_c30_minus_f7p5": [snapshot(a, b, t) for t in [30, 3990, 5130, 7110, 8370, 8910, 89400, 89424]],
            "limits": ["All velocities are accepted coupling-endpoint snapshots, not native substep maxima.",
                       "A native substep count cannot reveal substep durations or phase; equal counts need not imply identical forcing or state trajectories.",
                       "First numerical difference is expected between different timesteps; all stated thresholds are descriptive, not physical instability criteria.",
                       "The final shortened interval is retained separately; regular-grid and full endpoint maxima are different supports.",
                       "Alternation at a fixed face/layer and spatial structure do not prove a particular CFL, interface, pressure, friction, or advection mechanism.",
                       "Interfaces are reconstructed exactly for the declared rectangular cells/finite columns only; no general bathymetric inversion is used.",
                       "No internal wave, momentum, or energy budget is reconstructed from these witnesses."]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("receipt.json"))
    args = parser.parse_args()
    receipt = analyze(args.inputs, args.manifest)
    raw = json.dumps(receipt, default=native, allow_nan=False, indent=2) + "\n"
    with args.output.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(raw)
    print(json.dumps({"status": "pass", "verified_sources": len(receipt["sources"]),
                      "cases": len(receipt["runs"]), "comparisons": len(receipt["comparisons"]),
                      "receipt_bytes": len(raw.encode()), "receipt_sha256": sha_bytes(raw.encode())}))


def sha_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


if __name__ == "__main__":
    main()
