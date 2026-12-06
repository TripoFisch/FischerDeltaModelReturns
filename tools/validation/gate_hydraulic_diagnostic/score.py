"""Independent trace identities and fixed common-support hydraulic comparisons."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np

G = 9.81


def maxabs(x):
    return float(np.max(np.abs(x), initial=0.0))


def levels(volume, lengths, width=500., bed=-40.):
    thickness = volume / np.asarray(lengths)[None, :, None] / width
    surface = bed + thickness.sum(axis=2)
    return np.concatenate((surface[:, :, None], surface[:, :, None] - np.cumsum(thickness, axis=2)), axis=2)


def wave_cycle(h, nc=32, dx=125., depth=40.):
    """Frozen homogeneous linear Dirichlet C-grid, no friction/advection.

    This is a model of the native pressure kick/continuity update, not the
    finite-column iteration or a linearization about every nonlinear state.
    """
    gradient = np.zeros((nc + 1, nc))
    gradient[0, 0] = 2 / dx
    gradient[-1, -1] = -2 / dx
    for f in range(1, nc):
        gradient[f, f - 1], gradient[f, f] = -1 / dx, 1 / dx
    divergence = np.zeros((nc, nc + 1))
    for c in range(nc):
        divergence[c, c], divergence[c, c + 1] = depth / dx, -depth / dx
    omega2 = np.linalg.eigvalsh(G * divergence @ gradient)
    values = []
    for mode, w2 in enumerate(omega2):
        cycle = np.eye(2)
        for step in h:
            cycle = np.array([[1 - step * step * w2, step], [-step * w2, 1.]]) @ cycle
        radius = float(np.max(np.abs(np.linalg.eigvals(cycle))))
        values.append({"mode": mode + 1, "omega_rads": float(np.sqrt(max(w2, 0))),
                       "spectral_radius": radius, "growth_per_s": float(np.log(radius) / np.sum(h))})
    return {"maximum": max(values, key=lambda v: v["spectral_radius"]), "all_modes": values}


def trace_audit(folder):
    dec = json.loads((folder / "declaration.json").read_text())
    witness = np.load(folder / "witness.npz")
    trace = np.load(folder / "native-trace.npz")
    rows, exchange = trace["rows"], trace["exchange_index"]
    nc, layers = len(dec["cell_lengths_m"]), dec["layers"]
    nf = nc + 1
    assert rows.shape[1] == 5 + nf * layers * 9 + 2 * nc * layers + (nc + 2) * (layers + 1)
    assert np.isfinite(rows).all()
    assert np.all(rows[:, 1] > 0) and np.all(rows[:, 1] <= rows[:, 3] * (1 + 1e-14))
    start = 5
    face = rows[:, start:start + nf * layers * 9].reshape(-1, nf, layers, 9)
    start += nf * layers * 9
    old_area = rows[:, start:start + nc * layers].reshape(-1, nc, layers)
    start += nc * layers
    new_area = rows[:, start:start + nc * layers].reshape(-1, nc, layers)
    start += nc * layers
    z = rows[:, start:start + nc * (layers + 1)].reshape(-1, nc, layers + 1)
    start += nc * (layers + 1)
    pz = rows[:, start:].reshape(-1, 2, layers + 1)
    h = rows[:, 1, None, None]
    old_u, pressure, advection, diagonal, lower, upper, new_u, requested_q, accepted_q = np.moveaxis(face, -1, 0)
    lhs = diagonal * new_u
    lhs[:, :, 1:] -= lower[:, :, 1:] * new_u[:, :, :-1]
    lhs[:, :, :-1] -= upper[:, :, :-1] * new_u[:, :, 1:]
    momentum_residual = lhs - old_u - h * (pressure - advection)
    dx = np.asarray(dec["cell_lengths_m"])
    area_expected = old_area + h * (accepted_q[:, :-1] - accepted_q[:, 1:]) / dx[None, :, None]
    surface = np.column_stack((pz[:, 0, 0], z[:, :, 0], pz[:, 1, 0]))
    distances = np.r_[dx[0] / 2, (dx[:-1] + dx[1:]) / 2, dx[-1] / 2]
    homogeneous_pressure = -G * np.diff(surface, axis=1) / distances[None, :]
    face_area = np.concatenate((np.diff(pz[:, :1], axis=2) * -500., old_area,
                                np.diff(pz[:, 1:], axis=2) * -500.), axis=1)
    requested_expected = new_u * (face_area[:, :-1] + face_area[:, 1:]) / 2
    step_reports = []
    cycle_reports = []
    for index in np.unique(exchange):
        selected = rows[exchange == index]
        duration = witness["time_s"][index + 1] - witness["time_s"][index]
        error = maxabs(np.r_[selected[0, 0], np.diff(selected[:, 0]) - selected[:-1, 1],
                            selected[-1, 0] + selected[-1, 1] - duration])
        step_reports.append({"start_s": float(witness["time_s"][index]), "steps": len(selected),
                             "first_h": float(selected[0, 1]), "last_h": float(selected[-1, 1]),
                             "min_h": float(selected[:, 1].min()), "max_h": float(selected[:, 1].max()),
                             "clock_error_s": error})
        if witness["time_s"][index] in (0., 3990., 7110., 11700., 89400.):
            cycle_reports.append({"start_s": float(witness["time_s"][index]),
                                  "h": selected[:, 1].tolist(), "linear_dirichlet": wave_cycle(selected[:, 1])})
    ports = witness["port_amounts"]
    gv = witness["gate_volume_m3"].sum(axis=(1, 2))
    gs = witness["gate_salt_psum3"].sum(axis=(1, 2))
    gd = witness["gate_dye_kg"].sum(axis=(1, 2))
    native_inventory = np.column_stack((gv, gs, gd))
    budget = np.diff(native_inventory, axis=0) - (ports[:, :, :, ::2] - ports[:, :, :, 1::2]).sum(axis=(1, 2))
    result = {"native_steps_traced": len(rows), "momentum_equation_max_residual_ms": maxabs(momentum_residual),
              "water_equation_max_residual_m2": maxabs(new_area - area_expected),
              "homogeneous_pressure_max_residual_ms2": maxabs(pressure - homogeneous_pressure[:, :, None]),
              "requested_flow_max_residual_m3s": maxabs(requested_q - requested_expected),
              "water_limited_face_layers": int(np.count_nonzero(requested_q != accepted_q)),
              "native_budget_max_abs_V_S_D": np.max(np.abs(budget), axis=0).tolist(),
              "clock_max_abs_s": max(r["clock_error_s"] for r in step_reports),
              "steps": step_reports, "wave_cycle_diagnostics": cycle_reports}
    if not dec["diagnostic"]["id"].startswith("replay"):
        total = native_inventory + np.column_stack([witness[k].sum(axis=(1, 2)) for k in
                       ("basin_volume_m3", "basin_salt_psum3", "basin_dye_kg")])
        global_residual = np.diff(total, axis=0) - witness["external_amounts"].sum(axis=(1, 2))
        result["global_budget_max_abs_V_S_D"] = np.max(np.abs(global_residual), axis=0).tolist()
    return result


def compare(folder, fine):
    a = np.load(folder / "witness.npz")
    declaration = json.loads((folder / "declaration.json").read_text())
    shared, ia, ib = np.intersect1d(a["time_s"], fine["time_s"], return_indices=True)
    take = shared <= 12000
    shared, ia, ib = shared[take], ia[take], ib[take]
    # Every case is scored on exactly the same 60s comparison grid, including t=0.
    take = shared % 60 == 0
    shared, ia, ib = shared[take], ia[take], ib[take]
    assert np.array_equal(shared, np.arange(0, 12000 + 1, 60))
    dz = levels(a["gate_volume_m3"][ia], declaration["cell_lengths_m"]) - levels(
        fine["gate_volume_m3"][ib], declaration["cell_lengths_m"])
    du = a["gate_face_velocity_ms"][ia] - fine["gate_face_velocity_ms"][ib]
    report = {"common_samples": len(shared), "support": "0..12000 inclusive every60s, exact timestamps",
              "velocity_rms_ms": float(np.sqrt(np.mean(du ** 2))), "velocity_max_ms": maxabs(du),
              "surface_rms_m": float(np.sqrt(np.mean(dz[:, :, 0] ** 2))), "surface_max_m": maxabs(dz[:, :, 0]),
              "interface_rms_m": float(np.sqrt(np.mean(dz[:, :, 1:-1] ** 2))), "interface_max_m": maxabs(dz[:, :, 1:-1])}
    report["time_series"] = [{"time_s": float(t), "velocity_rms_ms": float(np.sqrt(np.mean(u*u))),
                               "surface_rms_m": float(np.sqrt(np.mean(z[:, 0]**2))),
                               "interface_rms_m": float(np.sqrt(np.mean(z[:, 1:-1]**2))),
                               "adjacent_velocity_error_correlation": float(np.corrcoef(u[:-1].ravel(), u[1:].ravel())[0, 1]) if maxabs(u) else 0.}
                              for t, u, z in zip(shared, du, dz)]
    return report


def isolated_score(path):
    data = np.genfromtxt(path, delimiter=",", names=True)
    thickness = data["area0_m2"].reshape(2001, 32) / 500. - 20.
    initial = np.fft.fft(thickness[0])
    theta = 2 * np.pi * np.fft.fftfreq(32)
    count = np.arange(2001)[:, None]
    courant = 0.12 * 2 / 125
    discrete = np.fft.ifft(initial[None, :] * (1 - 1j * courant * np.sin(theta))[None, :] ** count).real
    continuum = np.fft.ifft(initial[None, :] * np.exp(-1j * courant * theta[None, :] * count)).real
    ratio = np.linalg.norm(thickness[-1]) / np.linalg.norm(thickness[0])
    expected_ratio = (1 + courant**2) ** 1000
    return {"classification": "actual water kernel with prescribed uniform carrier; no momentum evolution",
            "courant": courant, "fourier_mode": 8, "actual_amplitude_ratio": float(ratio),
            "discrete_amplitude_ratio": float(expected_ratio), "continuum_amplitude_ratio": 1.,
            "discrete_max_thickness_error_m": maxabs(thickness - discrete),
            "continuum_max_thickness_error_m": maxabs(thickness - continuum),
            "total_depth_error_m": maxabs((data["area0_m2"] + data["area1_m2"]) / 500. - 40.),
            "layer_volume_error_m3": maxabs(np.sum(data["area0_m2"].reshape(2001, 32), axis=1) * 125 - 40000000.)}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("results", type=Path)
    p.add_argument("fine", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--isolated", type=Path)
    args = p.parse_args()
    fine = np.load(args.fine)
    result = {"classification": "synthetic numerical diagnosis; fine run is a model reference, not truth",
              "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "cases": {}}
    for folder in sorted(args.results.iterdir()):
        if not (folder / "witness.npz").is_file():
            continue
        result["cases"][folder.name] = {"trace": trace_audit(folder), "common_time_comparison": compare(folder, fine)}
    if args.isolated:
        result["isolated"] = isolated_score(args.isolated)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
