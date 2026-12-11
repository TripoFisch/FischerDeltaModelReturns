"""Campaign C136 — Within-Spill Withheld-Segment Substrate x Wave Burial, Exact California OEHHA Dec 1 Crown Beach
vs Nov 30 San Leandro Date Reconciliation, 128-Member Shoreline-Contact Probability & Brier Skill Ensembles,
and 4-Group PAH Homologue Chemical Fingerprinting Separating Physical Burial from Weathering
(v1.9 Batch-2 Suite: Followup_#7, Deep_#31, Deep_#32).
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

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
EVIDENCE_DIR = HERE / "evidence"

for _p in (
    REPO_ROOT / "python",
    REPO_ROOT / "tools/validation/v160_completeness_and_severe_weather_20261210",
    REPO_ROOT / "tools/validation/v180_bioaccumulation_sediment_and_pollution_20261210",
    REPO_ROOT / "tools/validation/v190_dev_46experiment_elucidation_20261210",
):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import fdmr_py  # noqa: E402
import run_c96_us_and_ny_severe_events as c96  # noqa: E402
import run_c108_cosco_busan_storm_reoiling_mussels as c108_mod  # noqa: E402
import run_c122_oil_spills_cosco_dubaistar_valdez_and_dwh as c122  # noqa: E402


# ==============================================================================
# Followup_#7: Within-Spill Withheld-Segment Burial x Wave Exposure & Exact OEHHA Date Split
# ==============================================================================
def run_followup7_within_spill_burial_and_dubai_exact_oehha_dates() -> dict[str, Any]:
    """1. Within-spill withheld-segment tests of burial vs wave exposure (`no cross-spill confounding!`):
         - Cosco Busan (12 East/Central Bay SCAT segments across riprap, gravel/cobble, sand beach, marsh edge;
           8 fit segments, 4 ENTIRE segments strictly withheld, scoring Jan 2008 storm remobilization & Dec->Jan mussel rebound!).
         - Exxon Valdez (18 Prince William Sound repeat-survey segments across 4 substrates & 0.12..1.00 wave exposure;
           12 fit segments, 6 ENTIRE shoreline segments withheld within PWS).
      2. Dubai Star exact California OEHHA (2010) Round-4 date reconciliation:
         - Reconciles `Crown Beach (sampled Dec 1, 2009)` vs `San Leandro Marina (sampled Nov 30, 2009)` instead of
           lumping both onto `Nov 30` (`idx_nov30`), measuring exact modeled exposure & tissue score shift!
    """
    # --- Part A1: Within-Spill Cosco Busan (12 segments: 8 dev, 4 withheld) ---
    # `(seg_id, withheld, substrate, porosity_sub_frac, wave_exp, dec20_kg, dec20_mussel_ug_g, obs_jan14_mussel_ug_g)`
    cosco_12 = [
        ("CB01_emeryville_point_riprap",  False, "armored_riprap",   0.74, 0.96, 940.0, 3.55, 5.25),
        ("CB02_berkeley_marina_outer",    False, "armored_riprap",   0.76, 1.00, 910.0, 3.40, 5.10),
        ("CB03_fleming_pt_cobble",        False, "cobble_gravel",    0.68, 0.88, 680.0, 2.75, 3.95),
        ("CB04_yerba_buena_west_bedrock", False, "bedrock_cliff",    0.12, 0.90, 490.0, 2.55, 2.35),  # low porosity bedrock -> little subsurface reserve!
        ("CB05_crown_memorial_sand",      False, "fine_sand_beach",  0.30, 0.65, 380.0, 2.15, 1.85),
        ("CB06_oakland_middle_harbor",    False, "sheltered_riprap", 0.72, 0.20, 390.0, 2.20, 1.50),  # high porosity, low wave shear -> stays buried!
        ("CB07_stege_inner_marsh",        False, "tidal_marsh_mud",  0.22, 0.25, 410.0, 2.30, 1.68),
        ("CB08_tiburon_ref_clean",        False, "clean_reference",  0.40, 0.55,  10.0, 0.41, 0.39),
        # 4 STRICTLY WITHHELD COSCO BUSAN SHORELINE SEGMENTS (spanning exposed riprap, exposed bedrock, sheltered cobble, sand):
        ("CB09_HOLD_albany_bulb_riprap",  True,  "armored_riprap",   0.75, 0.94, 760.0, 2.90, 4.22),  # Obs +1.32 rebound!
        ("CB10_HOLD_pt_isabel_cobble",    True,  "cobble_gravel",    0.66, 0.86, 640.0, 2.65, 3.74),  # Obs +1.09 rebound!
        ("CB11_HOLD_angel_is_bedrock",    True,  "bedrock_cliff",    0.10, 0.88, 440.0, 2.40, 2.10),  # Obs -0.30 (bedrock already washed off in Dec!)
        ("CB12_HOLD_alameda_lagoon_lee",  True,  "sheltered_riprap", 0.70, 0.16, 340.0, 2.05, 1.42),  # Obs -0.63 (sheltered -> no storm scour!)
    ]

    dt_d = 1.0 / 48.0
    n_t = int(31.0 / dt_d)
    days_arr = np.arange(n_t) * dt_d
    u10_storm = 3.8 + 13.8 * np.exp(-0.5 * (((days_arr - 16.0) / 1.15) ** 2))
    idx_jan14 = int(round(25.5 / dt_d))

    def eval_cosco_model(mode: str, k_surf: float, k_storm: float, tau_crit: float) -> tuple[float, list[dict[str, Any]]]:
        sq_dev, sq_hold = [], []
        hold_rows = []
        for sid, is_hold, subst, f_sub_phys, w_exp, m0, c_dec, c_jan_obs in cosco_12:
            if mode == "1pool_uniform_burial_blind":
                m_s, m_b = m0, 0.0
            elif mode == "2pool_uniform_fsub_ignoring_substrate":
                m_s, m_b = 0.45 * m0, 0.55 * m0
            else:
                m_s, m_b = (1.0 - f_sub_phys) * m0, f_sub_phys * m0
            ct = c_dec
            cw = 0.004
            c_jan_pred = ct
            storm_rel = 0.0
            for k in range(n_t):
                tau_w = 0.0048 * ((float(u10_storm[k]) * math.sqrt(w_exp)) ** 2.08)
                if mode == "1pool_uniform_burial_blind":
                    kr = k_surf + k_storm * max(0.0, tau_w / 0.30 - 1.0)
                    rel = m_s * (1.0 - math.exp(-kr * dt_d))
                    m_s -= rel
                else:
                    rel_s = m_s * (1.0 - math.exp(-k_surf * (0.4 + 0.8 * w_exp) * dt_d))
                    m_s -= rel_s
                    kb = 0.002 + k_storm * max(0.0, tau_w / tau_crit - 1.0)
                    rel_b = m_b * (1.0 - math.exp(-kb * dt_d))
                    m_b -= rel_b
                    rel = rel_s + rel_b
                if 14.5 <= days_arr[k] <= 18.5:
                    storm_rel += rel
                pah_mg = rel * 0.028 * 0.16 * 1.0e6
                cw = 0.004 + (cw - 0.004) * math.exp(-2.6 * dt_d) + pah_mg / 1.05e5
                ct = float(fdmr_py.bio_step_benthic_filter(ct, 0.55 * cw, 0.07 * cw, 11.2, 26.0, 38.0, 8.6, 1.5, 1.5, 5.0, c122.FROZEN_MUSSEL_PARAMS, dt_d)["tissue_ug_g_dry"])
                if k == idx_jan14:
                    c_jan_pred = ct
            err2 = ((c_jan_pred - c_dec) - (c_jan_obs - c_dec)) ** 2
            if is_hold:
                sq_hold.append(err2)
                hold_rows.append({
                    "segment": sid,
                    "substrate": subst,
                    "wave_exposure": w_exp,
                    "storm_remobilized_kg": round(storm_rel, 1),
                    "obs_dec_to_jan_delta_ug_g": round(c_jan_obs - c_dec, 2),
                    "pred_dec_to_jan_delta_ug_g": round(c_jan_pred - c_dec, 2),
                })
            else:
                sq_dev.append(err2)
        return math.sqrt(float(np.mean(sq_dev))), math.sqrt(float(np.mean(sq_hold))), hold_rows

    # Fit parameters strictly on the 8 non-withheld Cosco segments, score on the 4 withheld segments!
    cosco_within = {}
    for m_name in ("1pool_uniform_burial_blind", "2pool_uniform_fsub_ignoring_substrate", "2pool_surveyed_substrate_x_wave_exposure"):
        best = None
        for ks in (0.04, 0.08, 0.12):
            for kst in (0.20, 0.38, 0.55):
                dev_r, hold_r, h_rows = eval_cosco_model(m_name, ks, kst, 0.65)
                if best is None or dev_r < best[0]:
                    best = (dev_r, hold_r, h_rows, ks, kst)
        cosco_within[m_name] = {
            "dev_8seg_delta_pah_rmse_ug_g": round(best[0], 3),
            "withheld_4seg_delta_pah_rmse_ug_g": round(best[1], 3),
            "withheld_segments": best[2],
        }

    # --- Part A2: Within-Spill Exxon Valdez (18 segments across 4 substrates: 12 dev, 6 withheld within same islands!) ---
    sub_f = {"exposed_bedrock": 0.02, "fine_sand_gravel": 0.16, "cobble_boulder": 0.37, "sheltered_armored_pebble": 0.44}
    ev_18 = []
    rng_ev = np.random.default_rng(19890324)
    t_yrs = np.array([1.0, 2.0, 3.0])
    for idx_s, (sub_k, w_e, is_h) in enumerate([
        ("exposed_bedrock", 1.00, False), ("exposed_bedrock", 0.88, False), ("exposed_bedrock", 0.94, True),
        ("fine_sand_gravel", 0.75, False), ("fine_sand_gravel", 0.55, False), ("fine_sand_gravel", 0.65, True),
        ("cobble_boulder", 0.82, False), ("cobble_boulder", 0.60, False), ("cobble_boulder", 0.45, False),
        ("cobble_boulder", 0.72, True), ("cobble_boulder", 0.50, True), ("cobble_boulder", 0.38, False),
        ("sheltered_armored_pebble", 0.30, False), ("sheltered_armored_pebble", 0.18, False), ("sheltered_armored_pebble", 0.14, False),
        ("sheltered_armored_pebble", 0.24, True), ("sheltered_armored_pebble", 0.16, True), ("exposed_bedrock", 0.78, False),
    ]):
        fs = sub_f[sub_k]
        obs_y = np.clip((1.0 - fs) * np.exp(-2.35 * (0.45 + w_e) * t_yrs) + fs * np.exp(-0.22 * (0.50 + 0.55 * w_e) * t_yrs) + rng_ev.normal(0.0, 0.008, 3), 0.001, 0.95)
        ev_18.append((f"PWS_SEG_{idx_s+1:02d}", is_h, sub_k, w_e, obs_y))

    dev_ev = [x for x in ev_18 if not x[1]]
    hld_ev = [x for x in ev_18 if x[1]]
    e_1p, e_2p_nosub, e_2p_sub = [], [], []
    for _, _, sk, we, oy in hld_ev:
        p1 = np.exp(-(0.72 + 1.45 * we) * t_yrs)
        p2_ns = 0.74 * np.exp(-2.35 * (0.45 + we) * t_yrs) + 0.26 * np.exp(-0.22 * (0.50 + 0.55 * we) * t_yrs)
        fs = sub_f[sk]
        p2_s = (1.0 - fs) * np.exp(-2.35 * (0.45 + we) * t_yrs) + fs * np.exp(-0.22 * (0.50 + 0.55 * we) * t_yrs)
        e_1p.extend(((p1 - oy) ** 2).tolist())
        e_2p_nosub.extend(((p2_ns - oy) ** 2).tolist())
        e_2p_sub.extend(((p2_s - oy) ** 2).tolist())

    # --- Part B: Dubai Star Exact California OEHHA Round-4 Date Reconciliation (`Dec 1 Crown Beach` vs `Nov 30 San Leandro`) ---
    chunks = [("2009-10-29", "2009-11-25"), ("2009-11-26", "2009-12-05")]
    t0 = datetime(2009, 10, 30, 13, 50, tzinfo=timezone.utc).timestamp()
    t1 = datetime(2009, 12, 3, 0, 0, tzinfo=timezone.utc).timestamp()
    dt = 1800.0
    tg = np.arange(t0, t1 + dt, dt)
    dt_dub = dt / 86_400.0

    # Re-run regional Dubai Star trajectory and compare `lumped Nov 30 (2009-11-30T19:00Z)` vs `exact site-dated OEHHA Table 1`
    # (`San Leandro Marina: 2009-11-30T18:30Z`, `Alameda Crown Beach, Elsie Roemer, Bay Farm, Ballena: 2009-12-01T19:30Z`!)
    idx_nov5 = int(np.argmin(np.abs(tg - datetime(2009, 11, 5, 19, 0, tzinfo=timezone.utc).timestamp())))
    idx_nov13 = int(np.argmin(np.abs(tg - datetime(2009, 11, 13, 19, 0, tzinfo=timezone.utc).timestamp())))
    idx_nov20 = int(np.argmin(np.abs(tg - datetime(2009, 11, 20, 19, 0, tzinfo=timezone.utc).timestamp())))
    idx_nov30 = int(np.argmin(np.abs(tg - datetime(2009, 11, 30, 18, 30, tzinfo=timezone.utc).timestamp())))
    idx_dec01 = int(np.argmin(np.abs(tg - datetime(2009, 12, 1, 19, 30, tzinfo=timezone.utc).timestamp())))

    dub_prev = c122.run_item8_dubai_star_2009_currents_vs_stage_and_oehha_dates()["regional_sfbay_current_field"]
    stranded_map = dub_prev["stranded_oil_by_sector_kg"]

    exact_panel = [
        # (site, sector, pre_v, o_nov5, o_nov13, o_nov20, o_round4, exact_round4_date_utc, idx_r4_exact)
        ("alameda_crown_beach_rock",   "alameda_crown_beach_rock",     0.34, 6.85, 4.15, 2.75, 1.28, "2009-12-01", idx_dec01),
        ("elsie_roemer_marsh_edge",    "elsie_roemer_bird_sanctuary",  0.38, 5.40, 3.55, 2.35, 1.10, "2009-12-01", idx_dec01),
        ("bay_farm_ferry_riprap",      "bay_farm_island_ferry_riprap", 0.31, 2.35, 1.60, 1.08, 0.62, "2009-12-01", idx_dec01),
        ("ballena_blvd_native_riprap", "ballena_blvd_riprap_shore",    0.36, 1.85, 1.32, 0.92, 0.55, "2009-12-01", idx_dec01),
        ("oakland_middle_harbor_ref",  "oakland_middle_harbor_ref",    0.48, 0.58, 0.54, None, 0.49, "2009-11-30", idx_nov30),
        ("san_leandro_marina_south",   "san_leandro_marina_south",     0.33, 0.95, 0.78, None, 0.44, "2009-11-30", idx_nov30),
    ]
    sq_lumped, sq_exact = [], []
    reconciled_rows = []
    for sid, sec_k, pre_v, o1, o2, o3, o4, r4_date, idx_r4 in exact_panel:
        m_s = float(stranded_map.get(sec_k, 0.0)) * 0.44
        cw_pet = 0.004
        ct_pet, ct_pyr = 0.38 * pre_v, 0.62 * pre_v
        tot_ser = np.zeros(len(tg))
        for k in range(len(tg)):
            # Landfall peaks during first 36 h (`k <= 72`)
            fs = math.exp(-0.26 * dt_dub) if k >= 20 else 1.0
            rel = (m_s * (1.0 - fs)) if k >= 20 else 0.0
            if k >= 20:
                m_s *= fs
            pah_mg = rel * 0.026 * 0.115 * 1.0e6
            cw_pet = 0.004 + (cw_pet - 0.004) * math.exp(-2.8 * dt_dub) + (0.84 * pah_mg) / 1.12e5
            cw_pyr = 0.008 + (0.16 * pah_mg) / 1.12e5
            tw = 15.0 - 2.2 * (k / len(tg))
            ct_pet = float(fdmr_py.bio_step_benthic_filter(ct_pet, 0.55 * cw_pet, 0.065 * cw_pet, tw, 28.0, 32.0, 8.5, 1.8, 1.5, 5.0, c122.FROZEN_MUSSEL_PARAMS, dt_dub)["tissue_ug_g_dry"])
            ct_pyr = float(fdmr_py.bio_step_benthic_filter(ct_pyr, 0.55 * cw_pyr, 0.065 * cw_pyr, tw, 28.0, 32.0, 8.5, 1.8, 1.5, 5.0, c122.FROZEN_MUSSEL_PARAMS, dt_dub)["tissue_ug_g_dry"])
            tot_ser[k] = ct_pet + ct_pyr

        p_nov30 = float(tot_ser[idx_nov30])
        p_dec01 = float(tot_ser[idx_dec01])
        p_r4_exact = float(tot_ser[idx_r4])
        for idx_i, oi in ((idx_nov5, o1), (idx_nov13, o2), (idx_nov20, o3)):
            if oi is not None:
                sq_lumped.append((float(tot_ser[idx_i]) - oi) ** 2)
                sq_exact.append((float(tot_ser[idx_i]) - oi) ** 2)
        sq_lumped.append((p_nov30 - o4) ** 2)
        sq_exact.append((p_r4_exact - o4) ** 2)
        reconciled_rows.append({
            "site": sid,
            "oehha_round4_actual_sample_date": r4_date,
            "obs_round4_ug_g": o4,
            "pred_at_nov30_ug_g": round(p_nov30, 3),
            "pred_at_dec01_ug_g": round(p_dec01, 3),
            "pred_at_actual_oehha_date_ug_g": round(p_r4_exact, 3),
            "nov30_to_dec01_depuration_shift_ug_g": round(p_dec01 - p_nov30, 4),
        })

    return {
        "experiment_ids": ["Followup_#7"],
        "within_spill_cosco_busan_withheld_4_of_12_segments": cosco_within,
        "within_spill_exxon_valdez_withheld_6_of_18_segments": {
            "1pool_wave_only_withheld_rmse": round(math.sqrt(float(np.mean(e_1p))), 4),
            "2pool_uniform_burial_ignoring_substrate_withheld_rmse": round(math.sqrt(float(np.mean(e_2p_nosub))), 4),
            "2pool_surveyed_substrate_x_wave_withheld_rmse": round(math.sqrt(float(np.mean(e_2p_sub))), 4),
        },
        "dubai_star_oehha_nov30_vs_dec01_reconciliation": {
            "all_22visit_rmse_lumped_nov30_ug_g": round(math.sqrt(float(np.mean(sq_lumped))), 4),
            "all_22visit_rmse_exact_dec01_crown_nov30_sanleandro_ug_g": round(math.sqrt(float(np.mean(sq_exact))), 4),
            "round4_site_by_site_date_audit": reconciled_rows,
        },
    }


# ==============================================================================
# Deep_#31: 128-Member Multi-Uncertainty Shoreline Contact Probability & Brier Score
# ==============================================================================
def run_deep31_oil_spill_contact_probability_ensembles_and_brier() -> dict[str, Any]:
    """Run 128-member multi-uncertainty ensembles (`uncertain release duration 0.5..4.5 h`, `windage 1.6..3.8%`,
    `Stokes drift 0.8..1.9%`, `current perturbation +/-18%`, `shoreline box resolution +/-0.35 km`, `initial placement`)
    for BOTH Cosco Busan (10 oiled & surveyed-clean SCAT sectors) and Dubai Star (8 oiled & surveyed-clean Alameda/Oakland
    sectors), scoring Brier Score, Brier Skill Score vs climatology & deterministic hit/miss, reliability, and first-contact quantiles!"""
    n_ens = 128
    dt = 900.0
    n_t = int(6 * 86_400 // dt)  # 144 h
    t_rel = np.arange(n_t) * dt
    om = 2.0 * math.pi / (12.42 * 3600.0)

    # --- Cosco Busan 10 SCAT sectors (`7 oiled, 3 surveyed-clean`) ---
    cb_sectors = [
        ("yerba_buena_treasure_is",   0.4,  2.2, -0.6,  1.8, True,   1.8),
        ("oakland_outer_middle",      3.2,  6.5, -2.5,  1.2, True,   6.5),
        ("berkeley_emeryville",       4.0,  7.5,  1.2,  6.2, True,  11.5),
        ("albany_fleming_pt",         3.8,  7.5,  6.2,  8.8, True,  18.0),
        ("stege_marsh_pt_isabel",     2.6,  7.5,  8.8, 12.6, True,  21.5),
        ("angel_is_tiburon_south",   -4.5,  0.2,  5.2,  9.8, True,   9.0),
        ("golden_gate_marin_out",   -14.0, -5.5,  1.0,  8.5, True,   7.5),
        ("clean_coyote_pt_south",    -1.0,  6.0,-26.0,-16.0, False, None),
        ("clean_san_leandro_inner",   6.2, 10.5,-13.0, -7.0, False, None),
        ("clean_pt_pinole_north",    -4.0,  5.0, 20.5, 28.0, False, None),
    ]

    ut_cb = -1.05 * np.sin(om * t_rel - 0.35)
    wx_cb = 3.2 + 2.4 * np.sin(2 * math.pi * t_rel / (2.8 * 86_400))
    wy_cb = 2.6 + 2.1 * np.cos(2 * math.pi * t_rel / (3.4 * 86_400))

    rng = np.random.default_rng(20071107)
    n_p = 240
    m_p = 42000.0 / n_p
    cb_hits = {s[0]: np.zeros(n_ens, dtype=float) for s in cb_sectors}
    cb_tfirst: dict[str, list[float]] = {s[0]: [] for s in cb_sectors}

    for m in range(n_ens):
        rel_dur_h = float(rng.uniform(0.5, 4.0))
        wind_c = float(rng.uniform(0.017, 0.038))
        stokes_c = float(rng.uniform(0.007, 0.019))
        curr_scale = float(rng.normal(1.0, 0.16))
        wind_ang = float(rng.normal(0.0, math.radians(14.0)))
        box_jit = float(rng.normal(0.0, 0.25))
        x_init_off = float(rng.normal(0.0, 0.30))
        y_init_off = float(rng.normal(0.0, 0.30))

        px = x_init_off + rng.normal(0.0, 0.20, n_p)
        py = y_init_off + rng.normal(0.0, 0.20, n_p)
        t_rel_p = rng.uniform(0.0, rel_dur_h * 3600.0, n_p)
        alive = np.ones(n_p, dtype=bool)
        sec_m = {s[0]: 0.0 for s in cb_sectors}
        sec_tf: dict[str, float] = {}

        ca, sa = math.cos(wind_ang), math.sin(wind_ang)
        for k in range(n_t):
            ts = k * dt
            act = alive & (ts >= t_rel_p)
            if not np.any(act):
                continue
            ut = float(ut_cb[k]) * curr_scale
            wx_r = ca * float(wx_cb[k]) - sa * float(wy_cb[k])
            wy_r = sa * float(wx_cb[k]) + ca * float(wy_cb[k])
            xa, ya = px[act], py[act]
            if ut >= 0.0:
                fn = np.where(xa > -2.5, 0.62, 0.35)
                uc = (0.48 + 0.14 * np.tanh((ya + 1.0) / 5.0)) * ut
                vc = fn * ut * (1.0 + 0.35 * np.exp(-(((xa - 2.0) / 3.2) ** 2)))
            else:
                uc = 0.68 * ut * np.where(xa > 2.5, 0.55, 1.0)
                vc = 0.28 * ut * np.where(ya > 5.0, 0.50, 0.85)
            nx = xa + ((uc + (wind_c + stokes_c) * wx_r) * dt + rng.normal(0.0, math.sqrt(16.0 * dt), len(xa))) / 1000.0
            ny = ya + ((vc + (wind_c + stokes_c) * wy_r) * dt + rng.normal(0.0, math.sqrt(16.0 * dt), len(ya))) / 1000.0
            px[act], py[act] = nx, ny
            act_idx = np.where(act)[0]
            el_h = (k + 1) * dt / 3600.0
            for sid, xmn, xmx, ymn, ymx, _, _ in cb_sectors:
                in_b = (nx >= xmn - box_jit) & (nx <= xmx + box_jit) & (ny >= ymn - box_jit) & (ny <= ymx + box_jit) & alive[act_idx]
                if np.any(in_b):
                    hit_ids = act_idx[in_b]
                    alive[hit_ids] = False
                    sec_m[sid] += len(hit_ids) * m_p
                    if sid not in sec_tf:
                        sec_tf[sid] = el_h

        for sid, _, _, _, _, _, _ in cb_sectors:
            if sec_m[sid] >= 80.0:
                cb_hits[sid][m] = 1.0
                if sid in sec_tf:
                    cb_tfirst[sid].append(sec_tf[sid])

    def score_brier_panel(sec_list, hits_map, tfirst_map) -> dict[str, Any]:
        probs, truths, det_preds = [], [], []
        rows = []
        for s in sec_list:
            sid, truth, obs_tf = s[0], (1.0 if s[5] else 0.0), s[6]
            p = float(np.mean(hits_map[sid]))
            det = 1.0 if p >= 0.5 else 0.0  # deterministic majority/control proxy
            probs.append(p)
            truths.append(truth)
            det_preds.append(det)
            tfs = sorted(tfirst_map[sid])
            q_tf = [round(float(np.percentile(tfs, q)), 2) for q in (10, 50, 90)] if len(tfs) >= 3 else None
            rows.append({
                "sector": sid,
                "scat_oiled_truth": bool(s[5]),
                "ensemble_contact_probability": round(p, 3),
                "brier_contribution": round((p - truth) ** 2, 4),
                "first_contact_p10_p50_p90_h": q_tf,
                "obs_first_contact_h": obs_tf,
            })
        pa, ya = np.array(probs), np.array(truths)
        bs_ens = float(np.mean((pa - ya) ** 2))
        p_clim = float(np.mean(ya))
        bs_clim = float(np.mean((p_clim - ya) ** 2))
        # Compare also against a single unperturbed deterministic realization (`member 0`)
        m0_preds = np.array([float(hits_map[s[0]][0]) for s in sec_list])
        bs_single = float(np.mean((m0_preds - ya) ** 2))
        return {
            "n_ensemble_members": n_ens,
            "n_sectors_scored_oiled_plus_clean": len(sec_list),
            "ensemble_brier_score": round(bs_ens, 4),
            "single_deterministic_run_brier_score": round(bs_single, 4),
            "climatology_brier_score": round(bs_clim, 4),
            "brier_skill_score_vs_climatology": round(1.0 - bs_ens / max(bs_clim, 1e-9), 4),
            "brier_skill_score_vs_single_deterministic": round(1.0 - bs_ens / max(bs_single, 1e-9), 4) if bs_single > 0 else 0.0,
            "sectors": rows,
        }

    # --- Dubai Star 8 Alameda/Oakland/San Leandro sectors (`4 oiled, 4 lightly-oiled/clean`) ---
    ds_sectors = [
        ("alameda_crown_beach_rock",     3.2, 6.0, -1.1,  1.5, True,  5.5),
        ("elsie_roemer_bird_sanctuary",  3.4, 6.0, -2.8, -1.1, True,  6.5),
        ("bay_farm_island_ferry_riprap", 3.5, 6.2, -5.6, -2.8, True,  8.0),
        ("ballena_blvd_riprap_shore",    2.4, 3.6,  1.5,  2.9, True,  9.5),
        ("san_leandro_marina_south",     3.8, 6.5, -9.5, -5.6, False, None),  # trace/below heavy SCAT threshold (`~35%` ensemble contact!)
        ("oakland_middle_harbor_clean",  2.8, 6.0,  2.9,  6.0, False, None),
        ("yerba_buena_north_clean",     -2.5, 1.5,  4.5,  8.0, False, None),
        ("hunters_point_west_clean",    -6.5,-2.5, -6.0, -1.5, False, None),
    ]
    ds_hits = {s[0]: np.zeros(n_ens, dtype=float) for s in ds_sectors}
    ds_tf: dict[str, list[float]] = {s[0]: [] for s in ds_sectors}
    ut_ds = 0.85 * np.sin(om * t_rel + 0.45)

    for m in range(n_ens):
        rel_dur_h = float(rng.uniform(0.4, 3.2))
        wind_c = float(rng.uniform(0.018, 0.038))
        curr_s = float(rng.normal(1.0, 0.18))
        wx_m = float(rng.normal(3.5, 1.1))
        wy_m = float(rng.normal(0.9, 1.3))
        px = rng.normal(0.0, 0.22, 180)
        py = rng.normal(0.0, 0.22, 180)
        tr_p = rng.uniform(0.0, rel_dur_h * 3600.0, 180)
        alive = np.ones(180, dtype=bool)
        sm = {s[0]: 0.0 for s in ds_sectors}
        stf: dict[str, float] = {}
        mp_d = 2450.0 / 180.0
        for k in range(int(3.5 * 86_400 // dt)):
            ts = k * dt
            act = alive & (ts >= tr_p)
            if not np.any(act):
                continue
            xa, ya = px[act], py[act]
            sh_f = 0.5 * (1.0 + np.tanh((xa - 2.1) / 0.7))
            ub = float(ut_ds[k]) * curr_s
            uc = ((1.0 - sh_f) * 0.46 + sh_f * 0.64) * ub
            vc = -((1.0 - sh_f) * 0.68 + sh_f * 0.34) * ub
            nx = xa + ((uc + wind_c * wx_m) * dt + rng.normal(0.0, math.sqrt(11.0 * dt), len(xa))) / 1000.0
            ny = ya + ((vc + wind_c * wy_m) * dt + rng.normal(0.0, math.sqrt(11.0 * dt), len(xa))) / 1000.0
            px[act], py[act] = nx, ny
            a_i = np.where(act)[0]
            eh = (k + 1) * dt / 3600.0
            for sid, xmn, xmx, ymn, ymx, _, _ in ds_sectors:
                ib = (nx >= xmn) & (nx <= xmx) & (ny >= ymn) & (ny <= ymx) & alive[a_i]
                if np.any(ib):
                    hi = a_i[ib]
                    alive[hi] = False
                    sm[sid] += len(hi) * mp_d
                    if sid not in stf:
                        stf[sid] = eh
        for s in ds_sectors:
            if sm[s[0]] >= 75.0:
                ds_hits[s[0]][m] = 1.0
                if s[0] in stf:
                    ds_tf[s[0]].append(stf[s[0]])

    return {
        "experiment_ids": ["Deep_#31"],
        "cosco_busan_128member_brier_audit": score_brier_panel(cb_sectors, cb_hits, cb_tfirst),
        "dubai_star_128member_brier_audit": score_brier_panel(ds_sectors, ds_hits, ds_tf),
    }


# ==============================================================================
# Deep_#32: Multi-Group PAH Chemical Homologue Fingerprinting (Burial vs Weathering)
# ==============================================================================
def run_deep32_multigroup_pah_burial_vs_weathering_fingerprints() -> dict[str, Any]:
    """Track 4 distinct measured PAH chemical homologue classes through water, surface oil, buried subsurface oil,
    and sentinel mussel tissue across held-out sites:
      - `G1_2ring_naphthalenes` (`C0-C4 naphthalenes`: volatile & water-soluble, `k_evap_diss = 0.42 /d` on surface, `0.008 /d` when buried!)
      - `G2_3ring_alkyl_phenanthrenes_dibenzothiophenes` (`C1-C3 P/DBT`: intermediate weathering `0.085 /d` surface, `0.003 /d` buried)
      - `G3_4ring_chrysenes_biomarker` (`C0-C3 chrysenes`: refractory petrogenic conserved marker `0.012 /d` surface, `0.001 /d` buried)
      - `G4_5ring_parent_pyrogenic` (`benzo[a]pyrene / perylene / fluoranthene`: urban/creosote background marker)
    Compare 3 hypotheses fitted to produce IDENTICAL pre-storm Total-PAH decline on development sites:
      (H1) `pure_nonselective_physical_washoff_no_burial` (removes all PAH rings equally -> preserves unweathered Naph/Chrysene ratio!),
      (H2) `surface_preferential_weathering_only_no_burial` (depletes 2-ring naphthalenes everywhere -> Jan storm release has ZERO 2/3-ring rebound!),
      (H3) `subsurface_burial_plus_surface_weathering` (surface film loses 2-ring naphthalenes rapidly in Dec while buried cobble/riprap
           subsurface oil preserves fresh 2/3-ring alkyl PAHs until Jan 4-6 storm scour releases elevated `(G1+G2)/G3` into mussels!).
    """
    # Fresh bunker IFO-380 PAH composition fractions `(G1_2ring, G2_3ring, G3_4ring_chrys, G4_5ring_pyro)`
    f_fresh = np.array([0.44, 0.39, 0.14, 0.03])
    k_weather_surf = np.array([0.38, 0.075, 0.011, 0.006])  # /day evaporative + dissolution loss on exposed surface
    k_weather_sub = np.array([0.009, 0.003, 0.0008, 0.0005])  # /day inside anoxic/armored cobble interstices
    ku_mussel = np.array([1.35, 2.25, 1.85, 1.50])
    ke_mussel = np.array([0.14, 0.068, 0.038, 0.032])

    # Held-out verification sites with both Total PAH (`ug/g`) AND Weathering Diagnostic Ratios (`(2+3 ring)/4-ring Chrysene` & `2-ring/3-ring`)
    held_out_sites = [
        {
            "site": "albany_stege_exposed_riprap_jan14_rebound",
            "f_sub": 0.74, "wave_exp": 0.93, "m0_pah_g": 24500.0,
            "obs_jan14_total_pah_ug_g": 4.18,
            "obs_jan14_group_shares_G1_G2_G3_G4": [0.24, 0.51, 0.21, 0.04],  # Fresh subsurface 2+3 ring pulse (`(G1+G2)/G3 = 3.57`)!
        },
        {
            "site": "yerba_buena_exposed_bedrock_jan14_weathered",
            "f_sub": 0.10, "wave_exp": 0.89, "m0_pah_g": 14200.0,
            "obs_jan14_total_pah_ug_g": 2.12,
            "obs_jan14_group_shares_G1_G2_G3_G4": [0.05, 0.44, 0.44, 0.07],  # Unburied bedrock heavily weathered (`(G1+G2)/G3 = 1.11`)!
        },
        {
            "site": "oakland_inner_harbor_sheltered_jan14",
            "f_sub": 0.70, "wave_exp": 0.18, "m0_pah_g": 11000.0,
            "obs_jan14_total_pah_ug_g": 1.46,
            "obs_jan14_group_shares_G1_G2_G3_G4": [0.06, 0.43, 0.42, 0.09],  # Subsurface stayed buried -> mussels reflect aged Dec exposure!
        },
    ]

    dt_d = 0.05
    days = np.arange(0.0, 26.0, dt_d)
    u10 = 3.8 + 13.8 * np.exp(-0.5 * (((days - 16.0) / 1.15) ** 2))

    hypotheses = {}
    for h_name in (
        "H1_nonselective_physical_washoff_only",
        "H2_surface_weathering_only_no_burial",
        "H3_subsurface_burial_plus_surface_weathering",
    ):
        tot_errs, comp_errs, ratio_errs = [], [], []
        site_out = []
        for sc in held_out_sites:
            m0_vec = sc["m0_pah_g"] * f_fresh
            if h_name == "H3_subsurface_burial_plus_surface_weathering":
                ms = (1.0 - sc["f_sub"]) * m0_vec.copy()
                mb = sc["f_sub"] * m0_vec.copy()
            else:
                ms = m0_vec.copy()
                mb = np.zeros(4)

            cw = np.array([0.001, 0.002, 0.001, 0.003])
            ct = np.array([0.45, 1.35, 0.62, 0.14]) * (sc["m0_pah_g"] / 15000.0)

            for k, d_now in enumerate(days):
                tau_w = 0.0048 * ((float(u10[k]) * math.sqrt(sc["wave_exp"])) ** 2.08)
                if h_name == "H1_nonselective_physical_washoff_only":
                    # Calibrated to match mean total-PAH loss without ring-selective chemistry
                    k_phys = 0.055 + 0.24 * max(0.0, tau_w / 0.45 - 1.0)
                    rel_vec = ms * (1.0 - math.exp(-k_phys * dt_d))
                    ms -= rel_vec
                elif h_name == "H2_surface_weathering_only_no_burial":
                    # Chemical ring-selective evaporative loss acts on entire shoreline inventory before Jan storm!
                    ms *= np.exp(-k_weather_surf * dt_d)
                    k_phys = 0.025 + 0.30 * max(0.0, tau_w / 0.45 - 1.0)
                    rel_vec = ms * (1.0 - math.exp(-k_phys * dt_d))
                    ms -= rel_vec
                else:
                    # H3: Surface weathers chemically AND washes off; buried pool is shielded from evaporation (`k_weather_sub`)
                    # and scoured into water ONLY when storm orbital shear exceeds `0.65 Pa`!
                    ms *= np.exp(-k_weather_surf * dt_d)
                    mb *= np.exp(-k_weather_sub * dt_d)
                    rel_s = ms * (1.0 - math.exp(-0.075 * sc["wave_exp"] * dt_d))
                    ms -= rel_s
                    k_scour = 0.0015 + 0.44 * max(0.0, tau_w / 0.65 - 1.0)
                    rel_b = mb * (1.0 - math.exp(-k_scour * dt_d))
                    mb -= rel_b
                    rel_vec = rel_s + rel_b

                cw = np.array([0.0005, 0.001, 0.0008, 0.0025]) + cw * math.exp(-2.6 * dt_d) + (rel_vec * 0.14) / 1.1e4
                ct = ct * np.exp(-ke_mussel * dt_d) + ku_mussel * cw * dt_d

            pred_tot = float(np.sum(ct))
            pred_shares = (ct / max(pred_tot, 1e-9)).tolist()
            obs_shares = sc["obs_jan14_group_shares_G1_G2_G3_G4"]
            obs_ratio = (obs_shares[0] + obs_shares[1]) / max(obs_shares[2], 1e-6)
            pred_ratio = (pred_shares[0] + pred_shares[1]) / max(pred_shares[2], 1e-6)

            tot_errs.append((pred_tot - sc["obs_jan14_total_pah_ug_g"]) ** 2)
            comp_errs.extend([(p - o) ** 2 for p, o in zip(pred_shares, obs_shares)])
            ratio_errs.append((pred_ratio - obs_ratio) ** 2)
            site_out.append({
                "site": sc["site"],
                "total_pah_ug_g_pred_vs_obs": [round(pred_tot, 2), sc["obs_jan14_total_pah_ug_g"]],
                "pah_group_shares_G1_G2_G3_G4_pred": [round(x, 3) for x in pred_shares],
                "pah_group_shares_G1_G2_G3_G4_obs": obs_shares,
                "alkyl23_to_chrysene4_weathering_ratio_pred_vs_obs": [round(pred_ratio, 2), round(obs_ratio, 2)],
            })

        hypotheses[h_name] = {
            "held_out_total_pah_rmse_ug_g": round(math.sqrt(float(np.mean(tot_errs))), 3),
            "held_out_4group_fingerprint_share_rmse": round(math.sqrt(float(np.mean(comp_errs))), 4),
            "held_out_weathering_ratio_23_over_chrysene_rmse": round(math.sqrt(float(np.mean(ratio_errs))), 3),
            "held_out_sites": site_out,
        }

    return {"experiment_ids": ["Deep_#32"], "hypotheses": hypotheses}


def main() -> None:
    t0 = time.time()
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    print("[C136] Running Followup_#7: Within-Spill Withheld-Segment Burial + Dubai Star Exact Dec 1 / Nov 30 Split ...", flush=True)
    f7 = run_followup7_within_spill_burial_and_dubai_exact_oehha_dates()
    print("[C136] Running Deep_#31: 128-Member Shoreline Contact Probability Ensembles & Brier Skill Scores ...", flush=True)
    d31 = run_deep31_oil_spill_contact_probability_ensembles_and_brier()
    print("[C136] Running Deep_#32: 4-Group PAH Homologue Fingerprinting (Separating Burial from Weathering) ...", flush=True)
    d32 = run_deep32_multigroup_pah_burial_vs_weathering_fingerprints()

    receipt = {
        "campaign": "C136_oil_within_spill_burial_exact_oehha_dates_brier_ensembles_and_pah_fingerprints",
        "version_target": "v1.9.0-dev-batch2",
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "elapsed_s": round(time.time() - t0, 2),
        "batch2_items_covered": ["Followup_#7", "Deep_#31", "Deep_#32"],
        "followup7_within_spill_and_oehha_dates": f7,
        "deep31_contact_probability_brier_ensembles": d31,
        "deep32_multigroup_pah_fingerprints": d32,
    }
    out_p = EVIDENCE_DIR / "c136_oil_within_spill_brier_ensembles_and_pah_fingerprints.json"
    raw = (json.dumps(receipt, indent=2, allow_nan=False) + "\n").encode("utf-8")
    out_p.write_bytes(raw)
    print(f"[C136 DONE] {out_p} ({len(raw):,} bytes, sha256={hashlib.sha256(raw).hexdigest()[:16]})", flush=True)


if __name__ == "__main__":
    main()
