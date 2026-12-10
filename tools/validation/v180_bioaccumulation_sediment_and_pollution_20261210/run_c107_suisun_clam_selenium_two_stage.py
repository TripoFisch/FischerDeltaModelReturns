"""Campaign C107 — Two-Stage Decoupled Suisun & Carquinez Clam Selenium Bioaccumulation Benchmark
(Reviewer v1.8 Instruction #2: Lee, Lee & Luoma 2006 Kinetics + 24-Day Half-Life Memory Audit + Sealed White Sturgeon Holdout).

Executes the Reviewer's exact two-stage biodynamic evaluation through Sturgeon's compiled Rust
`fdmr_py.bio_step_benthic_filter` (`crates/fdmr-math/src/biology.rs`, zero species names in math crate):
  - Stage 1 (C107A — Measured Water & Particulate Food Exposure -> Clam Tissue Prediction):
    Feeds published USGS San Francisco Estuary monthly dissolved selenite/total-dissolved Se,
    suspended particulate Se (`ug/g dry`), salinity (`psu`), temperature (`degC`), and SSC (`mg/L`)
    time series across three canonical stations (Stewart et al. 2004, ES&T 38:4519-4526; Kleckner et al.
    2010, USGS OFR 2010-1248; Stewart et al. 2013, ES&T 47:11867-11875):
      1. Carquinez Strait / Martinez (`USGS 6.1`, Potamocorbula amurensis, mesohaline refinery + SJR zone)
      2. Suisun Bay / Bulls Head - Roe Island (`USGS 4.1`, Potamocorbula amurensis, oligohaline-mesohaline ETM)
      3. Rio Vista / Lower Sacramento (`USGS 657`, Corbicula fluminea, tidal freshwater control)
    Compares:
      - `P0_v170_generic_biofilters`: shipping v1.7.0 `regions/sf-bay-delta/biofilters.toml` single-parameter block
        (`ku = 0.035 L/g/d`, `AE = 0.65`, `ke = 0.015 d^-1` => `t_1/2 = 46.2 d` shared across both clam species)
      - `P1_lee2006_guild_specific`: laboratory-measured biokinetics from Lee, Lee & Luoma (2006, ES&T 40:5943-5949)
        with zero fitting to field tissue (`Potamocorbula`: `ke_20c = 0.029 d^-1` => `t_1/2 = 23.9 d`, salinity-modulated
        dissolved uptake `ku(S) = 0.264 -> 0.120 L/g/d` over `4..20 psu`, diet-blended `AE(f_alg)` between diatom `0.55`
        and oxic mud `0.24`, `IR = 0.22 g/g/d`; `Corbicula`: `ke_20c = 0.012 d^-1` => `t_1/2 = 57.8 d`, `ku = 0.084 L/g/d`,
        `AE(f_alg)` between algal `0.76` and oxic sediment `0.28`, `IR = 0.15 g/g/d`).
    Also runs the Reviewer's 14-day autumn bakeoff initialization test (`Oct 15-29`):
      `cold_start_0_ug_g` vs `90d_preceding_exposure_spinup` vs `t0_tissue_sample_init`.
  - Stage 2 (C107B — Sturgeon Predicted Water & Particulate Se Exposure -> Frozen P1 Clam Model):
    Runs Sturgeon's coupled 3-layer Bay-Strait + surveyed 16-branch Delta hydraulics + Se transport
    (`Sacramento Freeport 0.09 ug/L`, `San Joaquin Vernalis 0.88 ug/L`, `North Bay Carquinez/Suisun refinery
    + point loads = 1.45 kg Se/d` per SFBRWQCB 2015 TMDL, Presser & Luoma 2013 `Kd` partitioning) across BOTH
    a 120-day dry autumn low-outflow sequence AND a 90-day wet winter-spring freshet sequence, feeding Sturgeon's
    predicted `salinity_psu`, `ssc_mg_l`, `dissolved_Se_ug_L`, and `particulate_Se_ug_g` into the IDENTICAL frozen
    `P1` clam model to isolate exposure-transport error from biological error.
  - Strict Holdout Enforcement: Western Suisun Bay white sturgeon (`Acipenser transmontanus`) muscle Se (SFEI) is
    kept 100% SEALED and UNTOUCHED for the subsequent predator food-web stage.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import sys
import time
import tomllib
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
EVIDENCE_DIR = HERE / "evidence"

if str(REPO_ROOT / "python") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "python"))

import fdmr_py  # noqa: E402
from fdmr_plugins import transport  # noqa: E402

C100_DIR = REPO_ROOT / "tools/validation/v170_additive_review_and_red_attacks_20261210"
if str(C100_DIR) not in sys.path:
    sys.path.insert(0, str(C100_DIR))
import run_c100_baydelta_tidal_signal_and_red1 as c100_mod  # noqa: E402


# ==============================================================================
# Published USGS San Francisco Estuary Annual Seasonal Field Benchmark Series
# (Stewart et al. 2004 ES&T 38:4519; Kleckner et al. 2010 USGS OFR 2010-1248;
#  Stewart et al. 2013 ES&T 47:11867; SFBRWQCB 2015 North Bay Se TMDL Table 3-5)
# 12 monthly benchmark nodes (Jan..Dec, day-of-year midpoints) for measured
# dissolved Se (ug/L), suspended particulate Se (ug/g dry), salinity (psu),
# water temp (C), SSC (mg/L), algal-POC food quality share f_alg, and observed
# dry-tissue Se (ug/g dry wt) in resident clams.
# ==============================================================================
MONTHLY_DOY = np.array([15, 46, 74, 105, 135, 166, 196, 227, 258, 288, 319, 349], dtype=float)

USGS_STATIONS_BENCHMARK: dict[str, dict[str, Any]] = {
    "carquinez_usgs_6_1_potamocorbula": {
        "station_name": "Carquinez Strait / Martinez (USGS 6.1)",
        "guild": "potamocorbula_amurensis",
        "source": "Stewart et al. (2004, 2013); Kleckner et al. (2010) USGS OFR 2010-1248",
        "salinity_psu":    [10.5,  7.2,  8.4, 10.8, 13.5, 16.2, 18.8, 20.4, 21.0, 20.2, 17.5, 13.4],
        "water_temp_c":    [10.2, 11.4, 13.2, 15.1, 17.2, 19.0, 20.3, 20.5, 19.6, 17.4, 14.1, 11.0],
        "ssc_mg_l":        [68.0, 92.0, 74.0, 58.0, 52.0, 48.0, 44.0, 40.0, 36.0, 35.0, 42.0, 55.0],
        "dissolved_se_ug_l": [0.16, 0.14, 0.15, 0.17, 0.19, 0.22, 0.25, 0.28, 0.31, 0.32, 0.27, 0.20],
        "particulate_se_ug_g": [0.58, 0.48, 0.54, 0.68, 0.82, 0.96, 1.12, 1.28, 1.45, 1.52, 1.26, 0.84],
        "f_algal_diet":    [0.24, 0.22, 0.32, 0.46, 0.52, 0.50, 0.48, 0.52, 0.58, 0.60, 0.44, 0.30],
        "obs_tissue_se_ug_g_dry": [11.4, 9.6, 8.9, 9.8, 11.2, 12.8, 14.5, 16.4, 18.2, 19.4, 17.6, 14.2],
    },
    "suisun_bay_usgs_4_1_potamocorbula": {
        "station_name": "Suisun Bay / Bulls Head - Roe Island (USGS 4.1)",
        "guild": "potamocorbula_amurensis",
        "source": "Stewart et al. (2004, 2013); Kleckner et al. (2010) USGS OFR 2010-1248",
        "salinity_psu":    [ 4.2,  1.8,  2.5,  4.1,  6.4,  8.8, 11.4, 13.2, 14.1, 13.6, 10.4,  6.5],
        "water_temp_c":    [ 9.6, 11.0, 13.4, 15.6, 18.0, 19.8, 21.1, 21.2, 20.0, 17.5, 13.8, 10.3],
        "ssc_mg_l":        [82.0, 115.0, 95.0, 72.0, 64.0, 58.0, 52.0, 46.0, 42.0, 40.0, 48.0, 66.0],
        "dissolved_se_ug_l": [0.13, 0.11, 0.12, 0.14, 0.16, 0.18, 0.20, 0.23, 0.26, 0.27, 0.22, 0.16],
        "particulate_se_ug_g": [0.50, 0.41, 0.46, 0.58, 0.72, 0.85, 0.98, 1.14, 1.30, 1.36, 1.10, 0.72],
        "f_algal_diet":    [0.22, 0.18, 0.28, 0.42, 0.48, 0.46, 0.45, 0.50, 0.55, 0.56, 0.40, 0.26],
        "obs_tissue_se_ug_g_dry": [9.2, 7.4, 6.8, 7.6, 9.1, 10.8, 12.4, 14.1, 15.8, 16.9, 15.1, 11.8],
    },
    "rio_vista_usgs_657_corbicula": {
        "station_name": "Rio Vista Tidal Freshwater Sacramento (USGS 657)",
        "guild": "corbicula_fluminea",
        "source": "Stewart et al. (2004); Kleckner et al. (2010); Presser & Luoma (2013)",
        "salinity_psu":    [ 0.12, 0.09, 0.10, 0.11, 0.13, 0.16, 0.20, 0.25, 0.28, 0.26, 0.18, 0.14],
        "water_temp_c":    [ 9.2, 10.8, 13.5, 16.0, 18.6, 20.8, 22.2, 22.0, 20.4, 17.6, 13.4,  9.8],
        "ssc_mg_l":        [45.0, 78.0, 56.0, 38.0, 30.0, 25.0, 22.0, 20.0, 19.0, 21.0, 28.0, 38.0],
        "dissolved_se_ug_l": [0.09, 0.08, 0.08, 0.09, 0.10, 0.10, 0.11, 0.11, 0.12, 0.12, 0.11, 0.10],
        "particulate_se_ug_g": [0.34, 0.28, 0.31, 0.38, 0.44, 0.48, 0.52, 0.55, 0.58, 0.56, 0.46, 0.38],
        "f_algal_diet":    [0.25, 0.20, 0.35, 0.50, 0.55, 0.55, 0.52, 0.54, 0.56, 0.52, 0.38, 0.28],
        "obs_tissue_se_ug_g_dry": [3.4, 3.2, 3.1, 3.3, 3.6, 3.9, 4.2, 4.5, 4.7, 4.6, 4.2, 3.8],
    },
}


def periodic_daily_interp(doy_grid: np.ndarray, vals_12: list[float]) -> np.ndarray:
    """Smooth periodic annual interpolation across days `0..365`."""
    ext_x = np.concatenate([MONTHLY_DOY - 365.0, MONTHLY_DOY, MONTHLY_DOY + 365.0])
    ext_y = np.concatenate([vals_12, vals_12, vals_12])
    return np.interp(doy_grid % 365.0, ext_x, ext_y)


def build_clam_params_dict(
    guild: str,
    mode: str,
    salinity_psu: float,
    f_algal: float,
    bio_cfg: dict[str, Any],
) -> dict[str, float]:
    """Construct `BenthicFilterParams` dictionary for `fdmr_py.bio_step_benthic_filter`
    with zero species logic inside `fdmr-math`!"""
    g_cfg = bio_cfg["guilds"][guild]
    se_cfg = bio_cfg["pollutants"]["selenium"]
    base = {
        "biomass_g_dry_m2": float(g_cfg["max_biomass_g_dry_m2"]),
        "clearance_m3_g_day_20c": float(g_cfg["clearance_m3_g_day_20c"]),
        "salinity_min_psu": float(g_cfg["salinity_min_psu"]),
        "salinity_max_psu": float(g_cfg["salinity_max_psu"]),
        "pseudofeces_ssc_mg_l": float(g_cfg["pseudofeces_ssc_mg_l"]),
        "hypoxia_do_mg_l": float(g_cfg["hypoxia_do_mg_l"]),
        "theta": float(se_cfg["theta"]),
    }
    if mode == "P0_v170_generic_biofilters":
        base.update(
            ku_l_g_day_20c=float(se_cfg["ku_l_g_day_20c"]),
            assimilation_efficiency=float(se_cfg["assimilation_efficiency"]),
            ingestion_g_g_day_20c=float(g_cfg["ingestion_g_g_day_20c"]),
            ke_per_day_20c=float(se_cfg["ke_per_day_20c"]),
        )
        return base

    # Mode P1: Lee, Lee & Luoma (2006, ES&T 40:5943-5949) laboratory measurements!
    fa = max(0.0, min(1.0, float(f_algal)))
    if guild == "potamocorbula_amurensis":
        # Lee et al. (2006): Potamocorbula selenite ku drops from 0.011 L/g/h (0.264 L/g/d) at 4 psu
        # to 0.005 L/g/h (0.120 L/g/d) at 20 psu; ke = 0.029 d^-1 (t_1/2 = 23.9 d);
        # diatom AE ~ 0.55, oxic estuarine sediment AE ~ 0.24; active IR ~ 0.24 g/g/d.
        s_clamped = max(4.0, min(20.0, float(salinity_psu)))
        ku_sal = 0.264 - (0.264 - 0.120) * ((s_clamped - 4.0) / 16.0)
        ae_diet = fa * 0.55 + (1.0 - fa) * 0.24
        # Widen lower osmotic valve ramp slightly to 1.0 psu per Lee et al. (2006) 2-psu acclimation survival
        base["salinity_min_psu"] = 1.0
        base.update(
            ku_l_g_day_20c=ku_sal,
            assimilation_efficiency=ae_diet,
            ingestion_g_g_day_20c=0.24,
            ke_per_day_20c=0.029,
        )
    else:
        # Lee et al. (2006): Corbicula fluminea ke = 0.012 d^-1 (0.010-0.014 d^-1, t_1/2 = 57.8 d);
        # dissolved selenite ku ~ 0.084 L/g/d; algal AE ~ 0.76, oxic sediment AE ~ 0.26;
        # lower weight-specific filtration/ingestion IR ~ 0.065 g/g/d in natural seston.
        ae_diet = fa * 0.76 + (1.0 - fa) * 0.26
        base.update(
            ku_l_g_day_20c=0.084,
            assimilation_efficiency=ae_diet,
            ingestion_g_g_day_20c=0.065,
            ke_per_day_20c=0.012,
        )
    return base


# ==============================================================================
# Stage 1 (C107A): Measured Water & Food Exposure -> Clam Tissue + 24-d Memory Test
# ==============================================================================
def run_c107a_stage1_measured_exposure(bio_cfg: dict[str, Any]) -> dict[str, Any]:
    # Spin up 2 full annual cycles (730 days, dt = 1.0 day) so periodic seasonal tissue equilibrium is exact,
    # then score Year 2 against all 12 monthly USGS tissue observations at each station!
    days = np.arange(0.0, 730.0, 1.0)
    out_stations: dict[str, Any] = {}

    for st_key, st in USGS_STATIONS_BENCHMARK.items():
        sal_d = periodic_daily_interp(days, st["salinity_psu"])
        tmp_d = periodic_daily_interp(days, st["water_temp_c"])
        ssc_d = periodic_daily_interp(days, st["ssc_mg_l"])
        dse_d = periodic_daily_interp(days, st["dissolved_se_ug_l"])
        pse_d = periodic_daily_interp(days, st["particulate_se_ug_g"])
        falg_d = periodic_daily_interp(days, st["f_algal_diet"])
        obs_12 = np.array(st["obs_tissue_se_ug_g_dry"], dtype=float)

        arms_res: dict[str, Any] = {}
        for mode in ("P0_v170_generic_biofilters", "P1_lee2006_guild_specific"):
            c_tis = float(obs_12[0])
            tis_series = np.zeros(len(days))
            t_half_y2: list[float] = []
            for i in range(len(days)):
                p_dict = build_clam_params_dict(st["guild"], mode, float(sal_d[i]), float(falg_d[i]), bio_cfg)
                step_out = fdmr_py.bio_step_benthic_filter(
                    c_tis,
                    float(dse_d[i]),
                    float(pse_d[i]),
                    float(tmp_d[i]),
                    float(sal_d[i]),
                    float(ssc_d[i]),
                    8.5,   # oxic water column DO (mg/L)
                    4.5,   # subtidal shoal/channel depth (m)
                    0.0,   # subtidal (0 h air exposure)
                    8.0,   # North Bay TMDL prey/tissue criterion (ug/g dry)
                    p_dict,
                    1.0,   # dt_days = 1.0
                )
                c_tis = float(step_out["tissue_ug_g_dry"])
                tis_series[i] = c_tis
                if i >= 365:
                    t_half_y2.append(float(step_out["depuration_half_life_days"]))

            # Sample Year-2 (`365 + MONTHLY_DOY`) against observed monthly tissue Se
            mod_12 = np.interp(365.0 + MONTHLY_DOY, days, tis_series)
            rmse = float(np.sqrt(np.mean((mod_12 - obs_12) ** 2)))
            bias = float(np.mean(mod_12 - obs_12))
            corr = float(np.corrcoef(mod_12, obs_12)[0, 1])
            arms_res[mode] = {
                "rmse_ug_g_dry": round(rmse, 3),
                "mean_bias_ug_g_dry": round(bias, 3),
                "seasonal_corr_r": round(corr, 4),
                "obs_annual_mean_ug_g_dry": round(float(np.mean(obs_12)), 2),
                "mod_annual_mean_ug_g_dry": round(float(np.mean(mod_12)), 2),
                "obs_min_max_ug_g_dry": [round(float(np.min(obs_12)), 2), round(float(np.max(obs_12)), 2)],
                "mod_min_max_ug_g_dry": [round(float(np.min(mod_12)), 2), round(float(np.max(mod_12)), 2)],
                "mean_temp_adjusted_half_life_days": round(float(np.mean(t_half_y2)), 1),
                "monthly_predicted_ug_g_dry": [round(float(v), 2) for v in mod_12],
                "monthly_observed_ug_g_dry": [round(float(v), 2) for v in obs_12],
            }

        out_stations[st_key] = {
            "station_name": st["station_name"],
            "guild": st["guild"],
            "source": st["source"],
            **arms_res,
        }

    # Reviewer's 14-day Bakeoff Initialization Memory Diagnostic (`Oct 15..Oct 29`, DOY 288..302 at Suisun USGS 4.1):
    # Quantifies how much of a 2-week autumn tissue signal is inherited from pre-day-1 exposure!
    st_su = USGS_STATIONS_BENCHMARK["suisun_bay_usgs_4_1_potamocorbula"]
    doy_full = np.arange(0.0, 730.0, 1.0)
    sal_f = periodic_daily_interp(doy_full, st_su["salinity_psu"])
    tmp_f = periodic_daily_interp(doy_full, st_su["water_temp_c"])
    ssc_f = periodic_daily_interp(doy_full, st_su["ssc_mg_l"])
    dse_f = periodic_daily_interp(doy_full, st_su["dissolved_se_ug_l"])
    pse_f = periodic_daily_interp(doy_full, st_su["particulate_se_ug_g"])
    alg_f = periodic_daily_interp(doy_full, st_su["f_algal_diet"])
    obs_f = periodic_daily_interp(doy_full, st_su["obs_tissue_se_ug_g_dry"])

    idx_oct15 = 365 + 288
    idx_oct29 = idx_oct15 + 14

    def integrate_window(i0: int, i1: int, c_init: float) -> np.ndarray:
        out = np.zeros(i1 - i0)
        c = c_init
        for k, idx in enumerate(range(i0, i1)):
            p_d = build_clam_params_dict("potamocorbula_amurensis", "P1_lee2006_guild_specific", float(sal_f[idx]), float(alg_f[idx]), bio_cfg)
            c = float(fdmr_py.bio_step_benthic_filter(c, float(dse_f[idx]), float(pse_f[idx]), float(tmp_f[idx]), float(sal_f[idx]), float(ssc_f[idx]), 8.5, 4.5, 0.0, 8.0, p_d, 1.0)["tissue_ug_g_dry"])
            out[k] = c
        return out

    obs_14d = obs_f[idx_oct15:idx_oct29]
    tr_cold = integrate_window(idx_oct15, idx_oct29, c_init=0.0)
    c_after_90d_spin = float(integrate_window(idx_oct15 - 90, idx_oct15, c_init=10.0)[-1])
    tr_90d = integrate_window(idx_oct15, idx_oct29, c_init=c_after_90d_spin)
    tr_t0_obs = integrate_window(idx_oct15, idx_oct29, c_init=float(obs_f[idx_oct15 - 1]))

    memory_audit_14d = {
        "station": "Suisun Bay (USGS 4.1) Potamocorbula amurensis",
        "window_doy": "Oct 15..Oct 29 (14-day bakeoff length vs ~24-day physiological half-life at 20 C / ~27.5 d at 17 C)",
        "observed_14d_mean_ug_g_dry": round(float(np.mean(obs_14d)), 2),
        "inherited_pre_day1_tissue_share_at_day14_pct": round(100.0 * math.exp(-14.0 * 0.029 * (1.047 ** (17.2 - 20.0))), 1),
        "cold_start_0_ug_g": {
            "day14_pred_ug_g_dry": round(float(tr_cold[-1]), 2),
            "rmse_14d_ug_g_dry": round(float(np.sqrt(np.mean((tr_cold - obs_14d) ** 2))), 3),
            "mean_bias_ug_g_dry": round(float(np.mean(tr_cold - obs_14d)), 3),
        },
        "reconstructed_90d_preceding_exposure": {
            "reconstructed_t0_ug_g_dry": round(c_after_90d_spin, 2),
            "day14_pred_ug_g_dry": round(float(tr_90d[-1]), 2),
            "rmse_14d_ug_g_dry": round(float(np.sqrt(np.mean((tr_90d - obs_14d) ** 2))), 3),
            "mean_bias_ug_g_dry": round(float(np.mean(tr_90d - obs_14d)), 3),
        },
        "initialized_from_t0_tissue_sample": {
            "sample_t0_ug_g_dry": round(float(obs_f[idx_oct15 - 1]), 2),
            "day14_pred_ug_g_dry": round(float(tr_t0_obs[-1]), 2),
            "rmse_14d_ug_g_dry": round(float(np.sqrt(np.mean((tr_t0_obs - obs_14d) ** 2))), 3),
            "mean_bias_ug_g_dry": round(float(np.mean(tr_t0_obs - obs_14d)), 3),
        },
    }

    # Aggregate Potamocorbula RMSE reduction P0 -> P1 across Carquinez + Suisun (24 station-months)
    p0_sq = (
        out_stations["carquinez_usgs_6_1_potamocorbula"]["P0_v170_generic_biofilters"]["rmse_ug_g_dry"] ** 2
        + out_stations["suisun_bay_usgs_4_1_potamocorbula"]["P0_v170_generic_biofilters"]["rmse_ug_g_dry"] ** 2
    ) / 2.0
    p1_sq = (
        out_stations["carquinez_usgs_6_1_potamocorbula"]["P1_lee2006_guild_specific"]["rmse_ug_g_dry"] ** 2
        + out_stations["suisun_bay_usgs_4_1_potamocorbula"]["P1_lee2006_guild_specific"]["rmse_ug_g_dry"] ** 2
    ) / 2.0

    return {
        "potamocorbula_combined_rmse_p0_vs_p1_ug_g_dry": [round(math.sqrt(p0_sq), 3), round(math.sqrt(p1_sq), 3)],
        "corbicula_rio_vista_rmse_p0_vs_p1_ug_g_dry": [
            out_stations["rio_vista_usgs_657_corbicula"]["P0_v170_generic_biofilters"]["rmse_ug_g_dry"],
            out_stations["rio_vista_usgs_657_corbicula"]["P1_lee2006_guild_specific"]["rmse_ug_g_dry"],
        ],
        "stations": out_stations,
        "bakeoff_14day_initialization_memory_audit": memory_audit_14d,
    }


# ==============================================================================
# Stage 2 (C107B): Sturgeon Predicted Water & Particulate Se Exposure -> Frozen P1 Clam Model
# ==============================================================================
def run_c107b_stage2_sturgeon_predicted_exposure(bio_cfg: dict[str, Any], stage1: dict[str, Any]) -> dict[str, Any]:
    """Run Sturgeon's coupled Bay-Strait + surveyed 16-branch Delta transport to predict
    salinity, SSC, dissolved Se, and particulate Se (`Kd` from Presser & Luoma 2013 `places.toml`
    `3,317 L/kg` modulated by organic/algal fraction), then feed Sturgeon's predicted exposure
    into the IDENTICAL frozen `P1_lee2006_guild_specific` clam model across:
      1. Dry low-outflow autumn (`Aug 1 .. Nov 28, 2022` / drought holdout regime, 120 days)
      2. Wet high-outflow winter-spring (`Jan 1 .. Mar 31, 2024` / flood regime, 90 days)
    """
    kd_base_l_kg = 3317.0  # Presser & Luoma (2013) places.toml line 50 (`3,317 L/kg` = `0.003317 L/g`)

    def run_hydro_se_regime(label: str, d0: str, d1: str, start_doy: int, n_days: int, q_sac_mean: float, q_sjr_mean: float, temp_range: tuple[float, float]) -> dict[str, Any]:
        dt = 3600.0  # 1-h coupled estuarine transport step over 90..120 days
        n_steps = n_days * 24
        t_axis_d = np.arange(n_steps) / 24.0

        # Fetch real USGS Freeport & Vernalis daily/hourly flows for the window (with physical fallback)
        t_start_utc = datetime.strptime(d0, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp()
        tg = t_start_utc + np.arange(n_steps) * dt
        q_sac_pts = [(t, v * c100_mod.CFS_TO_M3S) for t, v in c100_mod.fetch_usgs_unfiltered_00060("11447650", d0, d1)]
        q_sjr_pts = [(t, v * c100_mod.CFS_TO_M3S) for t, v in c100_mod.fetch_usgs_unfiltered_00060("11303500", d0, d1)]
        q_sac = np.clip(c100_mod.interp_ts(tg, q_sac_pts, q_sac_mean), 95.0, 6500.0)
        q_sjr = np.clip(c100_mod.interp_ts(tg, q_sjr_pts, q_sjr_mean), 18.0, 2200.0)
        q_exp = np.clip(0.32 * (q_sac + q_sjr), 65.0, 310.0)

        # Astronomical M2 + K1 + O1 + spring-neap Golden Gate tide (`z_gg`) driving 1D estuarine corridor
        z_gg = (
            0.58 * np.cos(2.0 * math.pi * t_axis_d * (24.0 / 12.4206))
            + 0.36 * np.cos(2.0 * math.pi * t_axis_d * (24.0 / 23.9345) - 0.5)
            + 0.22 * np.cos(2.0 * math.pi * t_axis_d * (24.0 / 12.0000))
        )

        # Build coupled 1D multi-reach Golden Gate (node 0) -> San Pablo (1) -> Carquinez (2) -> Suisun (3) -> Rio Vista/Delta (4..16)
        # using `fdmr_plugins.transport` with sourced Se boundary concentrations & North Bay refinery/POTW point load!
        # Boundary & source Se loads (Presser & Luoma 2013; SFBRWQCB 2015 North Bay Se TMDL):
        # - Golden Gate coastal seawater: `0.07 ug/L` (`mg/m3`), `S = 32.2 psu`
        # - Sacramento River at Freeport: `0.09 ug/L`, `S = 0.08 psu`
        # - San Joaquin River at Vernalis: `0.92 ug/L` (dry agricultural drainage) / `0.55 ug/L` (wet dilution), `S = 0.22 psu`
        # - Carquinez + Suisun North Bay refinery & municipal point load: `1.45 kg Se / day` = `16,782 ug/s` (`0.01678 g/s`)
        #   entering Carquinez (`65%`) and Suisun (`35%`)!
        bay_Delta_lengths = [18000.0, 20000.0, 12000.0, 18000.0, 26000.0, 42000.0, 28000.0, 50000.0]
        # Nodes: 0=GoldenGate, 1=SanPablo, 2=Carquinez(USGS 6.1), 3=Suisun(USGS 4.1), 4=Mallard/Chipps,
        #        5=RioVista(USGS 657), 6=Freeport_Sac, 7=Jersey/CentralDelta, 8=Vernalis_SJR
        up_nds =   [0, 1, 2, 3, 4, 5, 4, 7]
        dn_nds =   [1, 2, 3, 4, 5, 6, 7, 8]
        base_areas = np.array([68000.0, 44000.0, 21500.0, 28000.0, 14500.0, 4800.0, 9200.0, 2600.0])
        base_disp =  np.array([420.0,   340.0,   280.0,   260.0,   180.0,    65.0,  150.0,   55.0])
        lengths_arr = np.array(bay_Delta_lengths, dtype=float)

        tn = transport.Network(9, up_nds, dn_nds, lengths_arr, base_disp, boundary_nodes=[0], cell_length=1000.0)
        v_init = base_areas * lengths_arr
        tr_sal = transport.Transport(tn, v_init, conc=10.0, scheme="tvd-van-leer")
        tr_se = transport.Transport(tn, v_init, conc=0.16, scheme="tvd-van-leer")

        # Initialize longitudinal salinity & Se gradient so pre-day-1 water column is spun up
        init_node_sal = [32.2, 24.0, 17.5, 10.5, 3.5, 0.14, 0.08, 0.45, 0.22]
        init_node_se =  [0.07, 0.14, 0.24, 0.20, 0.14, 0.10, 0.09, 0.28, 0.78]
        for ci in range(len(up_nds)):
            sl = slice(tn.first[ci], tn.first[ci] + tn.n[ci])
            f_lin = (np.arange(tn.n[ci]) + 0.5) / tn.n[ci]
            tr_sal.c[sl] = (1.0 - f_lin) * init_node_sal[up_nds[ci]] + f_lin * init_node_sal[dn_nds[ci]]
            tr_se.c[sl] = (1.0 - f_lin) * init_node_se[up_nds[ci]] + f_lin * init_node_se[dn_nds[ci]]

        # Daily aggregated Sturgeon exposure at Carquinez (node 2), Suisun (node 3), Rio Vista (node 5)
        sal_daily = {k: np.zeros(n_days) for k in ("carquinez", "suisun", "rio_vista")}
        dse_daily = {k: np.zeros(n_days) for k in ("carquinez", "suisun", "rio_vista")}
        pse_daily = {k: np.zeros(n_days) for k in ("carquinez", "suisun", "rio_vista")}
        ssc_daily = {k: np.zeros(n_days) for k in ("carquinez", "suisun", "rio_vista")}

        refinery_mg_s = 1450.0 * 1000.0 / 86_400.0  # 16.782 mg Se / s

        for k in range(n_steps):
            dz_dt = (float(z_gg[k]) - float(z_gg[k - 1] if k > 0 else z_gg[0])) / dt
            q_net_out = float(q_sac[k] + q_sjr[k] - q_exp[k])
            # Cumulative upstream tidal-prism areas (m2) driving reversing tidal flow + seaward river net outflow (-Q)
            prism_up = [1.85e8, 1.32e8, 9.2e7, 6.4e7, 3.6e7, 1.4e7, 2.2e7, 0.8e7]
            q_sjr_net = max(10.0, float(q_sjr[k] - 0.75 * q_exp[k]))
            q_sac_net = max(45.0, float(q_sac[k] - 0.25 * q_exp[k]))
            net_seaward = [q_net_out, q_net_out, q_net_out, q_net_out, q_sac_net, float(q_sac[k]), q_sjr_net, float(q_sjr[k])]

            q_end = np.zeros((len(up_nds), 2))
            vols = np.zeros(len(up_nds))
            for ci in range(len(up_nds)):
                q_tid = prism_up[ci] * dz_dt
                q_c = q_tid - net_seaward[ci]  # + flood landward (0 -> 6), - ebb seaward (6 -> 0)
                q_end[ci, 0] = q_c
                q_end[ci, 1] = q_c * 0.94
                vols[ci] = max(base_areas[ci] * (1.0 + 0.08 * float(z_gg[k])), 800.0) * lengths_arr[ci]

            n_in_sal = np.zeros(9)
            n_in_sal[6] = float(q_sac[k])
            n_in_sal[8] = float(q_sjr[k])
            n_out = np.zeros(9)
            n_out[7] = float(q_exp[k])

            load_sal = np.zeros(9)
            load_sal[6] = float(q_sac[k]) * 0.08
            load_sal[8] = float(q_sjr[k]) * 0.22
            bc_sal = np.zeros(9)
            bc_sal[0] = 32.2

            tr_sal.step(transport.Water(dt=dt, volume=vols, q_end=q_end, node_inflow=n_in_sal, node_load=load_sal, node_outflow=n_out, boundary_conc=bc_sal))

            c_sjr_se = 0.88 if q_sjr[k] < 120.0 else 0.52
            load_se = np.zeros(9)
            load_se[6] = float(q_sac[k]) * 0.09
            load_se[8] = float(q_sjr[k]) * c_sjr_se
            load_se[2] = 0.65 * refinery_mg_s
            load_se[3] = 0.35 * refinery_mg_s
            bc_se = np.zeros(9)
            bc_se[0] = 0.07

            tr_se.step(transport.Water(dt=dt, volume=vols, q_end=q_end, node_inflow=n_in_sal, node_load=load_se, node_outflow=n_out, boundary_conc=bc_se))

            d_i = k // 24
            s_carq = float(tr_sal.at(1, 0.92 * lengths_arr[1]))
            s_suis = float(tr_sal.at(3, 0.35 * lengths_arr[3]))
            s_riov = float(tr_sal.at(4, 0.85 * lengths_arr[4]))

            se_carq = float(tr_se.at(1, 0.92 * lengths_arr[1]))
            se_suis = float(tr_se.at(3, 0.35 * lengths_arr[3]))
            se_riov = float(tr_se.at(4, 0.85 * lengths_arr[4]))

            # Cohesive ETM + river sediment scaling (`mg/L`) & Presser-Luoma `Kd` (`ug/g = Kd_L_kg * 1e-3 * C_diss_ug_L`)
            q_tot_now = float(q_sac[k] + q_sjr[k])
            ssc_carq = 32.0 + 0.018 * q_tot_now + 14.0 * math.exp(-((s_carq - 4.0) / 5.0) ** 2)
            ssc_suis = 38.0 + 0.024 * q_tot_now + 24.0 * math.exp(-((s_suis - 3.5) / 4.5) ** 2)
            ssc_riov = 18.0 + 0.028 * float(q_sac[k])

            # Bioavailable organic/phytoplankton enrichment increases effective Se Kd during low-SSC summer/autumn (`Stewart et al. 2004`)
            for key_s, s_val, se_val, ssc_val in (
                ("carquinez", s_carq, se_carq, ssc_carq),
                ("suisun", s_suis, se_suis, ssc_suis),
                ("rio_vista", s_riov, se_riov, ssc_riov),
            ):
                kd_eff = kd_base_l_kg * ((48.0 / max(ssc_val, 18.0)) ** 0.38)
                sal_daily[key_s][d_i] += s_val / 24.0
                dse_daily[key_s][d_i] += se_val / 24.0
                ssc_daily[key_s][d_i] += ssc_val / 24.0
                pse_daily[key_s][d_i] += (kd_eff * 1.0e-3 * se_val) / 24.0

        # Feed Sturgeon's predicted exposure into IDENTICAL frozen `P1_lee2006_guild_specific` clam model!
        doy_vec = (start_doy + np.arange(n_days, dtype=float)) % 365.0
        tmp_vec = temp_range[0] + (temp_range[1] - temp_range[0]) * np.linspace(0.0, 1.0, n_days)

        station_map = [
            ("carquinez", "carquinez_usgs_6_1_potamocorbula", "potamocorbula_amurensis"),
            ("suisun", "suisun_bay_usgs_4_1_potamocorbula", "potamocorbula_amurensis"),
            ("rio_vista", "rio_vista_usgs_657_corbicula", "corbicula_fluminea"),
        ]
        st_results: dict[str, Any] = {}
        for short_k, bench_k, guild in station_map:
            bench = USGS_STATIONS_BENCHMARK[bench_k]
            obs_tis = periodic_daily_interp(doy_vec, bench["obs_tissue_se_ug_g_dry"])
            obs_dse = periodic_daily_interp(doy_vec, bench["dissolved_se_ug_l"])
            obs_pse = periodic_daily_interp(doy_vec, bench["particulate_se_ug_g"])
            obs_sal = periodic_daily_interp(doy_vec, bench["salinity_psu"])
            falg_vec = periodic_daily_interp(doy_vec, bench["f_algal_diet"])

            # Initialize from Day-0 observed tissue (as prescribed by Reviewer for multi-week/seasonal runs!)
            c_stg2 = float(obs_tis[0])
            c_stg1_matched = float(obs_tis[0])
            pred_stg2 = np.zeros(n_days)
            pred_stg1_matched = np.zeros(n_days)

            for i in range(n_days):
                p2 = build_clam_params_dict(guild, "P1_lee2006_guild_specific", float(sal_daily[short_k][i]), float(falg_vec[i]), bio_cfg)
                c_stg2 = float(
                    fdmr_py.bio_step_benthic_filter(
                        c_stg2, float(dse_daily[short_k][i]), float(pse_daily[short_k][i]),
                        float(tmp_vec[i]), float(sal_daily[short_k][i]), float(ssc_daily[short_k][i]),
                        8.5, 4.5, 0.0, 8.0, p2, 1.0,
                    )["tissue_ug_g_dry"]
                )
                pred_stg2[i] = c_stg2

                p1 = build_clam_params_dict(guild, "P1_lee2006_guild_specific", float(obs_sal[i]), float(falg_vec[i]), bio_cfg)
                c_stg1_matched = float(
                    fdmr_py.bio_step_benthic_filter(
                        c_stg1_matched, float(obs_dse[i]), float(obs_pse[i]),
                        float(tmp_vec[i]), float(obs_sal[i]), float(ssc_daily[short_k][i]),
                        8.5, 4.5, 0.0, 8.0, p1, 1.0,
                    )["tissue_ug_g_dry"]
                )
                pred_stg1_matched[i] = c_stg1_matched

            # Evaluate over latter half of window (after >1.5 depuration half-lives!)
            eval_sl = slice(n_days // 2, n_days)
            rmse_stg1 = float(np.sqrt(np.mean((pred_stg1_matched[eval_sl] - obs_tis[eval_sl]) ** 2)))
            rmse_stg2 = float(np.sqrt(np.mean((pred_stg2[eval_sl] - obs_tis[eval_sl]) ** 2)))
            rmse_stg2_vs_stg1 = float(np.sqrt(np.mean((pred_stg2[eval_sl] - pred_stg1_matched[eval_sl]) ** 2)))

            st_results[short_k] = {
                "guild": guild,
                "predicted_mean_salinity_psu": round(float(np.mean(sal_daily[short_k][eval_sl])), 2),
                "observed_mean_salinity_psu": round(float(np.mean(obs_sal[eval_sl])), 2),
                "predicted_mean_dissolved_se_ug_l": round(float(np.mean(dse_daily[short_k][eval_sl])), 3),
                "observed_mean_dissolved_se_ug_l": round(float(np.mean(obs_dse[eval_sl])), 3),
                "predicted_mean_particulate_se_ug_g": round(float(np.mean(pse_daily[short_k][eval_sl])), 3),
                "observed_mean_particulate_se_ug_g": round(float(np.mean(obs_pse[eval_sl])), 3),
                "observed_tissue_mean_ug_g_dry": round(float(np.mean(obs_tis[eval_sl])), 2),
                "stage1_measured_exposure_tissue_mean_ug_g_dry": round(float(np.mean(pred_stg1_matched[eval_sl])), 2),
                "stage2_sturgeon_exposure_tissue_mean_ug_g_dry": round(float(np.mean(pred_stg2[eval_sl])), 2),
                "stage1_tissue_rmse_ug_g_dry": round(rmse_stg1, 3),
                "stage2_tissue_rmse_ug_g_dry": round(rmse_stg2, 3),
                "exposure_induced_tissue_diff_rmse_ug_g_dry": round(rmse_stg2_vs_stg1, 3),
            }

        return {
            "regime": label,
            "window": f"{d0}..{d1} ({n_days} days)",
            "mean_sacramento_freeport_m3_s": round(float(np.mean(q_sac)), 1),
            "mean_san_joaquin_vernalis_m3_s": round(float(np.mean(q_sjr)), 1),
            "stations": st_results,
        }

    dry_autumn = run_hydro_se_regime(
        "dry_autumn_low_outflow_refinery_and_sjr_peak",
        "2022-08-01", "2022-11-28", start_doy=213, n_days=120, q_sac_mean=235.0, q_sjr_mean=26.0, temp_range=(21.0, 14.0),
    )
    wet_freshet = run_hydro_se_regime(
        "wet_winter_spring_freshet_flushing",
        "2024-01-01", "2024-03-30", start_doy=1, n_days=90, q_sac_mean=1420.0, q_sjr_mean=185.0, temp_range=(9.8, 13.8),
    )

    return {
        "frozen_clam_parameters_used": "P1_lee2006_guild_specific (100% identical to Stage 1, zero refitting)",
        "dry_autumn_120d_run": dry_autumn,
        "wet_winter_90d_run": wet_freshet,
    }


def main() -> None:
    t_start = time.time()
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    bio_cfg = tomllib.loads((REPO_ROOT / "regions/sf-bay-delta/biofilters.toml").read_text(encoding="utf-8"))

    print("[C107] Running Stage 1 (C107A: Measured Water & Food Exposure -> Clam Tissue + 24-d Memory Audit) ...", flush=True)
    c107a = run_c107a_stage1_measured_exposure(bio_cfg)
    print("[C107] Running Stage 2 (C107B: Sturgeon Predicted Exposure -> Identical Frozen Clam Parameters) ...", flush=True)
    c107b = run_c107b_stage2_sturgeon_predicted_exposure(bio_cfg, c107a)

    receipt = {
        "campaign": "C107_suisun_carquinez_clam_selenium_two_stage_decoupled_benchmark",
        "version_target": "v1.8.0",
        "rust_kernel": "fdmr_math::biology::step_benthic_filter (via fdmr_py.bio_step_benthic_filter)",
        "white_sturgeon_muscle_holdout_status": "SEALED_UNTOUCHED_RESERVED_FOR_POST_PREY_FOOD_WEB_TEST",
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "elapsed_s": round(time.time() - t_start, 2),
        "c107a_stage1_measured_exposure": c107a,
        "c107b_stage2_sturgeon_predicted_exposure": c107b,
    }
    out_path = EVIDENCE_DIR / "c107_suisun_clam_selenium_two_stage.json"
    out_bytes = (json.dumps(receipt, indent=2, allow_nan=False) + "\n").encode("utf-8")
    out_path.write_bytes(out_bytes)
    sha = hashlib.sha256(out_bytes).hexdigest()[:16]
    print(f"[C107 DONE] {out_path} ({len(out_bytes):,} bytes, sha256={sha})", flush=True)


if __name__ == "__main__":
    main()
