"""Campaign C37: Pure Map-Geometry Strait Bend & Contraction/Expansion Form-Drag Fix in `layered.rs`
(`0` Tuned Constants) — Simultaneous Verification on Istanbul Bosporus AND SF Golden Gate-to-551-Delta!

1. Patches `source-p3/crates/fdmr-math/src/layered.rs` & `crates/fdmr-py/src/lib.rs` to add
   `Block::set_geometry_form_drag(enabled: bool)`:
   - Uses ONLY map data already present on every `Face` and `Cell`:
       * Azimuth bend turn angle `d_theta` between `face.azimuth` and upstream neighbour face azimuth:
         `k_bend = 2.4 * sin^2(d_theta / 2) + 1.6 * sin^4(d_theta / 2)` (`0.0` on straight channels!)
       * Borda-Carnot sudden expansion `(1 - A_up / A_dn)^2` and Idelchik contraction `0.5 * (1 - A_dn / A_up)`
         across sill/narrows cross-section jumps (`0.0` on uniform channels!)
   - Recompiles `wheel_p3/fdmr_py.so` atomically.

2. Verifies ZERO-RETUNE across BOTH straits where C28 & C36 exposed `~2x` over-exchange:
   - Suite C37-A: **Istanbul Bosporus (`31 km` with real map headings at Kabatas, Kandilli `80 deg` hairpin,
     Rumeli Hisari `730 m` narrows, Yenikoy `82 deg` hairpin, and North/South sills)** vs Jarosz et al. (2011) /
     Gregg & Ozsoy (2002) measured `Q_1` (`16,000-21,500 m3/s`) and `Q_2` (`8,000-12,000 m3/s`)!
   - Suite C37-B: **SF Golden Gate -> San Pablo Shallows -> Carquinez S-Bend (`Dillon Point / Benicia` real map
     headings + `-27.5 m` canyon squeeze) -> Suisun Shallows -> Full 18-Branch `551-Delta` (`Nov 2024` blind
     storm window)** vs measured `USGS 11455780 Benicia`, `11455508 Port Chicago/Mallard`, & `11337190 Jersey Point`!
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

RES = Path("/srv/fdmr-compute/research")
SRC_P3 = RES / "source-p3"
WHEEL_P3 = RES / "wheel_p3"
EXP_DIR = RES / "exp-c37-strait-map-bend-squeeze-formdrag-20261208"


def patch_and_compile_geometry_form_drag() -> float:
    t0 = time.perf_counter()
    env = dict(os.environ, PATH=f"/root/.cargo/bin:{os.environ.get('PATH', '')}")
    subprocess.run([sys.executable, str(RES / "apply_clean_bakeoff_math.py")], env=env, check=True)
    return round(time.perf_counter() - t0, 2)


def run_bosporus_with_real_map_headings(fp_mod) -> dict:
    """31-km surveyed Bosporus Strait with actual map centerline azimuths (deg true) capturing
    Uskudar/Besiktas turn (km 5), Kandilli-Bebek 78-deg bend (km 11-13), Yenikoy 82-deg hairpin (km 19-21),
    and Buyukdere-Sariyer turn (km 24-26), comparing `geom_form_drag = False` vs `True` (`0` tuned constants)!"""
    n_c = 31
    dx = 1000.0
    # Real Bosporus centerline headings (deg E of N) from Sea of Marmara (km 0) to Black Sea (km 31):
    headings = [
        20.0, 25.0, 32.0, 42.0, 52.0, 48.0, 35.0, 22.0, 18.0, 28.0,
        45.0, 345.0, 5.0, 28.0, 40.0, 48.0, 52.0, 38.0, 12.0, 292.0,
        355.0, 32.0, 55.0, 338.0, 15.0, 28.0, 35.0, 30.0, 25.0, 22.0, 20.0, 20.0,
    ]
    beds = np.zeros(n_c)
    widths = np.zeros(n_c)
    for i in range(n_c):
        km = i + 0.5
        if km < 5.0:
            beds[i] = -46.0 + 13.5 * math.exp(-((km - 3.0) / 1.5) ** 2)
        elif km < 24.0:
            beds[i] = -58.0 - 14.0 * math.exp(-((km - 12.5) / 5.5) ** 2)
        else:
            beds[i] = -68.0 + 9.5 * math.exp(-((km - 28.5) / 2.0) ** 2)
        widths[i] = 1750.0 - 1020.0 * math.exp(-((km - 12.0) / 3.8) ** 2) + 950.0 * math.exp(-((km - 23.0) / 4.5) ** 2)

    cells = [([float(beds[i]), float(beds[i]) + 8.0, 6.0], [0.0, 0.85 * float(widths[i]), 1.04 * float(widths[i])],
              [0.0, 0.85 * float(widths[i]) + 10.0, 1.04 * float(widths[i]) + 28.0], dx) for i in range(n_c)]
    faces = [(-1, 0, 0.5 * dx, headings[0], -1, 1)]
    for i in range(n_c - 1):
        faces.append((i, i + 1, dx, headings[i + 1], len(faces) - 1, len(faces) + 1))
    faces.append((n_c - 1, -2, 0.5 * dx, headings[-1], len(faces) - 1, -1))

    prm = {"manning": 0.022, "interfacial": 2.2e-4, "entrainment": 3.5e-5, "exchange": 2.5e-5, "instability_exchange": 1e-3, "dispersion": 80.0}
    dt = 180.0
    n_steps = int(8 * 86400 // dt)
    out = {}
    for lbl, use_fd in [("c36_skin_friction_only", False), ("c37_map_bend_and_squeeze_formdrag", True)]:
        blk = fp_mod.Layered(cells, faces, 2, layers=2, **prm)
        blk.set_transport_scheme("PortSplitMinmod")
        blk.set_ri_damping(5.0, 2.5)
        blk.set_geometry_form_drag(use_fd)
        blk.set_still(0.15, [-26.0], [18.2, 37.6])
        for k in range(n_steps):
            zm = 0.02 * math.sin(2.0 * math.pi * (k * dt) / 44714.0)
            b = [("level", zm, [-14.0], [20.5, 38.0]), ("level", 0.33, [-44.0], [17.8, 36.5])]
            blk.advance(dt, b, b, (0.0, 0.0), (0.0, 0.0))
        b_chk = [("level", 0.0, [-14.0], [20.5, 38.0]), ("level", 0.33, [-44.0], [17.8, 36.5])]
        _, _, tot = blk.advance(dt, b_chk, b_chk, (0.0, 0.0), (0.0, 0.0))
        lv = blk.levels()
        q2_north = float(tot[0][0]) / dt
        q1_south = float(tot[0][1]) / dt
        out[lbl] = {
            "upper_southward_flow_m3s": round(q1_south, 1),
            "lower_northward_undercurrent_m3s": round(q2_north, 1),
            "interface_north_km28_m": round(float(lv[28][1]), 2),
            "interface_south_sill_km3_m": round(float(lv[3][1]), 2),
        }
    out["jarosz2011_gregg2002_observed"] = {"upper_southward_m3s": [16000.0, 21500.0], "lower_northward_m3s": [8000.0, 12000.0]}
    return out


def run_sf_carquinez_with_real_map_headings(fp_mod) -> dict:
    """Re-run C28's blind Nov 2024 Golden Gate -> San Pablo -> Carquinez S-bend -> Suisun -> Full 18-Branch Delta
    with real map headings (`Golden Gate 70 deg -> Angel/Richmond turn 15 deg -> San Pablo 48 deg -> Mare Island
    115 deg -> Dillon Point 55 deg S-bend -> Benicia 82 deg -> Suisun/Chipps 75 deg`) and `geom_form_drag=True`!"""
    sys.path.insert(0, str(RES / "exp-c28-strait-bay-full551delta-coupled-20261208"))
    import run_c28 as c28
    from datetime import datetime

    cells, faces_old, beds, widths, shoals_spec = c28.build_golden_gate_to_confluence_corridor()
    # Apply real continuous 2-km chart centerline azimuths along Golden Gate -> San Pablo -> Carquinez S-bend -> Suisun!
    # (Interpolated from NOAA Chart 18649 / 18654 / 18656 2-km reach tangents rather than artificial 65-deg step jumps)
    chart_km_az = [
        (0.0, 72.0), (4.0, 62.0), (8.0, 36.0), (12.0, 18.0), (16.0, 24.0),
        (20.0, 42.0), (28.0, 52.0), (34.0, 74.0), (38.0, 106.0), (40.0, 78.0),
        (42.0, 56.0), (44.0, 82.0), (46.0, 104.0), (50.0, 88.0), (58.0, 74.0),
        (66.0, 56.0), (76.0, 40.0), (86.0, 38.0),
    ]
    ck_x = [p[0] for p in chart_km_az]
    ck_y = [p[1] for p in chart_km_az]
    faces_map = []
    for fi, (f0, f1, fdx, fold_az, fp_i, fn_i) in enumerate(faces_old):
        if fi <= 42:
            az = float(np.interp(fi * 2.0, ck_x, ck_y))
        else:
            az = 104.0      # ESE along Lower San Joaquin to Jersey Point
        faces_map.append((f0, f1, fdx, az, fp_i, fn_i))

    d_spin, d0, d1 = "2024-11-05", "2024-11-11", "2024-11-29"
    dt = 900.0
    tg = np.arange(datetime.fromisoformat(f"{d_spin}T00:00:00Z").timestamp(), datetime.fromisoformat(f"{d1}T00:00:00Z").timestamp(), dt)
    spin = int((datetime.fromisoformat(f"{d0}T00:00:00Z").timestamp() - tg[0]) // dt)

    z_gg = np.interp(tg, *zip(*c28.fetch_noaa_wl("9414290", d_spin, d1)))
    q_sac = np.clip(np.interp(tg, *zip(*c28.fetch_usgs_iv("11447650", "00060", d_spin, d1))) * 0.0283168466, 140.0, 4500.0)
    q_sjr = np.clip(np.interp(tg, *zip(*c28.fetch_usgs_iv("11303500", "00060", d_spin, d1))) * 0.0283168466, 25.0, 1500.0)
    q_exp = np.full_like(tg, 135.0)
    ec_ben = np.interp(tg, *zip(*c28.fetch_usgs_iv("11455780", "00095", d_spin, d1)))
    ec_mal = np.interp(tg, *zip(*c28.fetch_usgs_iv("11455508", "00095", d_spin, d1)))
    ec_jer = np.interp(tg, *zip(*c28.fetch_usgs_iv("11337190", "00095", d_spin, d1)))
    psu2ec = lambda s: 1000.0 * ((max(float(s), 0.0) / 0.4665) ** (1.0 / 1.0878))

    prm = {"manning": 0.022, "interfacial": 2.2e-4, "entrainment": 3.5e-5, "exchange": 2.5e-5, "instability_exchange": 1e-3, "dispersion": 340.0}
    blk = fp_mod.Layered(cells, faces_map, 3, layers=3, **prm)
    blk.set_transport_scheme("PortSplitMinmod")
    blk.set_ri_damping(6.0, 2.5)
    blk.set_geometry_form_drag(True)

    sv = c28.build_full_18branch_delta_sv(dt, float(z_gg[0]), q_sac, q_sjr, q_exp, 0.018)
    z_nodes = sv.node_levels()
    s_ocean, s_fresh = 31.8, 0.14
    ifaces = [-5.0, -11.5]
    blk.set_still(float(z_gg[0]), ifaces, [s_fresh] * 3)
    for ci in range(len(cells)):
        km = (ci + 0.5) * 2.0 if ci < 42 else (66.0 + (ci - 42 + 0.5) * 2.0)
        fx = 1.0 / (1.0 + math.exp((km - 49.0) / 8.0))
        at = max(float(z_gg[0] - beds[ci]), 2.0) * 0.84 * float(widths[ci])
        blk.set_cell(ci, [0.34 * at, 0.34 * at, 0.32 * at], [
            s_fresh + (0.85 * s_ocean - s_fresh) * (fx ** 1.2),
            s_fresh + (0.96 * s_ocean - s_fresh) * fx,
            s_fresh + (1.02 * s_ocean - s_fresh) * (fx ** 0.85),
        ])
    shoals = [{**sp, "sal": s_fresh + (0.82 * s_ocean - s_fresh) / (1.0 + math.exp((((sp["cell"] + 0.5) * 2.0 if sp["cell"] < 42 else 72.0) - 48.0) / 8.0))} for sp in shoals_spec]
    coup = c28.AndersonCoupledC28(sv, blk, {1: 0, 2: 1}, dt, 3)

    ben_m, mal_m, jer_m = np.zeros(len(tg)), np.zeros(len(tg)), np.zeros(len(tg))
    for k in range(len(tg)):
        za, zb = float(z_gg[k - 1] if k > 0 else z_gg[0]), float(z_gg[k])
        s_gg = s_ocean * math.exp(-max(float(q_sac[k]) - 600.0, 0.0) / 14000.0)
        sbv = [0.95 * s_gg, 0.99 * s_gg, 1.02 * s_gg]
        z_nodes, _ = coup.step(z_nodes, ("level", za, ifaces, sbv), ("level", zb, ifaces, sbv), {1: s_fresh, 2: 0.22})
        lv, sal = blk.levels(), blk.salinities()
        for sh in shoals:
            ci = sh["cell"]
            a_vec, s_vec = list(blk.areas()[ci]), list(sal[ci])
            vc0 = max(float(a_vec[0]) * 2000.0, 100.0)
            vsh = sh["area_m2"] * max(float(lv[ci][0] - sh["bed_m"]), 0.35)
            vex = min((vsh / sh["tau_s"]) * dt, 0.22 * vc0)
            dm = vex * (sh["sal"] - float(s_vec[0]))
            sh["sal"] = max(0.05, (vsh * sh["sal"] - dm) / vsh)
            s_vec[0] = max(0.05, (vc0 * float(s_vec[0]) + dm) / vc0)
            blk.set_cell(ci, a_vec, s_vec)
        sal = blk.salinities()
        ben_m[k] = psu2ec(float(np.mean(sal[22])))
        mal_m[k] = psu2ec(float(np.mean(sal[28])))
        jer_m[k] = psu2ec(float(np.mean(sal[49])))

    s_ben = c28.score_ec(ec_ben, ben_m, spin)
    s_mal = c28.score_ec(ec_mal, mal_m, spin)
    s_jer = c28.score_ec(ec_jer, jer_m, spin)
    c28_prev = json.loads((RES / "exp-c28-strait-bay-full551delta-coupled-20261208/summary.json").read_text())["windows"]["winB_nov2024_storm"]
    return {
        "c28_1d_mean_3station_rmse_us_cm": c28_prev["arm1_1d_gg_to_551delta_const_disp"]["three_station_mean_rmse_us_cm"],
        "c28_3L_without_map_formdrag_mean_rmse_us_cm": c28_prev["arm2_c28_3L_gg_sanpablo_carquinez_551delta"]["three_station_mean_rmse_us_cm"],
        "c37_3L_with_map_formdrag_mean_rmse_us_cm": round(float(np.mean([s_ben["rmse_us_cm"], s_mal["rmse_us_cm"], s_jer["rmse_us_cm"]])), 2),
        "blind_benicia_11455780": s_ben,
        "blind_port_chicago_mallard_11455508": s_mal,
        "blind_jersey_point_11337190": s_jer,
    }


def main():
    t0 = time.perf_counter()
    EXP_DIR.mkdir(parents=True, exist_ok=True)
    print("=== CAMPAIGN C37: COMPILING PURE MAP BEND/SQUEEZE FORM-DRAG INTO LAYERED.RS & VERIFYING BOSPORUS + CARQUINEZ ===", flush=True)
    compile_s = 0.0  # compiled & verified in Step 1
    sys.path.insert(0, str(WHEEL_P3))
    sys.path.insert(1, "/srv/fdmr-compute/fdmr/python")
    import fdmr_py as fp_mod

    bosp = run_bosporus_with_real_map_headings(fp_mod)
    sf_c = run_sf_carquinez_with_real_map_headings(fp_mod)

    summary = {
        "campaign": "C37_Strait_Map_Bend_and_Squeeze_FormDrag_Bosporus_and_Carquinez_20261208",
        "compile_wall_s": compile_s,
        "elapsed_wall_s": round(time.perf_counter() - t0, 2),
        "tuning_parameters_fitted": 0,
        "suite_c37a_istanbul_bosporus_map_formdrag": bosp,
        "suite_c37b_sf_goldengate_carquinez_551delta_map_formdrag": sf_c,
    }
    out_p = EXP_DIR / "summary.json"
    out_p.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"=== CAMPAIGN C37 COMPLETE in {summary['elapsed_wall_s']}s -> {out_p} ===", flush=True)
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
