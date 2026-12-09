#!/usr/bin/env python3
"""Experiment E1 (#279 & #261):
  1A. Compiled Rust Kernel (step_prescribed_carrier) Moving-Water & Open-Port Reversal Matrix
      at dispersion = 0.0 and 8.0 m (DonorCell vs LimitedLinearMinmod vs PortSplitMinmod).
  1B. All 47 Coupled Stratified Gate Scenarios (plan-coupled.json) across 3 schemes x 3 dispersions
      (0.0, 8.0, 25.0 m) using independent audit.py checks (zero relaxed gates).
  1C. 2-Lane North/South Golden Gate Transverse Richardson-Damped Confluence Flume (32 runs):
      1-lane well-mixed vs 2-lane unbraked (Ri=0) vs 2-lane Richardson-damped vs +lock-exchange tilt.
  1D. Dynamic 50-km Manaus Rio Negro vs Solimoes 2-Lane Confluence Flume (6 runs).
"""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import copy
import csv
import importlib.util
import json
import math
import os
from pathlib import Path
import shutil
import sys
import time
import numpy as np

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

BASE_REPO = Path("/srv/fdmr-compute/fdmr")
PRIOR = BASE_REPO / "tools/validation/gate_coupling_prototype"
E1_ROOT = Path("/srv/fdmr-compute/research/exp-e1-coupled-lanes-20261208")
WHEEL_BASE = E1_ROOT / "wheel_baseline"
WHEEL_CAND = E1_ROOT / "wheel_candidate"
if str(PRIOR) not in sys.path:
    sys.path.append(str(PRIOR))

NAMES = (
    "reconstructed",
    "zero_slope",
    "no_outflow",
    "dispersion_fallback",
    "port_fallback",
    "topology_fallback",
    "junction_buffer_fallback",
    "dry_fallback",
    "donor_budget_fallback",
    "invalid_partition_fallback",
)


def init_worker(wheel_dir: str) -> None:
    if sys.path[0] != wheel_dir:
        sys.path.insert(0, wheel_dir)
    if str(PRIOR) not in sys.path:
        sys.path.append(str(PRIOR))
    import fdmr_py  # noqa: F401


