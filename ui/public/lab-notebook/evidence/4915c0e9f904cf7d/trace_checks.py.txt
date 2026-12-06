"""Extra read-only identity gates; frozen before reading coupled outcomes."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np


def audit(folder):
    dec = json.loads((folder / "declaration.json").read_text())
    state = np.load(folder / "witness.npz")
    trace = np.load(folder / "native-trace.npz")
    rows, exchanges = trace["rows"], trace["exchange_index"]
    n, nc = dec["layers"], len(dec["cell_lengths_m"])
    nf = nc + 1
    face = rows[:, 5:5+nf*n*9].reshape(-1, nf, n, 9)
    offset = 5+nf*n*9
    old = rows[:, offset:offset+nc*n].reshape(-1, nc, n)
    offset += nc*n
    new = rows[:, offset:offset+nc*n].reshape(-1, nc, n)
    offset += nc*n
    z = rows[:, offset:offset+nc*(n+1)].reshape(-1, nc, n+1)
    depth = z[:, :, 0] - z[:, :, -1]
    depthface = np.column_stack((depth[:, 0], np.maximum(depth[:, :-1], depth[:, 1:]), depth[:, -1]))
    dx = np.array(dec["cell_lengths_m"])
    face_dx = np.r_[dx[0]/2, (dx[:-1]+dx[1:])/2, dx[-1]/2]
    cap = dec["laws"]["courant"] * face_dx / (np.sqrt(9.81*depthface) + np.max(np.abs(face[:, :, :, 0]), axis=2))
    actual_min = cap.min(axis=1)
    cap_error = float(np.max(np.abs(actual_min - rows[:, 3])))
    limiters = np.argmin(cap, axis=1)
    # Tied faces are permitted; the producer's selected face must realize min.
    selected = cap[np.arange(len(cap)), rows[:, 4].astype(int)]
    result = {"cfl_limit_max_error_s": cap_error, "limiting_face_realizes_min": bool(np.array_equal(selected, actual_min)),
              "accepted_h_below_independent_CFL": bool(np.all(rows[:, 1] <= actual_min * (1+1e-14))),
              "port_water_gross_max_error_m3": 0., "continuity_between_native_steps_exact": True,
              "endpoint_area_max_error_m2": 0., "last_velocity_and_flow_exact": True,
              "recorded_limiting_faces": np.unique(limiters).tolist()}
    for index in np.unique(exchanges):
        ii = np.flatnonzero(exchanges == index)
        q0, q1 = face[ii, 0, :, 8], face[ii, -1, :, 8]
        inward = np.stack((q0, -q1), axis=1) * rows[ii, 1, None, None]
        gross = np.stack((inward.clip(min=0).sum(axis=0), (-inward).clip(min=0).sum(axis=0)), axis=-1)
        result["port_water_gross_max_error_m3"] = max(result["port_water_gross_max_error_m3"], float(np.max(np.abs(gross-state["port_amounts"][index, :, :, :2]))))
        result["continuity_between_native_steps_exact"] &= bool(np.array_equal(new[ii[:-1]], old[ii[1:]]))
        for trace_state, endpoint in ((old[ii[0]], index), (new[ii[-1]], index+1)):
            expected = state["gate_volume_m3"][endpoint] / dx[:, None]
            result["endpoint_area_max_error_m2"] = max(result["endpoint_area_max_error_m2"], float(np.max(np.abs(trace_state-expected))))
        result["last_velocity_and_flow_exact"] &= bool(np.array_equal(face[ii[-1], :, :, 6], state["gate_face_velocity_ms"][index+1]))
        result["last_velocity_and_flow_exact"] &= bool(np.array_equal(face[ii[-1], :, :, 8], state["gate_face_flow_m3s"][index+1]))
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("results", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    result = {"source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "cases": {}}
    for folder in sorted(args.results.iterdir()):
        if (folder / "witness.npz").is_file():
            result["cases"][folder.name] = audit(folder)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False)+"\n")
