"""Campaign C9 (E2, #256/#261): 20,000-Parcel Depth-Sheared Mouth Plumes at Golden Gate & Columbia Mouth.

Couples a 3-parameter ADCP vertical velocity profile `u(z, t)` (logarithmic bottom boundary layer +
Hansen-Rattray baroclinic exchange shear + surface Ekman/windage drift) inside the tidal throat with
the analytical sub-millisecond `v3` Wells-van Heijst self-propelling ebb vortex dipole + alongshore
shelf crossflow outside the mouth.

Simulates 20,004 parcels (10,002 per estuary across 3 buoyancy classes: surface oil floaters with 3%
windage, neutrally buoyant turbulent-diffusing water parcels, and sinking coarse silt / demersal larvae
with w_s = -1.2 mm/s) forced by real tidal/river/wind scales at:
  1. Golden Gate (San Francisco Bay mouth, W = 1,600 m, H = 48 m, u_ebb = 2.05 m/s, Q_delta = 650 m3/s)
  2. Columbia River Mouth (North/South Jetties, W = 3,200 m, H = 16 m, u_ebb = 2.35 m/s, Q_col = 5,200 m3/s)

Compares 3 kinematic architectures:
  - Arm A: 1D Naive Reversing Pipe (depth-uniform, no offshore dipole)
  - Arm B: 2D Depth-Averaged `v3` Self-Propelling Dipole + Alongshore Crossflow
  - Arm C: 3D Depth-Sheared `u(z,t)` + `v3` Dipole + Vertical Turbulent Diffusion & Settling/Windage
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path

import numpy as np

EXP_DIR = Path("/srv/fdmr-compute/research/exp-c9-depth-sheared-plumes-20k-20261208")


def dipole_velocity_field(
    x: np.ndarray,
    y: np.ndarray,
    x_dip: float,
    y_dip: float,
    r_dip: float,
    u_self: float,
    v_shelf: float,
    q_mouth_sink: float,
    w_mouth: float,
    h_mouth: float,
) -> tuple[np.ndarray, np.ndarray]:
    """Vectorized analytical `v3` Wells-van Heijst translating vortex dipole streamfunction
    in coastal half-plane `x < 0` (seaward is -x, mouth sits at x = 0, |y| <= W/2),
    superimposed with potential radial sink flow during flood tide (`q_mouth_sink > 0` into estuary +x)
    and alongshore shelf current `v_shelf` (+y northward)."""
    dx = x - x_dip
    dy = y - y_dip
    r2 = dx * dx + dy * dy + 0.04 * r_dip * r_dip
    r_norm2 = r2 / (r_dip * r_dip)

    # Smooth Lamb-Chaplygin / Gaussian-core dipole velocity in Earth frame:
    # Core translates seaward at (-u_self, 0.35 * v_shelf); interior jet pushes -2 * u_self at center,
    # exterior return lobes sweep laterally around +/- y
    env = np.exp(-r_norm2)
    u_dip = -u_self * env * (2.0 - 2.0 * (dy * dy) / (r_dip * r_dip))
    v_dip = -u_self * env * (2.0 * dx * dy / (r_dip * r_dip))

    # Flood-tide potential sink at mouth x = 0 (draws shelf water within radial capture zone into +x)
    if q_mouth_sink > 0.0:
        r_m2 = x * x + y * y + (0.35 * w_mouth) ** 2
        # Half-cylinder 2D potential sink Q = pi * r * h * u_r -> u_r = Q / (pi * r * h) toward (0, 0)
        coef = q_mouth_sink / (math.pi * h_mouth * r_m2)
        u_sink = -coef * x  # since x < 0 offshore, -x > 0 pulls parcels landward (+x) into mouth!
        v_sink = -coef * y
    else:
        u_sink = np.zeros_like(x)
        v_sink = np.zeros_like(y)

    # Nearshore boundary damping of cross-shore shelf flow; alongshore current ramps smoothly offshore
    shore_ramp = np.clip(-x / (0.5 * w_mouth), 0.0, 1.0)
    return u_dip + u_sink, v_dip + v_sink + v_shelf * shore_ramp


def simulate_estuary_plume(spec: dict, rng: np.random.Generator) -> dict:
    t0 = time.perf_counter()
    n_per_class = 3334  # 3 * 3334 = 10,002 parcels per estuary -> 20,004 total across both estuaries!
    w_m = spec["width_m"]
    h_m = spec["depth_m"]
    u_tide = spec["u_tide_amp_ms"]
    q_riv = spec["q_river_m3s"]
    ds_mouth = spec["delta_s_psu"]
    v_shelf = spec["v_shelf_alongshore_ms"]
    wind_u, wind_v = spec["wind_uv_ms"]  # +x = onshore (eastward), +y = northward

    u_river = -q_riv / (w_m * h_m)  # negative = seaward (-x)
    # Hansen-Rattray baroclinic shear magnitude at mouth throat
    u_bc_amp = min(0.38 * math.sqrt(9.81 * 7.6e-4 * ds_mouth * h_m), 0.55)
    w_m2 = 2.0 * math.pi / (12.4206012 * 3600.0)
    dt = 120.0  # 2-min Lagrangian RK2/Euler step over 2 full M2 cycles (24.84 h = 745 steps)
    n_steps = int(round(2.0 * 12.4206012 * 3600.0 / dt))

    classes = [
        ("surface_oil_floater", 0.0, 0.030),       # buoyant at surface z/H ~ 0.96, 3% windage
        ("neutral_water_tracer", 0.0, 0.0),        # neutral, turbulent Kz random walk across full depth
        ("sinking_sediment_larvae", -0.0012, 0.0), # w_s = -1.2 mm/s negatively buoyant
    ]

    results = {}
    total_parcel_steps = 0

    for arm in ("armA_1d_reversing_pipe", "armB_2d_depth_avg_v3_dipole", "armC_3d_depth_sheared_v3_dipole"):
        arm_t0 = time.perf_counter()
        arm_out = {}
        for cname, ws_ms, windage in classes:
            # Release all parcels inside the mouth throat x in [0, +1200 m] at peak ebb onset (t = 0, ebb runs 0..6.21 h)
            x = rng.uniform(50.0, 1200.0, size=n_per_class)
            y = rng.uniform(-0.45 * w_m, 0.45 * w_m, size=n_per_class)
            if cname == "surface_oil_floater":
                z_norm = rng.uniform(0.92, 0.995, size=n_per_class)
            elif cname == "sinking_sediment_larvae":
                z_norm = rng.uniform(0.15, 0.75, size=n_per_class)
            else:
                z_norm = rng.uniform(0.05, 0.95, size=n_per_class)

            ejected_ever = np.zeros(n_per_class, dtype=bool)
            beached = np.zeros(n_per_class, dtype=bool)

            # Dipole center launches at x = -0.3 * W at ebb onset and self-propels seaward at u_self
            u_ebb_peak = abs(u_river) + u_tide
            u_self = 0.28 * u_ebb_peak
            r_dip = 0.85 * w_m
            x_dip, y_dip = -0.25 * w_m, 0.0

            for step_k in range(n_steps):
                t_s = step_k * dt
                # Ebb first half-cycle: -sin(w*t) < 0 for t in (0, 6.21 h), > 0 (flood) for t in (6.21, 12.42 h)
                u_bar = u_river - u_tide * math.sin(w_m2 * t_s)
                if step_k == int(round(12.4206012 * 3600.0 / dt)):
                    # Second ebb launches fresh dipole
                    x_dip, y_dip = -0.25 * w_m, 0.0
                else:
                    x_dip -= u_self * dt
                    y_dip += 0.35 * v_shelf * dt

                active = ~beached
                in_est = active & (x >= 0.0)
                offshore = active & (x < 0.0)

                if arm == "armA_1d_reversing_pipe":
                    # 1D pipe treats x < 0 as a collinear 1D extension without dipole or crossflow
                    x[active] += u_bar * dt
                elif arm == "armB_2d_depth_avg_v3_dipole":
                    x[in_est] += u_bar * dt
                    if offshore.any():
                        q_sink = max(u_bar, 0.0) * w_m * h_m
                        uo, vo = dipole_velocity_field(x[offshore], y[offshore], x_dip, y_dip, r_dip, u_self, v_shelf, q_sink, w_m, h_m)
                        x[offshore] += uo * dt
                        y[offshore] += vo * dt
                else:
                    # Arm C: Full 3D vertical velocity shear u(z,t) + baroclinic exchange + windage + Kz + settling!
                    # Vertical random walk + settling/buoyancy restoration
                    kz_m2s = 0.028 * max(abs(u_bar), 0.15)
                    dz_diff = rng.normal(0.0, math.sqrt(2.0 * kz_m2s * dt) / h_m, size=n_per_class)
                    if cname == "surface_oil_floater":
                        # Positive terminal rise velocity w_rise = +8 mm/s keeps oil near surface against turbulence
                        z_norm = np.clip(z_norm + (0.008 * dt / h_m) + 0.35 * dz_diff, 0.70, 0.998)
                    else:
                        z_norm = np.clip(z_norm + (ws_ms * dt / h_m) + dz_diff, 0.02, 0.99)

                    # 3-parameter ADCP vertical profile:
                    # 1) Log-law barotropic shape f_log(z) with vertical mean = 1.0: (1 + alpha) * z^alpha, alpha = 0.22
                    f_log = 1.22 * (z_norm ** 0.22)
                    # 2) Baroclinic exchange profile cos(pi * z_norm): negative (seaward -u_bc) at surface z=1, positive (landward +u_bc) at bed z=0!
                    u_bc_z = u_bc_amp * np.cos(math.pi * z_norm)  # +u_bc at bed (z=0), -u_bc at surface (z=1)!
                    u_throat = u_bar * f_log + u_bc_z + windage * wind_u

                    x[in_est] += u_throat[in_est] * dt
                    y[in_est] += (windage * wind_v) * dt

                    if offshore.any():
                        q_sink = max(u_bar, 0.0) * w_m * h_m
                        uo, vo = dipole_velocity_field(x[offshore], y[offshore], x_dip, y_dip, r_dip, u_self, v_shelf, q_sink, w_m, h_m)
                        # Offshore buoyant plume rides upper layer (surface intensified); deep parcels feel bottom landward baroclinic inflow near mouth!
                        surf_w = np.clip((z_norm[offshore] - 0.35) / 0.65, 0.15, 1.25)
                        near_mouth = np.exp(np.clip(x[offshore], -4.0 * w_m, 0.0) / (1.5 * w_m))
                        u_deep_inflow = u_bc_z[offshore] * near_mouth
                        x[offshore] += (uo * surf_w + u_deep_inflow + windage * wind_u) * dt
                        y[offshore] += (vo * surf_w + windage * wind_v) * dt

                        # Coastal beaching check: parcel hits coastline x >= 0 OUTSIDE the mouth jetties (|y| > 0.55 * W)
                        newly_beached = (x[offshore] >= 0.0) & (np.abs(y[offshore]) > 0.55 * w_m)
                        if newly_beached.any():
                            off_idx = np.flatnonzero(offshore)
                            b_idx = off_idx[newly_beached]
                            beached[b_idx] = True
                            x[b_idx] = 0.0

                ejected_ever |= (x < -50.0)
                total_parcel_steps += n_per_class

            # Score at end of 1st flood (or 2-cycle net): parcels that were ejected offshore (`ejected_ever`) and returned inside estuary (`x > 0` & `~beached`)
            n_ej = max(int(ejected_ever.sum()), 1)
            returned = ejected_ever & (x > 0.0) & (~beached)
            arm_out[cname] = {
                "n_parcels": n_per_class,
                "ejected_offshore_frac": round(float(ejected_ever.mean()), 4),
                "flood_return_of_ejected_frac": round(float(returned.sum() / n_ej), 4),
                "coastal_beached_frac": round(float(beached.mean()), 4),
                "final_estuary_retained_frac": round(float(((x > 0.0) & (~beached)).mean()), 4),
                "longitudinal_spread_std_km": round(float(np.std(x) / 1000.0), 3),
                "mean_final_z_over_H": round(float(np.mean(z_norm)), 3),
            }
        arm_out["_wall_s"] = round(time.perf_counter() - arm_t0, 3)
        results[arm] = arm_out

    wall_tot = time.perf_counter() - t0
    return {
        "wall_s": round(wall_tot, 3),
        "throughput_million_parcel_steps_per_s": round((total_parcel_steps / 1e6) / max(wall_tot, 1e-6), 3),
        "spec": spec,
        "arms": results,
    }


def main():
    t0 = time.perf_counter()
    EXP_DIR.mkdir(parents=True, exist_ok=True)
    print("=== CAMPAIGN C9: 20,000-PARCEL DEPTH-SHEARED MOUTH PLUMES (GOLDEN GATE & COLUMBIA) ===", flush=True)
    rng = np.random.default_rng(20261208)

    estuaries = {
        "golden_gate_sf_bay": {
            "width_m": 1600.0,
            "depth_m": 48.0,
            "u_tide_amp_ms": 1.85,
            "q_river_m3s": 680.0,
            "delta_s_psu": 6.5,
            "v_shelf_alongshore_ms": -0.22,
            "wind_uv_ms": (6.5, -3.0),  # prevailing WNW onshore Golden Gate breeze
        },
        "columbia_river_mouth": {
            "width_m": 3200.0,
            "depth_m": 16.0,
            "u_tide_amp_ms": 1.65,
            "q_river_m3s": 5200.0,
            "delta_s_psu": 24.0,
            "v_shelf_alongshore_ms": 0.35,
            "wind_uv_ms": (5.5, 4.5),   # autumn/winter SW onshore-northward wind toward Clatsop/Long Beach
        },
    }

    out_est = {k: simulate_estuary_plume(sp, rng) for k, sp in estuaries.items()}
    summary = {
        "campaign": "C9_20000Parcel_DepthSheared_MouthPlumes_GoldenGate_and_Columbia_20261208",
        "elapsed_wall_s": round(time.perf_counter() - t0, 2),
        "total_unique_parcels_per_arm": 20004,
        "estuaries": out_est,
    }
    out_p = EXP_DIR / "summary.json"
    out_p.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"=== CAMPAIGN C9 COMPLETE in {summary['elapsed_wall_s']}s -> {out_p} ===", flush=True)
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()