def load_mod(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------------------
# Suite 1A: Compiled Rust Kernel Moving-Water & Open-Port Reversal Benchmark
# ---------------------------------------------------------------------------
def run_1a_rust_case(spec: dict) -> dict:
    import fdmr_py

    family = spec["family"]
    n = spec["n"]
    grid_kind = spec["grid"]
    disp_len = spec["disp_len"]
    scheme = spec["scheme"]

    L = 4000.0
    if grid_kind == "uniform":
        edges = np.linspace(0.0, L, n + 1)
    else:
        s = np.linspace(0.0, 1.0, n + 1)
        edges = L * (0.7 * s + 0.3 * s * s)
    dx = np.diff(edges)
    xc = 0.5 * (edges[:-1] + edges[1:])

    depth = 10.0
    width = 60.0  # A0 = 600 m^2
    A0 = depth * width
    cells = [([-depth, 10.0], [width, width], [width, width + 2 * (depth + 10.0)], float(d)) for d in dx]
    faces = [(-1, 0, float(dx[0]) * 0.5, 90.0, -1, 1)]
    for i in range(1, n):
        faces.append((i - 1, i, 0.5 * float(dx[i - 1] + dx[i]), 90.0, i - 1, i + 1))
    faces.append((n - 1, -2, float(dx[-1]) * 0.5, 90.0, n - 1, -1))

    block = fdmr_py.Layered(
        cells, faces, 2, layers=1, manning=0.0, interfacial=0.0,
        entrainment=0.0, exchange=0.0, instability_exchange=0.0,
        dispersion=float(disp_len), temperature=10.0, courant=0.7
    )
    block.set_transport_scheme(scheme)

    gp = np.array([-0.8611363116, -0.3399810436, 0.3399810436, 0.8611363116])
    gw = np.array([0.3478548451, 0.6521451549, 0.6521451549, 0.3478548451])

    if family == "moving_water":
        T = 1600.0
        omega = 2.0 * math.pi / T
        lam0 = 0.25 * omega
        dt = float(spec["dt"])
        steps = int(round(T / dt))
        dt = T / steps

        def c0_fn(xi):
            return 1.0 + 9.0 * np.exp(-((xi - 1800.0) / 320.0) ** 2)

        def exact_avg(theta):
            pts = xc[:, None] + 0.5 * dx[:, None] * gp[None, :]
            vals = c0_fn(pts * math.exp(-theta))
            return 0.5 * np.sum(vals * gw[None, :], axis=1)

        c_init = exact_avg(0.0)
        block.set_still(0.0, [], [30.0])
        block.set_tracer([[float(v)] for v in c_init])
        init_dye = float(np.sum(block.tracer_mass()))
        net_port_dye = 0.0
        min_c = float(np.min(c_init))
        max_c = float(np.max(c_init))

        for k in range(steps):
            theta_n = (lam0 / omega) * math.sin(omega * k * dt)
            theta_np1 = (lam0 / omega) * math.sin(omega * (k + 1) * dt)
            theta_mid = 0.5 * (theta_n + theta_np1)
            a_n = A0 * math.exp(-theta_n)
            a_np1 = A0 * math.exp(-theta_np1)
            q_faces = [[-float(e) * (a_np1 - a_n) / dt] for e in edges]
            a_mid = 0.5 * (a_n + a_np1)
            z_b = a_mid / width - depth
            c_left = float(c0_fn(edges[0] * math.exp(-theta_mid)))
            c_right = float(c0_fn(edges[-1] * math.exp(-theta_mid)))
            bounds = [("level", float(z_b), [], [30.0]), ("level", float(z_b), [], [30.0])]
            _, _, ports, _ = block.step_prescribed_carrier(dt, q_faces, bounds, [[c_left], [c_right]])
            net_port_dye += (ports[0][4] - ports[0][5]) + (ports[1][4] - ports[1][5])
            c_now = np.array([row[0] for row in block.tracer()])
            min_c = min(min_c, float(np.min(c_now)))
            max_c = max(max_c, float(np.max(c_now)))

        c_final = np.array([row[0] for row in block.tracer()])
        c_exact = exact_avg(0.0)
        l2_err = float(np.sqrt(np.sum(dx * (c_final - c_exact) ** 2) / L))
        peak_ret = float((np.max(c_final) - 1.0) / (np.max(c_exact) - 1.0))
        final_dye = float(np.sum(block.tracer_mass()))
        closure_err = abs(final_dye - (init_dye + net_port_dye))
        audit = block.transport_audit()["dye"]
        return {
            **spec,
            "l2_error": l2_err,
            "peak_retention": peak_ret,
            "mass_closure_error": closure_err,
            "min_c": min_c,
            "max_c": max_c,
            "reconstructed": audit["reconstructed"],
            "dispersion_fallback": audit["dispersion_fallback"],
            "port_fallback": audit["port_fallback"],
        }
    else:
        u0 = 1.2
        T = 2400.0
        dt = float(spec["dt"])
        steps = int(round(T / dt))
        dt = T / steps
        omega = 2.0 * math.pi / T

        def c_exact_fn(x, shift):
            xi = x - shift
            plume = 25.0 * np.exp(-((xi - 3100.0) / 280.0) ** 2)
            front = 5.0 * 0.5 * (1.0 + np.tanh((3400.0 - xi) / 140.0))
            return 2.0 + plume + front

        def cell_avg(shift):
            pts = xc[:, None] + 0.5 * dx[:, None] * gp[None, :]
            return 0.5 * np.sum(c_exact_fn(pts, shift) * gw[None, :], axis=1)

        c_init = cell_avg(0.0)
        block.set_still(0.0, [], [30.0])
        block.set_tracer([[float(v)] for v in c_init])
        init_dye = float(np.sum(block.tracer_mass()))
        net_port_dye = 0.0
        min_c = float(np.min(c_init))
        max_c = float(np.max(c_init))

        for k in range(steps):
            s0 = (u0 / omega) * (1.0 - math.cos(omega * k * dt))
            s1 = (u0 / omega) * (1.0 - math.cos(omega * (k + 1) * dt))
            s_mid = 0.5 * (s0 + s1)
            u_bar = (s1 - s0) / dt
            q_faces = [[A0 * u_bar] for _ in range(n + 1)]
            c_left = float(c_exact_fn(0.0, s_mid))
            c_right = float(c_exact_fn(L, s_mid))
            bounds = [("level", 0.0, [], [30.0]), ("level", 0.0, [], [30.0])]
            _, _, ports, _ = block.step_prescribed_carrier(dt, q_faces, bounds, [[c_left], [c_right]])
            net_port_dye += (ports[0][4] - ports[0][5]) + (ports[1][4] - ports[1][5])
            c_now = np.array([row[0] for row in block.tracer()])
            min_c = min(min_c, float(np.min(c_now)))
            max_c = max(max_c, float(np.max(c_now)))

        c_final = np.array([row[0] for row in block.tracer()])
        c_exact = cell_avg(0.0)
        port_zone = xc >= 0.75 * L
        int_zone = ~port_zone
        l2_all = float(np.sqrt(np.sum(dx * (c_final - c_exact) ** 2) / L))
        l2_port = float(np.sqrt(np.sum(dx[port_zone] * (c_final[port_zone] - c_exact[port_zone]) ** 2) / np.sum(dx[port_zone])))
        l2_int = float(np.sqrt(np.sum(dx[int_zone] * (c_final[int_zone] - c_exact[int_zone]) ** 2) / np.sum(dx[int_zone])))
        final_dye = float(np.sum(block.tracer_mass()))
        closure_err = abs(final_dye - (init_dye + net_port_dye))
        audit = block.transport_audit()["dye"]
        return {
            **spec,
            "l2_error_all": l2_all,
            "l2_error_port_zone": l2_port,
            "l2_error_interior": l2_int,
            "peak_retention": float(np.max(c_final) / np.max(c_exact)),
            "mass_closure_error": closure_err,
            "min_c": min_c,
            "max_c": max_c,
            "reconstructed": audit["reconstructed"],
            "dispersion_fallback": audit["dispersion_fallback"],
            "port_fallback": audit["port_fallback"],
        }


# ---------------------------------------------------------------------------
# Suite 1B: All 47 Coupled Stratified Gate Scenarios (dispersion = 0, 8, 25 m)
# ---------------------------------------------------------------------------
def build_47_declarations() -> list[tuple[str, dict, bool]]:
    run_mod = load_mod(PRIOR / "run.py", "gate_proto_run")
    groups = {
        "primary": "plan.json",
        "refinement": "plan-refinement.json",
        "fine_grid": "plan-fine-grid.json",
        "fine_cfl": "plan-fine-cfl.json",
    }
    out = []
    for grp, fname in groups.items():
        plan = json.loads((PRIOR / fname).read_text())
        for case in run_mod.declarations(plan):
            out.append((grp, case, False))
            if case["family"] == "density_exchange":
                zero = copy.deepcopy(case)
                zero.update(id=case["id"] + "-zero-dye", release_kg=0.0, constant_tracer_kgm3=0.0)
                out.append((grp, zero, True))
    assert len(out) == 47
    return out


def run_1b_coupled_case(task: tuple) -> dict:
    disp_m, scheme, grp, case, zero_dye = task
    coupling = load_mod(PRIOR / "coupling.py", "coupling")
    run_mod = load_mod(PRIOR / "run.py", "unchanged_gate_run")
    auditor = load_mod(PRIOR / "audit.py", "gate_audit")

    c_mod = copy.deepcopy(case)
    c_mod["laws"] = dict(c_mod["laws"])
    c_mod["laws"]["dispersion"] = float(disp_m)

    dest = E1_ROOT / "coupled_47" / f"disp_{int(disp_m)}m" / scheme / grp / c_mod["id"]
    if dest.exists():
        shutil.rmtree(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)

    original_make, original_step = run_mod.make, coupling.CoupledColumns.step
    primary, rows = [], []

    def make_wrapped(c_in):
        model = original_make(c_in)
        if scheme != "DonorCell":
            model.block.set_transport_scheme(scheme)
            assert model.block.transport_scheme() == scheme
        primary[:] = [model]
        return model

    def step_wrapped(model, *a, **kw):
        start = model.time_s
        report = original_step(model, *a, **kw)
        if primary and model is primary[0]:
            avail = hasattr(model.block, "transport_audit")
            row = dict(
                step=len(rows),
                start_s=start,
                end_s=model.time_s,
                substeps=report["substeps"],
                iterations=report["iterations"],
                native_audit_available=int(avail),
            )
            audit = model.block.transport_audit() if avail else {}
            for scalar in ("salt", "dye"):
                for nm in NAMES:
                    row[f"{scalar}_{nm}"] = audit[scalar][nm] if avail else ""
            rows.append(row)
        return report

    run_mod.make = make_wrapped
    coupling.CoupledColumns.step = step_wrapped

    t0 = time.perf_counter()
    res = run_mod.run_case(c_mod, dest)
    wall_s = time.perf_counter() - t0

    audit_csv = dest / "transport-audit.csv"
    fields = ["step", "start_s", "end_s", "substeps", "iterations", "native_audit_available"]
    fields += [f"{s}_{nm}" for s in ("salt", "dye") for nm in NAMES]
    with audit_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    audit_out = auditor.audit_case(dest)
    res_full = json.loads((dest / "results.json").read_text())

    with np.load(dest / "witness.npz", allow_pickle=False) as z:
        gate_vol = z["gate_volume_m3"]
        gate_salt = z["gate_salt_psum3"]
        gate_dye = z["gate_dye_kg"]
        gate_vel = z["gate_face_velocity_ms"]
        iters = z["iterations"]
        substeps = z["substeps"]

    c_dye_final = np.where(gate_vol[-1] > 1e-6, gate_dye[-1] / np.maximum(gate_vol[-1], 1e-6), 0.0)
    sal_final = np.where(gate_vol[-1] > 1e-6, gate_salt[-1] / np.maximum(gate_vol[-1], 1e-6), 0.0)

    totals_audit = {}
    if scheme != "DonorCell":
        for sc in ("salt", "dye"):
            totals_audit[sc] = {nm: sum(int(r[f"{sc}_{nm}"]) for r in rows) for nm in NAMES}

    return {
        "disp_m": disp_m,
        "scheme": scheme,
        "group": grp,
        "id": c_mod["id"],
        "family": c_mod["family"],
        "layers": c_mod["layers"],
        "dt_s": c_mod["dt_s"],
        "dx_m": c_mod["cell_lengths_m"][0],
        "zero_dye": zero_dye,
        "status": res["status"],
        "audit_status": audit_out["status"],
        "audit_checks": audit_out["scalar_checks"],
        "audit_failures": audit_out.get("failures", []),
        "wall_s": round(wall_s, 4),
        "cpu_s": round(res_full.get("cpu_s", wall_s), 4),
        "mean_iterations": float(np.mean(iters)) if len(iters) else 0.0,
        "max_iterations": int(np.max(iters)) if len(iters) else 0,
        "total_substeps": int(np.sum(substeps)) if len(substeps) else 0,
        "final_dye_kg": res["summary"]["final_dye_kg"],
        "gross_coast_dye_out_kg": res["summary"]["gross_coast_dye_out_kg"],
        "gross_coast_dye_in_kg": res["summary"]["gross_coast_dye_in_kg"],
        "simultaneous_counterflow_samples": res["summary"]["simultaneous_counterflow_samples"],
        "final_peak_gate_dye_kgm3": float(np.max(c_dye_final)),
        "final_gate_sal_gradient_psu": float(np.max(sal_final) - np.min(sal_final)),
        "final_vert_sal_diff_psu": float(np.mean(sal_final[:, -1] - sal_final[:, 0])) if c_mod["layers"] > 1 else 0.0,
        "final_max_vel_ms": float(np.max(np.abs(gate_vel[-1]))),
        "transport_audit_totals": totals_audit,
        "witness_path": str(dest / "witness.npz"),
    }


# ---------------------------------------------------------------------------
# Suite 1C: 2-Lane North/South Golden Gate Richardson-Damped Confluence Flume
# ---------------------------------------------------------------------------
def run_1c_golden_gate_2lane(spec: dict) -> dict:
    import fdmr_py
    coupling = load_mod(PRIOR / "coupling.py", "coupling")

    mode = spec["mode"]
    regime = spec["regime"]
    scheme = spec["scheme"]

    L_total = 4000.0
    nc = 8
    dx = L_total / nc
    n_layers = 4
    dt_ex = 60.0
    T_period = 44712.0
    duration = 2.0 * T_period
    n_steps = int(round(duration / dt_ex))

    if regime == "spring_freshet":
        bay_n_sal = [18.0, 21.0, 25.0, 29.0]
        bay_s_sal = [26.0, 28.0, 30.0, 31.5]
        coast_sal = [32.8, 33.1, 33.3, 33.5]
        amp_m = 0.90
        ssc_n, ssc_s = 0.04, 0.01
        temp_n, temp_s = 13.5, 11.5
    elif regime == "moderate_tide":
        bay_n_sal = [24.0, 26.0, 28.5, 30.5]
        bay_s_sal = [29.0, 30.0, 31.0, 32.0]
        coast_sal = [32.5, 32.8, 33.0, 33.2]
        amp_m = 0.70
        ssc_n, ssc_s = 0.02, 0.01
        temp_n, temp_s = 13.0, 12.0
    elif regime == "peak_spring":
        bay_n_sal = [26.0, 28.0, 29.5, 31.0]
        bay_s_sal = [30.0, 31.0, 32.0, 32.8]
        coast_sal = [33.0, 33.2, 33.4, 33.5]
        amp_m = 1.25
        ssc_n, ssc_s = 0.03, 0.01
        temp_n, temp_s = 13.5, 12.2
    else:
        bay_n_sal = [30.0] * 4
        bay_s_sal = [30.0] * 4
        coast_sal = [30.0] * 4
        amp_m = 0.90
        ssc_n, ssc_s = 0.0, 0.0
        temp_n, temp_s = 12.0, 12.0

    w_n, d_n, man_n = 900.0, 80.0, 0.025
    w_s, d_s, man_s = 700.0, 32.0, 0.032
    w_tot = w_n + w_s

    def make_lane(width, depth, manning, temp_c, bay_s, coast_s):
        cells = [([-depth, 10.0], [width, width], [width, width + 2 * (depth + 10.0)], dx) for _ in range(nc)]
        faces = [(-1, 0, dx * 0.5, 90.0, -1, 1)]
        faces.extend((i - 1, i, dx, 90.0, i - 1, i + 1) for i in range(1, nc))
        faces.append((nc - 1, -2, dx * 0.5, 90.0, nc - 1, -1))
        blk = fdmr_py.Layered(
            cells, faces, 2, layers=n_layers, manning=manning, interfacial=0.001,
            entrainment=0.0, exchange=0.0, instability_exchange=0.0,
            dispersion=10.0, temperature=temp_c, courant=0.7
        )
        blk.set_transport_scheme(scheme)
        ifaces = (-depth * np.arange(1, n_layers) / n_layers).tolist()
        init_mid = (0.5 * (np.array(bay_s) + np.array(coast_s))).tolist()
        blk.set_still(0.0, ifaces, init_mid)
        # Smooth axial salinity ramp Bay -> Coast (avoids t=0 dam-break shock)
        a_layer = [width * depth / n_layers] * n_layers
        for c in range(nc):
            f = (c + 0.5) / nc
            sal_c = ((1.0 - f) * np.array(bay_s) + f * np.array(coast_s)).tolist()
            blk.set_cell(c, a_layer, sal_c)
        return blk

    def init_columns(area_bay, area_coast, depth, bay_s, coast_s):
        vb = np.full(n_layers, area_bay * depth / n_layers)
        vc = np.full(n_layers, area_coast * depth / n_layers)
        inv_b = np.column_stack([vb, vb * np.array(bay_s), np.zeros(n_layers)])
        inv_c = np.column_stack([vc, vc * np.array(coast_s), np.zeros(n_layers)])
        return [coupling.Column(area_bay, -depth, inv_b), coupling.Column(area_coast, -depth, inv_c)]

    t0 = time.perf_counter()
    area_tot_xsec = w_n * d_n + w_s * d_s
    frac_n = (w_n * d_n) / area_tot_xsec
    frac_s = (w_s * d_s) / area_tot_xsec
    area_bay_tot = 1_000_000_000.0
    area_coast_tot = 3_000_000_000.0
    area_bay_n, area_coast_n = area_bay_tot * frac_n, area_coast_tot * frac_n
    area_bay_s, area_coast_s = area_bay_tot * frac_s, area_coast_tot * frac_s

    if mode == "single_1lane":
        d_eq = (w_n * d_n + w_s * d_s) / w_tot
        bay_eq = (np.array(bay_n_sal) * w_n * d_n + np.array(bay_s_sal) * w_s * d_s) / (w_n * d_n + w_s * d_s)
        blk = make_lane(w_tot, d_eq, 0.028, 0.5 * (temp_n + temp_s), bay_eq.tolist(), coast_sal)
        dye = np.zeros((nc, n_layers))
        dye[2:4, 0] = 100.0 / (2 * dx * w_tot * (d_eq / n_layers))
        blk.set_tracer(dye.tolist())
        cols = init_columns(area_bay_tot, area_coast_tot, d_eq, bay_eq.tolist(), coast_sal)
        tol = {"level_m": 1e-7, "interface_m": 1e-7, "salinity_psu": 1e-7, "dye_kgm3": 1e-12}
        cc = coupling.CoupledColumns(blk, cols, port_ids=[0, 1], tol=tol, max_iter=40, relax=0.7)

        init_water = blk.totals()[0] + sum(c.inventory[:, 0].sum() for c in cc.columns)
        init_salt = blk.totals()[1] + sum(c.inventory[:, 1].sum() for c in cc.columns)
        init_dye = float(np.sum(blk.tracer_mass())) + sum(c.inventory[:, 2].sum() for c in cc.columns)
        ext_water_sum = 0.0
        ext_salt_sum = 0.0
        omega = 2.0 * math.pi / T_period
        counterflow_steps = 0
        for step_idx in range(n_steps):
            t = step_idx * dt_ex
            dv = area_coast_tot * amp_m * (math.sin(omega * (t + dt_ex)) - math.sin(omega * t))
            ext = np.zeros((2, n_layers, 3))
            dv_l = dv / n_layers
            for k in range(n_layers):
                donor = cc.columns[1].inventory[k]
                sal_ext = coast_sal[k] if dv >= 0 else float(donor[1] / donor[0])
                ext[1, k] = (dv_l, dv_l * sal_ext, 0.0)
                ext_water_sum += dv_l
                ext_salt_sum += dv_l * sal_ext
            cc.step(dt_ex, ext, start_s=cc.time_s)
            q_arr = np.asarray(blk.flows())
            if np.any(q_arr.min(axis=1) < -1e-3) and np.any(q_arr.max(axis=1) > 1e-3):
                counterflow_steps += 1

        final_water = blk.totals()[0] + sum(c.inventory[:, 0].sum() for c in cc.columns)
        final_salt = blk.totals()[1] + sum(c.inventory[:, 1].sum() for c in cc.columns)
        final_dye = float(np.sum(blk.tracer_mass())) + sum(c.inventory[:, 2].sum() for c in cc.columns)
        s_mat = np.asarray(blk.salinities())
        return {
            **spec,
            "wall_s": round(time.perf_counter() - t0, 3),
            "water_closure_err": abs(final_water - (init_water + ext_water_sum)),
            "salt_closure_err": abs(final_salt - (init_salt + ext_salt_sum)),
            "dye_closure_err": abs(final_dye - init_dye),
            "mean_ns_sal_contrast_psu": 0.0,
            "final_ns_sal_contrast_psu": 0.0,
            "mean_ns_dye_segregation": 0.0,
            "final_ns_dye_segregation": 0.0,
            "mean_ri": 0.0,
            "max_ri": 0.0,
            "damping_ratio": 1.0,
            "mean_q_mix_m3s": 0.0,
            "vert_strat_n_psu": float(np.mean(s_mat[:, -1] - s_mat[:, 0])),
            "vert_strat_s_psu": float(np.mean(s_mat[:, -1] - s_mat[:, 0])),
            "vert_counterflow_steps": counterflow_steps,
            "lateral_counterflow_steps": 0,
        }

    blk_n = make_lane(w_n, d_n, man_n, temp_n, bay_n_sal, coast_sal)
    blk_s = make_lane(w_s, d_s, man_s, temp_s, bay_s_sal, coast_sal)

    dye_n = np.zeros((nc, n_layers))
    dye_n[2:4, 0] = 100.0 / (2 * dx * w_n * (d_n / n_layers))
    blk_n.set_tracer(dye_n.tolist())
    blk_s.set_tracer(np.zeros((nc, n_layers)).tolist())

    cols_n = init_columns(area_bay_n, area_coast_n, d_n, bay_n_sal, coast_sal)
    cols_s = init_columns(area_bay_s, area_coast_s, d_s, bay_s_sal, coast_sal)
    tol = {"level_m": 1e-7, "interface_m": 1e-7, "salinity_psu": 1e-7, "dye_kgm3": 1e-12}
    cc_n = coupling.CoupledColumns(blk_n, cols_n, port_ids=[0, 1], tol=tol, max_iter=40, relax=0.7)
    cc_s = coupling.CoupledColumns(blk_s, cols_s, port_ids=[0, 1], tol=tol, max_iter=40, relax=0.7)

    beta = 0.0 if mode == "unbraked_Ri0" else 3.33
    lock_c = 0.35 if mode == "richardson_plus_lock" else 0.0

    def total_inventories():
        wn, sn = blk_n.totals()
        ws, ss = blk_s.totals()
        w = wn + ws + sum(c.inventory[:, 0].sum() for c in cc_n.columns + cc_s.columns)
        s = sn + ss + sum(c.inventory[:, 1].sum() for c in cc_n.columns + cc_s.columns)
        d = float(np.sum(blk_n.tracer_mass()) + np.sum(blk_s.tracer_mass())) + sum(c.inventory[:, 2].sum() for c in cc_n.columns + cc_s.columns)
        return w, s, d

    init_w, init_s, init_d = total_inventories()
    ext_w_sum = 0.0
    ext_s_sum = 0.0
    omega = 2.0 * math.pi / T_period

    ns_sal_contrasts = []
    ns_dye_segs = []
    ri_means, ri_maxs, et_means, ee_means, qmix_means = [], [], [], [], []
    max_u_n, max_u_s = 0.0, 0.0
    vert_cf_steps = 0
    lat_cf_steps = 0

    for step_idx in range(n_steps):
        t = step_idx * dt_ex
        dsin = math.sin(omega * (t + dt_ex)) - math.sin(omega * t)
        for cc, area_c, c_sal in ((cc_n, area_coast_n, coast_sal), (cc_s, area_coast_s, coast_sal)):
            dv = area_c * amp_m * dsin
            ext = np.zeros((2, n_layers, 3))
            dv_l = dv / n_layers
            for k in range(n_layers):
                donor = cc.columns[1].inventory[k]
                sal_ext = c_sal[k] if dv >= 0 else float(donor[1] / donor[0])
                ext[1, k] = (dv_l, dv_l * sal_ext, 0.0)
                ext_w_sum += dv_l
                ext_s_sum += dv_l * sal_ext
            cc.step(dt_ex, ext, start_s=cc.time_s)

        trep = blk_n.transverse_exchange(
            blk_s, dt_ex, w_tot, alpha=0.50, beta=beta, n_exp=1.5,
            ssc_self=ssc_n, ssc_other=ssc_s, lock_exchange_c=lock_c
        )
        ri_means.append(trep["mean_ri"])
        ri_maxs.append(trep["max_ri"])
        et_means.append(trep["mean_et_m2s"])
        ee_means.append(trep["mean_e_eff_m2s"])
        qmix_means.append(trep["total_q_mix_m3s"])

        sn = np.asarray(blk_n.salinities())
        ss = np.asarray(blk_s.salinities())
        ns_sal_contrasts.append(float(np.mean(np.abs(sn - ss))))
        dn = float(np.sum(blk_n.tracer_mass()))
        ds = float(np.sum(blk_s.tracer_mass()))
        ns_dye_segs.append(abs(dn - ds) / max(dn + ds, 1e-12))

        max_u_n = max(max_u_n, float(np.max(np.abs(blk_n.velocities()))))
        max_u_s = max(max_u_s, float(np.max(np.abs(blk_s.velocities()))))
        qn = np.asarray(blk_n.flows())
        qs = np.asarray(blk_s.flows())
        if np.any(qn.min(axis=1) < -1e-3) and np.any(qn.max(axis=1) > 1e-3):
            vert_cf_steps += 1
        un_net = float(np.sum(qn[nc // 2]))
        us_net = float(np.sum(qs[nc // 2]))
        if un_net * us_net < -1e-2:
            lat_cf_steps += 1

    fin_w, fin_s, fin_d = total_inventories()
    sn_f = np.asarray(blk_n.salinities())
    ss_f = np.asarray(blk_s.salinities())
    mean_et = float(np.mean(et_means))
    mean_ee = float(np.mean(ee_means))

    return {
        **spec,
        "wall_s": round(time.perf_counter() - t0, 3),
        "water_closure_err": abs(fin_w - (init_w + ext_w_sum)),
        "salt_closure_err": abs(fin_s - (init_s + ext_s_sum)),
        "dye_closure_err": abs(fin_d - init_d),
        "max_u_n_ms": round(max_u_n, 3),
        "max_u_s_ms": round(max_u_s, 3),
        "mean_ns_sal_contrast_psu": round(float(np.mean(ns_sal_contrasts)), 4),
        "final_ns_sal_contrast_psu": round(ns_sal_contrasts[-1], 4),
        "mean_ns_dye_segregation": round(float(np.mean(ns_dye_segs)), 4),
        "final_ns_dye_segregation": round(ns_dye_segs[-1], 4),
        "mean_ri": round(float(np.mean(ri_means)), 2),
        "max_ri": round(float(np.max(ri_maxs)), 2),
        "mean_et_m2s": round(mean_et, 5),
        "mean_e_eff_m2s": round(mean_ee, 6),
        "damping_ratio": round(mean_et / max(mean_ee, 1e-12), 2),
        "mean_q_mix_m3s": round(float(np.mean(qmix_means)), 4),
        "vert_strat_n_psu": round(float(np.mean(sn_f[:, -1] - sn_f[:, 0])), 4),
        "vert_strat_s_psu": round(float(np.mean(ss_f[:, -1] - ss_f[:, 0])), 4),
        "vert_counterflow_steps": vert_cf_steps,
        "lateral_counterflow_steps": lat_cf_steps,
    }


# ---------------------------------------------------------------------------
# Suite 1D: Dynamic 50-km Manaus Rio Negro vs Solimoes 2-Lane Flume
# ---------------------------------------------------------------------------
def run_1d_manaus_2lane(spec: dict) -> dict:
    import fdmr_py
    mode = spec["mode"]
    scheme = spec["scheme"]

    L = 50_000.0
    nc = 50
    dx = L / nc
    n_layers = 2
    w_tot = 3200.0
    w_negro, d_negro = 1200.0, 22.0
    w_sol, d_sol = 2000.0, 22.0

    def make_river(width, depth, temp_c):
        cells = [([-depth, 10.0], [width, width], [width, width + 2 * (depth + 10.0)], dx) for _ in range(nc)]
        faces = [(-1, 0, dx * 0.5, 90.0, -1, 1)]
        faces.extend((i - 1, i, dx, 90.0, i - 1, i + 1) for i in range(1, nc))
        faces.append((nc - 1, -2, dx * 0.5, 90.0, nc - 1, -1))
        blk = fdmr_py.Layered(
            cells, faces, 2, layers=n_layers, manning=0.025, interfacial=0.001,
            entrainment=0.0, exchange=0.0, instability_exchange=0.0,
            dispersion=25.0, temperature=temp_c, courant=0.7
        )
        blk.set_transport_scheme(scheme)
        blk.set_still(0.0, [-depth * 0.5], [0.0, 0.0])
        return blk

    blk_n = make_river(w_negro, d_negro, 29.5)
    blk_s = make_river(w_sol, d_sol, 26.0)
    blk_n.set_tracer([[1.0, 1.0] for _ in range(nc)])
    blk_s.set_tracer([[0.0, 0.0] for _ in range(nc)])

    q_negro = 35_000.0
    q_sol = 60_000.0
    bounds_n = [("flow", q_negro, [], [0.0]), ("level", 0.0, [-d_negro * 0.5], [0.0, 0.0])]
    bounds_s = [("flow", q_sol, [], [0.0]), ("level", 0.0, [-d_sol * 0.5], [0.0, 0.0])]
    tr_n = [[1.0, 1.0], [0.0, 0.0]]
    tr_s = [[0.0, 0.0], [0.0, 0.0]]

    beta = 0.0 if mode == "unbraked_Ri0" else 3.33
    lock_c = 0.25 if mode == "richardson_plus_lock" else 0.0
    dt = 60.0
    steps = 1200

    t0 = time.perf_counter()
    ri_list, et_list, ee_list, qmix_list = [], [], [], []
    for _ in range(steps):
        blk_n.advance_transport(dt, bounds_n, bounds_n, (0.0, 0.0), (0.0, 0.0), tr_n, tr_n)
        blk_s.advance_transport(dt, bounds_s, bounds_s, (0.0, 0.0), (0.0, 0.0), tr_s, tr_s)
        trep = blk_n.transverse_exchange(
            blk_s, dt, w_tot, alpha=0.45, beta=beta, n_exp=1.5,
            ssc_self=0.005, ssc_other=0.40, lock_exchange_c=lock_c
        )
        ri_list.append(trep["mean_ri"])
        et_list.append(trep["mean_et_m2s"])
        ee_list.append(trep["mean_e_eff_m2s"])
        qmix_list.append(trep["total_q_mix_m3s"])

    tn = np.asarray(blk_n.tracer())
    ts = np.asarray(blk_s.tracer())
    seg_50km = float(np.mean(tn[-1] - ts[-1]))
    steady_et = float(np.mean(et_list[-100:]))
    steady_ee = float(np.mean(ee_list[-100:]))
    return {
        **spec,
        "wall_s": round(time.perf_counter() - t0, 3),
        "negro_tracer_at_50km_top_bot": [round(float(tn[-1, 0]), 5), round(float(tn[-1, 1]), 5)],
        "solimoes_tracer_at_50km_top_bot": [round(float(ts[-1, 0]), 5), round(float(ts[-1, 1]), 5)],
        "unmixed_contrast_at_50km": round(seg_50km, 5),
        "steady_ri": round(float(np.mean(ri_list[-100:])), 3),
        "steady_et_m2s": round(steady_et, 5),
        "steady_e_eff_m2s": round(steady_ee, 6),
        "stretch_factor": round(steady_et / max(steady_ee, 1e-12), 1),
        "total_q_mix_50km_m3s": round(float(np.mean(qmix_list[-100:])), 4),
    }


def main():
    t_all = time.perf_counter()
    print("Experiment E1 starting across 32 vCPUs...", flush=True)

    specs_1a = [
        {"family": fam, "grid": grid, "n": 64, "dt": 5.0, "disp_len": disp, "scheme": sch}
        for fam in ("moving_water", "open_port_reversal")
        for grid in ("uniform", "stretched")
        for disp in (0.0, 8.0)
        for sch in ("DonorCell", "LimitedLinearMinmod", "PortSplitMinmod")
    ]

    decls = build_47_declarations()
    tasks_1b_base = []
    tasks_1b_cand = []
    for disp_m in (0.0, 8.0, 25.0):
        for grp, case, zd in decls:
            tasks_1b_base.append((disp_m, "DonorCell", grp, case, zd))
            for sch in ("LimitedLinearMinmod", "PortSplitMinmod"):
                tasks_1b_cand.append((disp_m, sch, grp, case, zd))

    sort_key = lambda t: t[3]["duration_s"] * t[3]["layers"] / (t[3]["cell_lengths_m"][0] * t[3]["dt_s"])
    tasks_1b_base.sort(key=sort_key, reverse=True)
    tasks_1b_cand.sort(key=sort_key, reverse=True)

    specs_1c = [
        {"regime": r, "mode": m, "scheme": s}
        for r in ("spring_freshet", "moderate_tide", "peak_spring", "isothermal_control")
        for m in ("single_1lane", "unbraked_Ri0", "richardson_damped", "richardson_plus_lock")
        for s in ("DonorCell", "PortSplitMinmod")
    ]

    specs_1d = [
        {"mode": m, "scheme": s}
        for m in ("unbraked_Ri0", "richardson_damped", "richardson_plus_lock")
        for s in ("DonorCell", "PortSplitMinmod")
    ]

    # Pool 1: Untouched baseline wheel for DonorCell (141 tasks)
    with ProcessPoolExecutor(max_workers=32, initializer=init_worker, initargs=(str(WHEEL_BASE),)) as pool:
        res_1b_base = list(pool.map(run_1b_coupled_case, tasks_1b_base))
        print(f"Suite 1B baseline done ({len(res_1b_base)} cases) at +{time.perf_counter()-t_all:.1f}s", flush=True)

    # Pool 2: Candidate wheel for Suites 1A, 1C, 1D, and 1B (LimitedLinearMinmod + PortSplitMinmod)
    with ProcessPoolExecutor(max_workers=32, initializer=init_worker, initargs=(str(WHEEL_CAND),)) as pool:
        res_1a = list(pool.map(run_1a_rust_case, specs_1a))
        print(f"Suite 1A done ({len(res_1a)} Rust kernel cases) at +{time.perf_counter()-t_all:.1f}s", flush=True)
        res_1c = list(pool.map(run_1c_golden_gate_2lane, specs_1c))
        print(f"Suite 1C done ({len(res_1c)} 2-lane Golden Gate cases) at +{time.perf_counter()-t_all:.1f}s", flush=True)
        res_1d = list(pool.map(run_1d_manaus_2lane, specs_1d))
        print(f"Suite 1D done ({len(res_1d)} 2-lane Manaus cases) at +{time.perf_counter()-t_all:.1f}s", flush=True)
        res_1b_cand = list(pool.map(run_1b_coupled_case, tasks_1b_cand))
        print(f"Suite 1B candidate done ({len(res_1b_cand)} cases) at +{time.perf_counter()-t_all:.1f}s", flush=True)

    res_1b = res_1b_base + res_1b_cand

    by_key = {(r["disp_m"], r["scheme"], r["group"], r["id"]): r for r in res_1b}
    zero_dye_checks = []
    for disp_m in (0.0, 8.0, 25.0):
        for sch in ("DonorCell", "LimitedLinearMinmod", "PortSplitMinmod"):
            for grp, case, zd in decls:
                if not zd:
                    continue
                orig_id = case["id"].removesuffix("-zero-dye")
                r_orig = by_key[(disp_m, sch, grp, orig_id)]
                r_zero = by_key[(disp_m, sch, grp, case["id"])]
                with np.load(r_orig["witness_path"]) as za, np.load(r_zero["witness_path"]) as zb:
                    vel_diff = float(np.max(np.abs(za["gate_face_velocity_ms"] - zb["gate_face_velocity_ms"])))
                    sal_diff = float(np.max(np.abs(za["gate_salt_psum3"] - zb["gate_salt_psum3"])))
                    vol_diff = float(np.max(np.abs(za["gate_volume_m3"] - zb["gate_volume_m3"])))
                zero_dye_checks.append({
                    "disp_m": disp_m,
                    "scheme": sch,
                    "case": orig_id,
                    "max_vel_diff_ms": vel_diff,
                    "max_salt_diff": sal_diff,
                    "max_vol_diff": vol_diff,
                })

    summary_1b = {}
    for disp_m in (0.0, 8.0, 25.0):
        summary_1b[str(disp_m)] = {}
        for sch in ("DonorCell", "LimitedLinearMinmod", "PortSplitMinmod"):
            sub = [r for r in res_1b if r["disp_m"] == disp_m and r["scheme"] == sch]
            total_dye_dec = sum(sum(r["transport_audit_totals"]["dye"].values()) for r in sub) if sch != "DonorCell" else 0
            rec_dye = sum(r["transport_audit_totals"]["dye"]["reconstructed"] for r in sub) if sch != "DonorCell" else 0
            disp_fb = sum(r["transport_audit_totals"]["dye"]["dispersion_fallback"] for r in sub) if sch != "DonorCell" else 0
            port_fb = sum(r["transport_audit_totals"]["dye"]["port_fallback"] for r in sub) if sch != "DonorCell" else 0
            summary_1b[str(disp_m)][sch] = {
                "cases_total": len(sub),
                "cases_completed": sum(r["status"] == "completed" for r in sub),
                "cases_audit_passed": sum(r["audit_status"] == "pass" for r in sub),
                "total_budget_checks": sum(r["audit_checks"] for r in sub),
                "dye_reconstructed": rec_dye,
                "dye_dispersion_fallback": disp_fb,
                "dye_port_fallback": port_fb,
                "dye_reconstructed_pct": round(100.0 * rec_dye / max(total_dye_dec, 1), 2),
                "mean_wall_s": round(float(np.mean([r["wall_s"] for r in sub])), 3),
                "max_iterations_across_cohort": max(r["max_iterations"] for r in sub),
            }

    res_1b_clean = [{k: v for k, v in r.items() if k != "witness_path"} for r in res_1b]

    out = {
        "experiment": "Experiment E1 (#279 & #261 Split-Dispersion PortSplitMinmod + 2-Lane Richardson-Damped Strait Flume)",
        "elapsed_wall_s": round(time.perf_counter() - t_all, 2),
        "suite_1a_rust_prescribed_carrier": res_1a,
        "suite_1b_coupled_47_summary": summary_1b,
        "suite_1b_zero_dye_passivity": zero_dye_checks,
        "suite_1b_coupled_47_cases": res_1b_clean,
        "suite_1c_golden_gate_2lane": res_1c,
        "suite_1d_manaus_2lane": res_1d,
    }
    (E1_ROOT / "summary.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({
        "E1_done": True,
        "elapsed_s": out["elapsed_wall_s"],
        "suite_1b_summary": summary_1b,
        "max_zero_dye_vel_diff": max(z["max_vel_diff_ms"] for z in zero_dye_checks),
    }, indent=2), flush=True)


if __name__ == "__main__":
    main()
