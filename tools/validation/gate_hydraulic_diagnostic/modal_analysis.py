"""Fixed pre-replay gravity-mode projection; reference is numerical, not truth."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from score import levels

# The full common support is retained; these adjacent fixed windows are not
# selected after seeing any new native trace or changed-schedule outcome.
WINDOWS = [(0, 1200), (1200, 3600), (3600, 6000), (6000, 8400), (8400, 12000)]


def modes(nc=32, dx=125., depth=40.):
    gradient = np.zeros((nc + 1, nc))
    gradient[0, 0], gradient[-1, -1] = 2 / dx, -2 / dx
    divergence = np.zeros((nc, nc + 1))
    for c in range(nc):
        divergence[c, c], divergence[c, c+1] = depth / dx, -depth / dx
        if c:
            gradient[c, c-1], gradient[c, c] = -1 / dx, 1 / dx
    omega2, vectors = np.linalg.eigh(9.81 * divergence @ gradient)
    return np.sqrt(omega2), vectors, divergence


def main():
    p = argparse.ArgumentParser()
    p.add_argument("results", type=Path)
    p.add_argument("fine", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    ref = np.load(args.fine)
    omega, vectors, divergence = modes()
    result = {"classification": "post hoc exposed baseline, prospectively fixed new comparisons; numerical reference only",
              "assumptions": "homogeneous depth40, fixed Dirichlet linear gravity modes, equal layer-weighted face velocity; no finite-column/advection/friction Jacobian claim",
              "predicted_mode": 27, "fixed_windows_s": WINDOWS,
              "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "cases": {}}
    for folder in sorted(args.results.iterdir()):
        if not (folder / "witness.npz").is_file():
            continue
        a = np.load(folder / "witness.npz")
        t, ia, ib = np.intersect1d(a["time_s"], ref["time_s"], return_indices=True)
        take = (t <= 12000) & (t % 60 == 0)
        t, ia, ib = t[take], ia[take], ib[take]
        assert np.array_equal(t, np.arange(0, 12001, 60))
        deta = levels(a["gate_volume_m3"][ia], [125.] * 32)[:, :, 0] - levels(ref["gate_volume_m3"][ib], [125.] * 32)[:, :, 0]
        du = np.mean(a["gate_face_velocity_ms"][ia] - ref["gate_face_velocity_ms"][ib], axis=2)
        eta_modes = deta @ vectors
        eta_dot_modes = du @ divergence.T @ vectors
        amplitude = np.sqrt(eta_modes**2 + (eta_dot_modes / omega[None, :])**2)
        windows = []
        for start, end in WINDOWS:
            i, j = np.flatnonzero(t == start)[0], np.flatnonzero(t == end)[0]
            ratio = np.divide(amplitude[j], amplitude[i], out=np.full(32, np.nan), where=amplitude[i] > 0)
            growth = np.log(ratio) / (end - start)
            windows.append({"start_s": start, "end_s": end,
                "mode27_start_amplitude_m": float(amplitude[i, 26]), "mode27_end_amplitude_m": float(amplitude[j, 26]),
                "mode27_log_growth_per_s": float(growth[26]) if np.isfinite(growth[26]) else None,
                "all_mode_log_growth_per_s": [float(x) if np.isfinite(x) else None for x in growth]})
        result["cases"][folder.name] = {"windows": windows,
            "time_series": [{"time_s": float(when), "amplitude_by_mode_m": row.tolist(), "largest_mode": int(row.argmax()) + 1}
                            for when, row in zip(t, amplitude)]}
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
