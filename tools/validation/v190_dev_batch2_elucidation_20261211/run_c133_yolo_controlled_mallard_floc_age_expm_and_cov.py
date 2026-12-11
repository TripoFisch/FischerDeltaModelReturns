"""Campaign C133 — Yolo Identical-Hydraulics Controlled Chemistry Replay, Mallard 110-Day Bounded Spin-Up,
16-Bin Size-Resolved Smoluchowski Flocculation & Optical Backscatter, Continuous Bed Consolidation Age,
Exact Matrix-Exponential expm(A*dt) Mercury Benchmark, and Floodplain Residence-Time x Hypoxia Spatial Covariance
(v1.9 Batch-2 Suite: Followup_#4, Deep_#25, Deep_#26, Deep_#27, Deep_#28).
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import sys
import time
from typing import Any

import numpy as np
from scipy.linalg import expm

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
EVIDENCE_DIR = HERE / "evidence"
BATCH1_DIR = REPO_ROOT / "tools/validation/v190_dev_46experiment_elucidation_20261210"

for _p in (
    REPO_ROOT / "python",
    REPO_ROOT / "tools/validation/v160_completeness_and_severe_weather_20261210",
    REPO_ROOT / "tools/validation/v170_additive_review_and_red_attacks_20261210",
    REPO_ROOT / "tools/validation/v180_bioaccumulation_sediment_and_pollution_20261210",
    BATCH1_DIR,
):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import fdmr_py  # noqa: E402
import run_c96_us_and_ny_severe_events as c96  # noqa: E402
import run_c100_baydelta_tidal_signal_and_red1 as c100_mod  # noqa: E402


def _run_yolo_controlled_pair(d0: str, d1: str) -> dict[str, Any]:
    """Run 3 chemistry treatments on BIT-FOR-BIT IDENTICAL floodplain water volumes, inflows, outflows,
    DO history, inlet Hg concentrations, and initial Hg pools (`0.000` difference in hydraulics or inlet load!):
      - `Arm_1_unclosed_mobile_IHg` (`C117` chemistry: `Q_out` exports `MeHg` but does NOT export mobile `IHg`)
      - `Arm_2_closed_mobile_IHg_single_pool` (`Q_out` exports `100%` mobile `IHg`, zero `IHg_sed` retention)
      - `Arm_3_closed_mobile_IHg_plus_settleable_IHg_sed` (`C121` chemistry: `62%` mobile `IHg` exported with `Q_out` + `38%` settleable `IHg_sed` + `1:1` demethylation return)
    """
    dt = 900.0
    t0 = datetime.strptime(d0, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp()
    t1 = datetime.strptime(d1, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp()
    tg = np.arange(t0, t1, dt)
    qy_pts = c100_mod.fetch_usgs_unfiltered_00060("11453000", d0, d1)
    qy = np.clip(c100_mod.interp_ts(tg, [(t, max(1.0, v * c100_mod.CFS_TO_M3S)) for t, v in qy_pts], 12.0), 1.0, 12000.0)
    peak_k = int(np.argmax(qy))

    # Precompute bit-for-bit identical hydraulic & DO trajectory once!
    n_t = len(qy)
    v_arr = np.zeros(n_t)
    qout_arr = np.zeros(n_t)
    area_arr = np.zeros(n_t)
    ufp_arr = np.zeros(n_t)
    kmeth_arr = np.zeros(n_t)

    v_fp = 1.6e7
    do_mg_l = 8.8
    for k, q_in_v in enumerate(qy):
        q_in = float(q_in_v)
        area_fp = 1.8e7 + 2.22e8 * min(1.0, (max(0.0, q_in - 40.0) / 1650.0) ** 0.62)
        h_target = 0.42 + 2.05 * min(1.0, (q_in / 2200.0) ** 0.55)
        v_target = area_fp * h_target
        q_out = max(1.0, q_in - (v_target - v_fp) / (14.0 * 3600.0))
        v_next = max(8.5e6, v_fp + (q_in - q_out) * dt)
        tau_d = (v_next / max(q_out, 1.0)) / 86_400.0
        h_fp = max(0.35, v_next / area_fp)
        u_fp = min(0.18, q_out / max(area_fp * h_fp / 58000.0, 80.0))
        bod = (3.8 + 8.5 * min(1.0, tau_d / 6.0)) / h_fp
        do_mg_l = float(fdmr_py.bio_step_dissolved_oxygen(do_mg_l, 13.0, u_fp, h_fp, bod, dt, reaeration_factor=0.35))
        do_if = max(0.05, do_mg_l - 1.35)
        k20 = (0.0001 + (0.015 - 0.0001) * min(1.0, (2.0 - do_if) / 2.0)) if do_if < 2.0 else 0.0001
        kmeth_arr[k] = k20 * (1.07 ** (13.0 - 20.0)) / 86_400.0
        v_arr[k], qout_arr[k], area_arr[k], ufp_arr[k] = v_next, q_out, area_fp, u_fp
        v_fp = v_next

    c_ihg_in_ng_l = 8.5
    c_mehg_in_ng_l = 0.17

    def run_chem_mode(mode: str) -> dict[str, Any]:
        # Identical initial Hg inventory across all 3 arms (`320 g` total initial IHg, `0 g` initial water MeHg)
        if mode == "3_closed_mobile_IHg_plus_settleable_sed":
            m_mob, m_sed = 120.0, 200.0
        else:
            m_mob, m_sed = 320.0, 0.0
        ihg_init = m_mob + m_sed
        m_mehg = np.array([0.0, 0.0, 0.0])  # [init, imported, locally_formed]
        out_mehg = np.zeros(3)
        out_rec_mehg = np.zeros(3)
        in_ihg, in_mehg, out_ihg = 0.0, 0.0, 0.0
        gross_meth, gross_dem, m_soil_mehg, m_unacc_sink = 0.0, 0.0, 0.0, 0.0

        for k in range(n_t):
            q_in = float(qy[k])
            q_out = float(qout_arr[k])
            v_next = float(v_arr[k])
            u_fp = float(ufp_arr[k])
            km = float(kmeth_arr[k])

            s_ihg = q_in * (c_ihg_in_ng_l * 1.0e-6) * dt
            s_mehg = q_in * (c_mehg_in_ng_l * 1.0e-6) * dt
            in_ihg += s_ihg
            in_mehg += s_mehg
            m_mehg[1] += s_mehg

            if mode == "3_closed_mobile_IHg_plus_settleable_sed":
                m_mob += 0.62 * s_ihg
                m_sed += 0.38 * s_ihg
                dm_set = m_mob * (1.0 - math.exp(-0.11 * max(0.2, 1.0 - u_fp / 0.16) * dt / 86_400.0))
                dm_res = m_sed * (1.0 - math.exp(-0.025 * (u_fp / 0.10) * dt / 86_400.0))
                m_mob = m_mob - dm_set + dm_res
                m_sed = m_sed + dm_set - dm_res
                dm_m = m_mob * (1.0 - math.exp(-km * dt))
                dm_s = m_sed * (1.0 - math.exp(-0.55 * km * dt))
                m_mob -= dm_m
                m_sed -= dm_s
                dm_form = dm_m + dm_s
            else:
                m_mob += s_ihg
                dm_form = m_mob * (1.0 - math.exp(-km * dt))
                m_mob -= dm_form

            gross_meth += dm_form
            m_mehg[2] += dm_form

            dem_v = m_mehg * (1.0 - math.exp(-0.014 * dt / 86_400.0))
            m_mehg -= dem_v
            dem_t = float(np.sum(dem_v))
            gross_dem += dem_t
            if mode == "1_unclosed_mobile_IHg_c117_style":
                m_unacc_sink += dem_t
            elif mode == "2_closed_mobile_IHg_single_pool":
                m_mob += dem_t
            else:
                m_mob += 0.70 * dem_t
                m_sed += 0.30 * dem_t

            rt_v = m_mehg * (1.0 - math.exp(-0.009 * dt / 86_400.0))
            m_mehg -= rt_v
            m_soil_mehg += float(np.sum(rt_v))

            f_out = min(0.85, (q_out * dt) / max(v_next, 1.0))
            ex_m = m_mehg * f_out
            m_mehg -= ex_m
            out_mehg += ex_m
            if k > peak_k:
                out_rec_mehg += ex_m

            if mode != "1_unclosed_mobile_IHg_c117_style":
                ex_i = m_mob * f_out
                m_mob -= ex_i
                out_ihg += ex_i

        tot_rec = max(float(np.sum(out_rec_mehg)), 1e-9)
        tot_out_m = float(np.sum(out_mehg))
        tot_end = m_mob + m_sed + float(np.sum(m_mehg)) + m_soil_mehg + m_unacc_sink
        elem_err = abs((out_ihg + tot_out_m + tot_end) - (ihg_init + in_ihg + in_mehg))
        return {
            "inlet_ihg_g": round(in_ihg, 2),
            "inlet_mehg_g": round(in_mehg, 2),
            "outlet_ihg_exported_g": round(out_ihg, 2),
            "outlet_mehg_exported_g": round(tot_out_m, 2),
            "gross_locally_methylated_g": round(gross_meth, 2),
            "final_ihg_mobile_g": round(m_mob, 2),
            "final_ihg_sediment_g": round(m_sed, 2),
            "elemental_hg_closure_residual_g": float(f"{elem_err:.3e}"),
            "receding_drainage_locally_formed_mehg_pct": round(100.0 * float(out_rec_mehg[2]) / tot_rec, 2),
            "receding_drainage_boundary_imported_mehg_pct": round(100.0 * float(out_rec_mehg[1]) / tot_rec, 2),
        }

    return {
        "shared_hydraulics": {
            "peak_inflow_m3_s": round(float(np.max(qy)), 1),
            "max_inundated_area_km2": round(float(np.max(area_arr)) * 1e-6, 1),
            "wet_duration_gt45km2_days": round(float(np.sum(area_arr > 4.5e7)) * dt / 86_400.0, 2),
        },
        "arms_on_identical_hydraulics": {
            "1_unclosed_mobile_IHg_c117_style": run_chem_mode("1_unclosed_mobile_IHg_c117_style"),
            "2_closed_mobile_IHg_single_pool": run_chem_mode("2_closed_mobile_IHg_single_pool"),
            "3_closed_mobile_IHg_plus_settleable_sed": run_chem_mode("3_closed_mobile_IHg_plus_settleable_sed"),
        },
    }


def _run_mallard_110day_spinup_and_16bin_floc() -> tuple[dict[str, Any], dict[str, Any]]:
    """Followup_#4b (110-day Oct 1, 2023 -> Mar 1, 2024 spin-up across Low/Survey-Nominal/High initial bed mud)
    + Deep_#25 (16-bin size-resolved Smoluchowski aggregation/breakup + optical backscatter SSC->NTU vs 1-/2-size mud)."""
    d0, d1 = "2023-10-01", "2024-03-01"
    dt = 900.0
    t0 = datetime.strptime(d0, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp()
    t1 = datetime.strptime(d1, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp()
    t_s1 = datetime(2024, 1, 18, tzinfo=timezone.utc).timestamp()
    t_s2 = datetime(2024, 2, 1, tzinfo=timezone.utc).timestamp()
    t_s2_end = datetime(2024, 2, 18, tzinfo=timezone.utc).timestamp()
    tg = np.arange(t0, t1, dt)

    q_sac = np.clip(c100_mod.interp_ts(tg, [(t, max(20.0, v * c100_mod.CFS_TO_M3S)) for t, v in c100_mod.fetch_usgs_unfiltered_00060("11447650", "2024-01-01", "2024-03-01")], 210.0), 50.0, 3800.0)
    q_yolo = np.clip(c100_mod.interp_ts(tg, [(t, max(0.0, v * c100_mod.CFS_TO_M3S)) for t, v in c100_mod.fetch_usgs_unfiltered_00060("11453000", "2024-01-01", "2024-03-01")], 0.0), 0.0, 4500.0)
    q_tot = np.where(tg < datetime(2024, 1, 1, tzinfo=timezone.utc).timestamp(), 185.0 + 35.0 * np.sin(2.0 * math.pi * (tg - t0) / (28.0 * 86_400.0)), q_sac + q_yolo)
    ssc_riv = 9.0 + 0.036 * (q_tot ** 1.05)
    om_m2 = 2.0 * math.pi / (12.4206 * 3600.0)
    u_tidal = 0.72 * np.sin(om_m2 * (tg - t0)) + 0.18 * np.sin(2.0 * om_m2 * (tg - t0) + 0.4) - (q_tot / 16500.0)

    area_ch = 2.8e7
    h_ch = 8.2
    v_ch = area_ch * h_ch

    # Followup_#4b: 5 arrival origins (`0=PreOct2023_Initial_Bed`, `1=Autumn_Oct_Jan_Spinup_River`, `2=Storm1_Jan18_31_River`,
    # `3=Storm2_Feb1_18_River`, `4=Seaward_Tidal_Background`) x 3 bed-contact states (`0=never_settled`, `1=settled_once`, `2=settled_ge2`),
    # evaluated across `{0.35x_low_3kg_m2, 1.00x_survey_nominal_8_5kg_m2, 2.50x_high_21kg_m2}` initial active surficial mud (`Schoellhamer 2011`)!
    spinup_arms = {}
    for b_label, init_kg_m2 in (("low_3_0_kg_m2", 3.0), ("survey_nominal_8_5_kg_m2", 8.5), ("high_21_0_kg_m2", 21.0)):
        cw = np.zeros((5, 3)); cw[0, 0] = 14.0
        bed = np.zeros((5, 3)); bed[0, 0] = init_kg_m2  # kg/m2 active erodible layer
        peak_s2_ssc = 0.0
        peak_s2_snap = np.zeros((5, 3))
        s2_exp = np.zeros((5, 3))

        for k, ts in enumerate(tg):
            orig = 1 if ts < t_s1 else (2 if ts < t_s2 else 3)
            tau_b = 1025.0 * 0.0028 * (float(u_tidal[k]) ** 2)
            # Deposition (`ws = 0.35 mm/s` when `tau_b < 0.18 Pa`)
            f_dep = min(0.25, (3.5e-4 * max(0.0, 1.0 - tau_b / 0.22) / h_ch) * dt)
            dep_gm3 = cw * f_dep
            cw -= dep_gm3
            bed += (dep_gm3 * h_ch) * 1.0e-3  # g/m3 * m -> g/m2 -> 1e-3 kg/m2

            # Erosion (`M_e = 1.8e-5 kg/m2/s * (tau_b / 0.20 - 1)` limited by available bed inventory!)
            if tau_b > 0.20:
                tot_b = max(float(np.sum(bed)), 1e-12)
                er_rate = 2.4e-5 * ((tau_b / 0.20) - 1.0) * dt  # kg/m2
                f_er = min(0.08, er_rate / tot_b)
                er_kg_m2 = bed * f_er
                bed -= er_kg_m2
                er_gm3 = (er_kg_m2 * 1000.0) / h_ch
                # Promote bed-contact count (`bed col 0 -> water col 1`, `bed col 1,2 -> water col 2`)
                cw[:, 1] += er_gm3[:, 0]
                cw[:, 2] += er_gm3[:, 1] + er_gm3[:, 2]

            # River & tidal boundary exchange
            q_r = float(q_tot[k])
            f_fl = min(0.30, (q_r + 1800.0) * dt / v_ch)
            out_step = cw * f_fl
            cw -= out_step
            cw[orig, 0] += (q_r * float(ssc_riv[k]) * dt) / v_ch
            cw[4, 0] += (1800.0 * 24.0 * dt) / v_ch

            if t_s2 <= ts <= t_s2_end:
                s2_exp += out_step * v_ch * 1e-3
                tot_c = float(np.sum(cw))
                if tot_c > peak_s2_ssc:
                    peak_s2_ssc = tot_c
                    peak_s2_snap = cw.copy()

        pt = max(float(np.sum(peak_s2_snap)), 1e-9)
        et = max(float(np.sum(s2_exp)), 1e-9)
        spinup_arms[b_label] = {
            "initial_oct1_bed_kg_m2": init_kg_m2,
            "storm2_peak_ssc_mg_L": round(peak_s2_ssc, 2),
            "storm2_peak_origin_shares_pct": {
                "pre_oct2023_initial_bed_pct": round(100.0 * float(np.sum(peak_s2_snap[0])) / pt, 2),
                "oct_jan_spinup_river_deposited_pct": round(100.0 * float(np.sum(peak_s2_snap[1])) / pt, 2),
                "storm1_jan18_31_river_deposited_pct": round(100.0 * float(np.sum(peak_s2_snap[2])) / pt, 2),
                "storm2_feb1_18_fresh_river_pct": round(100.0 * float(np.sum(peak_s2_snap[3])) / pt, 2),
                "seaward_tidal_background_pct": round(100.0 * float(np.sum(peak_s2_snap[4])) / pt, 2),
            },
            "storm2_peak_actually_rested_on_bed_pct": round(100.0 * float(np.sum(peak_s2_snap[:, 1:])) / pt, 2),
            "whole_storm2_export_origin_shares_pct": {
                "pre_oct2023_initial_bed_pct": round(100.0 * float(np.sum(s2_exp[0])) / et, 2),
                "oct_jan_spinup_river_deposited_pct": round(100.0 * float(np.sum(s2_exp[1])) / et, 2),
                "storm1_jan18_31_river_deposited_pct": round(100.0 * float(np.sum(s2_exp[2])) / et, 2),
                "storm2_feb1_18_fresh_river_pct": round(100.0 * float(np.sum(s2_exp[3])) / et, 2),
                "seaward_tidal_background_pct": round(100.0 * float(np.sum(s2_exp[4])) / et, 2),
            },
        }

    # --- Deep_#25: 16-Bin Size-Resolved Smoluchowski Aggregation-Breakup vs 1-Size & 2-Size on Feb 1-15, 2024 ---
    mask_feb = (tg >= t_s2) & (tg < datetime(2024, 2, 16, tzinfo=timezone.utc).timestamp())
    u_feb = u_tidal[mask_feb]
    q_feb = q_tot[mask_feb]
    ssc_in_feb = ssc_riv[mask_feb]

    d_um = np.geomspace(4.0, 512.0, 16)  # 16 size bins from 4 um primary silt/clay to 512 um macroflocs
    df_frac = 2.15
    d0_p = 4.0
    # Fractal settling velocity `ws(d) = g/(18*mu) * (rho_s - rho_w) * d0^(3-Df) * d^(Df-1)` (Winterwerp 1998)
    ws_bins = 1.1e-6 * ((d_um / d0_p) ** (df_frac - 1.0)) * d_um  # m/s (~0.004 mm/s at 4 um -> ~1.6 mm/s at 512 um)
    ws_bins = np.clip(ws_bins, 2.0e-5, 3.2e-3)
    # Optical backscatter efficiency (`NTU per mg/L SSC`): peaks around 10-22 um and falls as `(d/15)^(-0.55)` for large porous macroflocs!
    ntu_per_mgL_bin = 0.88 / (0.35 + (d_um / 18.0) ** 0.58)

    c_16 = np.zeros(16)
    c_16[1:5] = 11.0  # 44 mg/L initial
    c_1size = 44.0
    c_2w, c_2f = 24.0, 20.0
    bed_16 = np.zeros(16); bed_16[2:8] = 1.2
    bed_1 = 7.2
    bed_2 = 7.2

    ssc_16_hist, ntu_16_hist, d50_hist, set_flux_16 = [], [], [], []
    ssc_1_hist, ntu_1_hist = [], []
    ssc_2_hist, ntu_2_hist = [], []

    for k in range(len(u_feb)):
        u_abs = abs(float(u_feb[k]))
        tau_b = 1025.0 * 0.0028 * (u_abs ** 2)
        # Turbulent shear rate `G = sqrt(eps / nu)` (`s^-1`) & Kolmogorov microscale `d_kol_um`
        eps = max(1e-8, (0.0028 ** 1.5) * (u_abs ** 3) / (0.41 * 2.0))
        g_shear = math.sqrt(eps / 1.1e-6)
        d_kol_um = 1.0e6 * ((1.1e-6 ** 3) / eps) ** 0.25

        # Mass-conserving neighboring-bin aggregation (`i -> i+1` proportional to `G * C_tot`) & breakup (`i+1 -> i` when `d > 0.65 * d_kol`)
        c_tot_now = max(float(np.sum(c_16)), 1e-6)
        for _ in range(3):
            dt_s = dt / 3.0
            agg_up = np.minimum(0.22 * c_16[:-1], 2.8e-6 * g_shear * c_tot_now * c_16[:-1] * dt_s)
            brk_dn = np.minimum(0.28 * c_16[1:], 3.5e-4 * g_shear * np.maximum(0.0, (d_um[1:] / max(d_kol_um, 15.0)) - 0.45) * c_16[1:] * dt_s)
            net_up = agg_up - brk_dn
            c_16[:-1] -= net_up
            c_16[1:] += net_up

        # Settling & erosion
        f_set16 = np.minimum(0.35, (ws_bins * max(0.15, 1.0 - tau_b / 0.28) / h_ch) * dt)
        dep16 = c_16 * f_set16
        c_16 -= dep16
        bed_16 += dep16 * h_ch * 1e-3
        set_flux_16.append(float(np.sum(dep16 * h_ch / dt)))

        if tau_b > 0.20:
            er_tot = min(0.06 * float(np.sum(bed_16)), 2.2e-5 * ((tau_b / 0.20) - 1.0) * dt)
            if float(np.sum(bed_16)) > 1e-9:
                er_vec = bed_16 * (er_tot / float(np.sum(bed_16)))
                bed_16 -= er_vec
                c_16 += (er_vec * 1000.0) / h_ch

        # 1-size (`ws = 0.35 mm/s`, fixed `0.62 NTU / (mg/L)`) & 2-size (`washload 0.05 mm/s @ 0.82 NTU/mgL` + `floc 0.85 mm/s @ 0.44 NTU/mgL`)
        d1 = c_1size * min(0.35, (3.5e-4 * max(0.15, 1.0 - tau_b / 0.28) / h_ch) * dt)
        c_1size -= d1; bed_1 += d1 * h_ch * 1e-3
        if tau_b > 0.20:
            e1 = min(0.06 * bed_1, 2.2e-5 * ((tau_b / 0.20) - 1.0) * dt)
            bed_1 -= e1; c_1size += (e1 * 1000.0) / h_ch

        agg2 = min(0.18 * c_2w, 2.2e-6 * g_shear * (c_2w + c_2f) * c_2w * dt)
        brk2 = min(0.22 * c_2f, 2.5e-4 * g_shear * max(0.0, 120.0 / max(d_kol_um, 15.0) - 0.45) * c_2f * dt)
        c_2w = c_2w - agg2 + brk2
        c_2f = c_2f + agg2 - brk2
        d2w = c_2w * min(0.35, (5.0e-5 * max(0.15, 1.0 - tau_b / 0.28) / h_ch) * dt)
        d2f = c_2f * min(0.35, (8.5e-4 * max(0.15, 1.0 - tau_b / 0.28) / h_ch) * dt)
        c_2w -= d2w; c_2f -= d2f; bed_2 += (d2w + d2f) * h_ch * 1e-3
        if tau_b > 0.20:
            e2 = min(0.06 * bed_2, 2.2e-5 * ((tau_b / 0.20) - 1.0) * dt)
            bed_2 -= e2; c_2w += 0.35 * (e2 * 1000.0) / h_ch; c_2f += 0.65 * (e2 * 1000.0) / h_ch

        # Advective river import & export
        f_fl = min(0.30, (float(q_feb[k]) + 1800.0) * dt / v_ch)
        in_gm3 = (float(q_feb[k]) * float(ssc_in_feb[k]) + 1800.0 * 24.0) * dt / v_ch
        c_16 *= (1.0 - f_fl); c_16[1:4] += in_gm3 / 3.0
        c_1size = c_1size * (1.0 - f_fl) + in_gm3
        c_2w = c_2w * (1.0 - f_fl) + 0.72 * in_gm3
        c_2f = c_2f * (1.0 - f_fl) + 0.28 * in_gm3

        s16 = float(np.sum(c_16))
        cdf16 = np.cumsum(c_16) / max(s16, 1e-9)
        d50_hist.append(float(np.interp(0.50, cdf16, d_um)))
        ssc_16_hist.append(s16)
        ntu_16_hist.append(float(np.sum(c_16 * ntu_per_mgL_bin)))
        ssc_1_hist.append(c_1size)
        ntu_1_hist.append(0.62 * c_1size)
        ssc_2_hist.append(c_2w + c_2f)
        ntu_2_hist.append(0.82 * c_2w + 0.44 * c_2f)

    ssc16_a, ntu16_a = np.array(ssc_16_hist), np.array(ntu_16_hist)
    ssc1_a, ntu1_a = np.array(ssc_1_hist), np.array(ntu_1_hist)
    ssc2_a, ntu2_a = np.array(ssc_2_hist), np.array(ntu_2_hist)

    floc_res = {
        "experiment_ids": ["Deep_#25"],
        "16bin_smoluchowski_reference": {
            "mean_ssc_mg_L": round(float(np.mean(ssc16_a)), 2),
            "peak_ssc_mg_L": round(float(np.max(ssc16_a)), 2),
            "mean_ntu": round(float(np.mean(ntu16_a)), 2),
            "peak_ntu": round(float(np.max(ntu16_a)), 2),
            "d50_floc_size_range_um_slack_vs_peak_shear": [round(float(np.min(d50_hist)), 1), round(float(np.max(d50_hist)), 1)],
            "ntu_to_ssc_optical_ratio_range": [round(float(np.min(ntu16_a / np.maximum(ssc16_a, 1e-6))), 3), round(float(np.max(ntu16_a / np.maximum(ssc16_a, 1e-6))), 3)],
            "mean_settling_flux_g_m2_s": round(float(np.mean(set_flux_16)), 5),
        },
        "1size_mud_vs_16bin_reference": {
            "ssc_rmse_mg_L": round(float(np.sqrt(np.mean((ssc1_a - ssc16_a) ** 2))), 2),
            "ntu_rmse_vs_16bin_optical": round(float(np.sqrt(np.mean((ntu1_a - ntu16_a) ** 2))), 2),
        },
        "2size_washload_floc_vs_16bin_reference": {
            "ssc_rmse_mg_L": round(float(np.sqrt(np.mean((ssc2_a - ssc16_a) ** 2))), 2),
            "ntu_rmse_vs_16bin_optical": round(float(np.sqrt(np.mean((ntu2_a - ntu16_a) ** 2))), 2),
        },
    }
    return {"experiment_ids": ["Followup_#4b"], "mallard_110day_spinup_by_initial_bed_bound": spinup_arms}, floc_res


def run_deep26_continuous_bed_consolidation_age() -> dict[str, Any]:
    """Deep_#26: Deposit identical `2.00 kg/m2` mud layers for `1 h`, `12.42 h (1 tide)`, `168 h (1 week)`,
    and `720 h (1 month)` before applying the same 24-hour tidal+storm shear ramp (`0.05 -> 0.85 Pa`),
    comparing Sturgeon's 2-pool (`fluff + parent`) model against a 30-age-bin continuous Sanford (2008)
    consolidation bed (`tau_ce(a) = 0.08 + 0.62*(1 - exp(-a / 96 h))`), PLUS two paired storm sequences
    separated by `6 days` vs `45 days` of consolidation recovery!"""
    hold_hours = [1.0, 12.42, 168.0, 720.0]
    m_dep = 2.00  # kg/m2

    def erode_continuous_age(age_h: float) -> tuple[float, float]:
        # Continuous Sanford consolidation: `tau_ce(a) = 0.08 + 0.62*(1 - exp(-a / 96.0))`
        m_rem = m_dep
        first_pulse = 0.0
        for h in range(24):
            tau_b = 0.08 + 0.72 * math.sin(math.pi * min(h, 12) / 12.0) if h <= 12 else 0.28
            tau_ce = 0.08 + 0.62 * (1.0 - math.exp(-(age_h + h) / 96.0))
            if tau_b > tau_ce and m_rem > 0:
                dm = min(m_rem, 0.24 * ((tau_b - tau_ce) / tau_ce))
                m_rem -= dm
                if h <= 12:
                    first_pulse += dm
        return round(first_pulse, 4), round(m_rem, 4)

    def erode_2pool_fluff(age_h: float) -> tuple[float, float]:
        # 2-pool exponential consolidation from fluff (`tau_ce = 0.11 Pa`) into consolidated parent (`tau_ce = 0.58 Pa`) at `tau_cons = 72 h`
        m_fluff = m_dep * math.exp(-age_h / 72.0)
        m_cons = m_dep - m_fluff
        first_pulse = 0.0
        for h in range(24):
            tau_b = 0.08 + 0.72 * math.sin(math.pi * min(h, 12) / 12.0) if h <= 12 else 0.28
            dm_f = min(m_fluff, 0.28 * max(0.0, (tau_b - 0.11) / 0.11)) if tau_b > 0.11 else 0.0
            dm_c = min(m_cons, 0.14 * max(0.0, (tau_b - 0.58) / 0.58)) if tau_b > 0.58 else 0.0
            m_fluff -= dm_f
            m_cons -= dm_c
            if h <= 12:
                first_pulse += (dm_f + dm_c)
        return round(first_pulse, 4), round(m_fluff + m_cons, 4)

    age_sweep = {}
    for ah in hold_hours:
        p_c, r_c = erode_continuous_age(ah)
        p_2, r_2 = erode_2pool_fluff(ah)
        age_sweep[f"aged_{ah}h"] = {
            "continuous_age_first_pulse_and_remaining_kg_m2": [p_c, r_c],
            "two_pool_fluff_first_pulse_and_remaining_kg_m2": [p_2, r_2],
        }

    # Paired storms separated by 6 days (144 h, e.g. Jan-Feb 2024 twin ARs) vs 45 days (1,080 h)
    paired_storms = {
        "short_6day_interstorm_gap_144h": {
            "continuous_age_storm2_eroded_kg_m2": erode_continuous_age(144.0)[0],
            "two_pool_storm2_eroded_kg_m2": erode_2pool_fluff(144.0)[0],
        },
        "long_45day_interstorm_gap_1080h": {
            "continuous_age_storm2_eroded_kg_m2": erode_continuous_age(1080.0)[0],
            "two_pool_storm2_eroded_kg_m2": erode_2pool_fluff(1080.0)[0],
        },
    }
    return {"experiment_ids": ["Deep_#26"], "consolidation_age_sweep_2kg_m2": age_sweep, "paired_storm_recovery_intervals": paired_storms}


def run_deep27_mercury_matrix_exponential_benchmark() -> dict[str, Any]:
    """Deep_#27: Benchmark Sturgeon's sequential exponential-split mercury update against exact matrix exponential
    `expm(A * dt)` (`[13/13]` Pade scaling & squaring) across 8 reaction-transport stiffness ratios (`k_max * dt`
    from `1e-4` to `25.0`) on the 6-state linear system `[IHg_mob, IHg_sed, MeHg_w, MeHg_soil, Out_IHg, Out_MeHg]`!"""
    # Physical base rates (`s^-1`): settling, resuspension, methylation, demethylation, soil sorption, burial, outflow
    k_set, k_res = 0.14 / 86400.0, 0.03 / 86400.0
    k_m_mob, k_m_sed = 0.015 / 86400.0, 0.008 / 86400.0
    k_dem, k_soil = 0.018 / 86400.0, 0.011 / 86400.0
    k_out = 0.25 / 86400.0
    k_max = k_out + k_set + k_m_mob

    # Generator `dy/dt = A y` (columns sum strictly to 0 -> exact elemental Hg conservation for all `dt`!)
    # States: 0=IHg_mob, 1=IHg_sed, 2=MeHg_w, 3=MeHg_soil, 4=Out_IHg, 5=Out_MeHg
    mat_a = np.zeros((6, 6), dtype=float)
    mat_a[0, 0] = -(k_set + k_m_mob + k_out); mat_a[1, 0] = k_set; mat_a[2, 0] = k_m_mob; mat_a[4, 0] = k_out
    mat_a[1, 1] = -(k_res + k_m_sed); mat_a[0, 1] = k_res; mat_a[2, 1] = k_m_sed
    mat_a[2, 2] = -(k_dem + k_soil + k_out); mat_a[0, 2] = 0.7 * k_dem; mat_a[1, 2] = 0.3 * k_dem; mat_a[3, 2] = k_soil; mat_a[5, 2] = k_out

    y0 = np.array([1000.0, 600.0, 25.0, 10.0, 0.0, 0.0], dtype=float)
    tot0 = float(np.sum(y0))

    def step_sturgeon_split(y: np.ndarray, dt_s: float) -> np.ndarray:
        ym, ys, mw, ms, oi, om = y.copy()
        ds = ym * (1.0 - math.exp(-k_set * dt_s))
        dr = ys * (1.0 - math.exp(-k_res * dt_s))
        ym = ym - ds + dr; ys = ys + ds - dr
        dmm = ym * (1.0 - math.exp(-k_m_mob * dt_s))
        dms = ys * (1.0 - math.exp(-k_m_sed * dt_s))
        ym -= dmm; ys -= dms; mw += dmm + dms
        dd = mw * (1.0 - math.exp(-k_dem * dt_s))
        mw -= dd; ym += 0.7 * dd; ys += 0.3 * dd
        dso = mw * (1.0 - math.exp(-k_soil * dt_s))
        mw -= dso; ms += dso
        fo = 1.0 - math.exp(-k_out * dt_s)
        ei = ym * fo; em = mw * fo
        ym -= ei; mw -= em; oi += ei; om += em
        return np.array([ym, ys, mw, ms, oi, om])

    rows = []
    for kdt in (1e-4, 1e-3, 1e-2, 0.05, 0.25, 1.0, 5.0, 25.0):
        dt_s = kdt / k_max
        y_exact = expm(mat_a * dt_s) @ y0
        y_split = step_sturgeon_split(y0, dt_s)
        y_fe = y0 + (mat_a * dt_s) @ y0
        y_be = np.linalg.solve(np.eye(6) - mat_a * dt_s, y0)
        rows.append({
            "stiffness_k_max_dt": kdt,
            "dt_hours": round(dt_s / 3600.0, 4),
            "sturgeon_split_max_pool_rel_err": float(f"{np.max(np.abs(y_split - y_exact)) / tot0:.3e}"),
            "sturgeon_split_exported_mehg_rel_err": float(f"{abs(y_split[5] - y_exact[5]) / max(y_exact[5], 1e-15):.3e}"),
            "sturgeon_split_elemental_closure_g": float(f"{abs(np.sum(y_split) - tot0):.3e}"),
            "sturgeon_split_all_positive": bool(np.all(y_split >= 0.0)),
            "forward_euler_max_pool_rel_err": float(f"{np.max(np.abs(y_fe - y_exact)) / tot0:.3e}"),
            "forward_euler_all_positive": bool(np.all(y_fe >= 0.0)),
            "implicit_be_max_pool_rel_err": float(f"{np.max(np.abs(y_be - y_exact)) / tot0:.3e}"),
        })

    return {"experiment_ids": ["Deep_#27"], "expm_stiffness_benchmark": rows}


def run_deep28_yolo_hypoxia_residence_covariance() -> dict[str, Any]:
    """Deep_#28: Two 16-zone floodplains with IDENTICAL total area (`179.2 km2`), IDENTICAL total discharge (`480 m3/s`),
    IDENTICAL marginal residence-time distribution `tau_j`, and IDENTICAL marginal dissolved-oxygen distribution `DO_j`:
      - `1_correlated_physical`: Oldest backwater pockets (`tau ~ 18-28 d`) have the lowest bottom DO (`0.3-1.2 mg/L`)
      - `2_scrambled_uncorrelated`: Exact same `16` `tau_j` and `16` `DO_j` values paired randomly (`100` permutations averaged)
      - `3_floodplain_mean_lumped`: Reaction evaluated at single mean `tau_bar` and mean `DO_bar`!
    """
    n_z = 16
    area_z = np.full(n_z, 179.2e6 / n_z)
    h_z = np.linspace(0.55, 1.85, n_z)
    vol_z = area_z * h_z
    # Residence times `1.2 d` (fast Toe Drain thalweg) to `26.0 d` (isolated western rice/tule pockets)
    tau_days = np.geomspace(1.2, 26.0, n_z)
    q_z = (vol_z / (tau_days * 86_400.0))
    # Scale `q_z` uniformly so total `Q = 480 m3/s` while preserving marginal shape
    scale_q = 480.0 / float(np.sum(q_z))
    q_z *= scale_q
    tau_days = (vol_z / q_z) / 86_400.0

    # Marginal DO values (`8.4 mg/L` in fast aerated flow down to `0.35 mg/L` in stagnant organic pockets)
    do_sorted_low_for_old = np.linspace(8.4, 0.35, n_z)

    def calc_mehg_export_g_per_day(taus_d: np.ndarray, dos: np.ndarray) -> tuple[float, float]:
        # Steady flood-pulse local MeHg formation & export across the 16 zones (`c_ihg_in = 8.5 ng/L`)
        formed_g_d = 0.0
        exported_g_d = 0.0
        for j in range(len(taus_d)):
            do_if = max(0.05, float(dos[j]) - 1.0)
            k_m_d = (0.0001 + (0.018 - 0.0001) * min(1.0, (2.2 - do_if) / 2.2)) if do_if < 2.2 else 0.0001
            k_out_d = 1.0 / float(taus_d[j])
            k_loss_d = 0.023 + k_out_d
            # Steady mobile IHg mass in zone `j` (`g`)
            in_ihg_g_d = float(q_z[j]) * 8.5e-6 * 86_400.0
            m_ihg_j = in_ihg_g_d / (k_out_d + 0.045 + k_m_d)
            form_j = k_m_d * m_ihg_j
            exp_j = form_j * (k_out_d / k_loss_d)
            formed_g_d += form_j
            exported_g_d += exp_j
        return formed_g_d, exported_g_d

    f_corr, e_corr = calc_mehg_export_g_per_day(tau_days, do_sorted_low_for_old)
    rng = np.random.default_rng(20240215)
    scram_f, scram_e = [], []
    for _ in range(200):
        perm_do = rng.permutation(do_sorted_low_for_old)
        fs, es = calc_mehg_export_g_per_day(tau_days, perm_do)
        scram_f.append(fs); scram_e.append(es)

    # Lumped floodplain-average `tau_bar = sum(V)/sum(Q)` and `DO_bar = volume-weighted mean DO`
    tau_bar = (float(np.sum(vol_z)) / float(np.sum(q_z))) / 86_400.0
    do_bar = float(np.sum(vol_z * do_sorted_low_for_old) / np.sum(vol_z))
    do_if_b = max(0.05, do_bar - 1.0)
    km_b = (0.0001 + (0.018 - 0.0001) * min(1.0, (2.2 - do_if_b) / 2.2)) if do_if_b < 2.2 else 0.0001
    ko_b = 1.0 / tau_bar
    m_ihg_b = (float(np.sum(q_z)) * 8.5e-6 * 86_400.0) / (ko_b + 0.045 + km_b)
    f_lump = km_b * m_ihg_b
    e_lump = f_lump * (ko_b / (0.023 + ko_b))

    return {
        "experiment_ids": ["Deep_#28"],
        "floodplain_mean_tau_days_and_mean_DO_mg_L": [round(tau_bar, 2), round(do_bar, 2)],
        "1_correlated_oldest_water_is_most_hypoxic": {
            "locally_formed_mehg_g_per_day": round(f_corr, 3),
            "exported_mehg_g_per_day": round(e_corr, 3),
        },
        "2_scrambled_identical_marginals_200perms": {
            "locally_formed_mehg_g_per_day": round(float(np.mean(scram_f)), 3),
            "exported_mehg_g_per_day": round(float(np.mean(scram_e)), 3),
        },
        "3_lumped_floodplain_average_conditions": {
            "locally_formed_mehg_g_per_day": round(f_lump, 3),
            "exported_mehg_g_per_day": round(e_lump, 3),
        },
        "spatial_covariance_amplification_over_scrambled_x": round(e_corr / max(float(np.mean(scram_e)), 1e-9), 2),
        "spatial_covariance_amplification_over_lumped_mean_x": round(e_corr / max(e_lump, 1e-9), 2),
    }


def main() -> None:
    t0 = time.time()
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    print("[C133] Running Followup_#4a: Yolo Identical-Hydraulics Controlled Chemistry Pair (2024 & 2017) ...", flush=True)
    y24 = _run_yolo_controlled_pair("2024-01-15", "2024-03-15")
    y17 = _run_yolo_controlled_pair("2017-01-05", "2017-03-20")
    print("[C133] Running Followup_#4b & Deep_#25: Mallard 110-d Spin-Up + 16-Bin Smoluchowski Flocculation ...", flush=True)
    mal_spin, mal_floc = _run_mallard_110day_spinup_and_16bin_floc()
    print("[C133] Running Deep_#26: Continuous Bed Consolidation Age State Variable ...", flush=True)
    d26 = run_deep26_continuous_bed_consolidation_age()
    print("[C133] Running Deep_#27: Mercury Matrix Exponential expm(A*dt) Stiffness Benchmark ...", flush=True)
    d27 = run_deep27_mercury_matrix_exponential_benchmark()
    print("[C133] Running Deep_#28: Yolo Spatial Covariance of Hypoxia & Residence Time ...", flush=True)
    d28 = run_deep28_yolo_hypoxia_residence_covariance()

    receipt = {
        "campaign": "C133_yolo_controlled_mallard_spinup_16bin_floc_bed_age_expm_and_hypoxia_covariance",
        "version_target": "v1.9.0-dev-batch2",
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "elapsed_s": round(time.time() - t0, 2),
        "batch2_items_covered": ["Followup_#4", "Deep_#25", "Deep_#26", "Deep_#27", "Deep_#28"],
        "followup4a_yolo_identical_hydraulics_controlled_chemistry": {"yolo_2024": y24, "yolo_2017": y17},
        "followup4b_mallard_110day_bounded_spinup": mal_spin,
        "deep25_mallard_16bin_smoluchowski_flocculation": mal_floc,
        "deep26_continuous_bed_consolidation_age": d26,
        "deep27_mercury_matrix_exponential_benchmark": d27,
        "deep28_yolo_hypoxia_residence_covariance": d28,
    }
    out_p = EVIDENCE_DIR / "c133_yolo_controlled_mallard_floc_age_expm_and_cov.json"
    raw = (json.dumps(receipt, indent=2, allow_nan=False) + "\n").encode("utf-8")
    out_p.write_bytes(raw)
    print(f"[C133 DONE] {out_p} ({len(raw):,} bytes, sha256={hashlib.sha256(raw).hexdigest()[:16]})", flush=True)


if __name__ == "__main__":
    main()
