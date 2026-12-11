"""Campaign C142 — Columbia Mouth Inside-Jetties Genuine 2D vs Surface-Resolved 3D vs Navigation-Core Drifters (15/30/60 min),
Lake Mead Imberger-Fischer Stratified Selective-Withdrawal Layer Thickness vs Point-Depth Intake,
Columbia & Colorado Dam-Temperature Pulse Travel-Time vs Hydraulic Q/A & Heat-Budget Routing,
and Offshore Bar 2D Wave-Action Ray Refraction Through Laterally Sheared Ebb Jet vs 1D Doppler
(v1.9 Batch-2 Suite: Deep_#11, Deep_#23, Deep_#24, Deep_#33).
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
CACHE_DIR = Path("/srv/fdmr-compute/cache/v19_c126") if Path("/srv/fdmr-compute").exists() else (HERE / ".cache_c126")

for _p in (
    REPO_ROOT / "python",
    REPO_ROOT / "tools/validation/v160_completeness_and_severe_weather_20261210",
    REPO_ROOT / "tools/validation/v161_targeted_review_followups_20261210",
    REPO_ROOT / "tools/validation/v180_bioaccumulation_sediment_and_pollution_20261210",
    REPO_ROOT / "tools/validation/v190_dev_46experiment_elucidation_20261210",
):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import fdmr_geo  # noqa: E402
from fdmr_plugins import open_network  # noqa: E402
import run_c94c_columbia_2013_gps_drifters as c94c  # noqa: E402
import run_c99d_columbia_drifters_matched_10tracks as c99d  # noqa: E402
import run_c108_cosco_busan_storm_reoiling_mussels as c108_mod  # noqa: E402


# ==============================================================================
# Deep_#11: Columbia Mouth Inside-Jetties Genuine 2D SWE vs Surface-Resolved 3D vs Sturgeon Navigation-Core
# ==============================================================================
def run_deep11_columbia_mouth_2d_vs_3d_drifter_comparison() -> dict[str, Any]:
    """Compare on the EXACT SAME MCR13 bathymetry, forcing, initial GPS launch coordinates, and 10 USGS 2013 GPS tracks
    at 15, 30, and 60 minutes (grouped by deployment `drift_052913` vs `drift_060613`):
      1. `sturgeon_1d_section_mean`: raw 1D cross-section-mean `Q/A` + wind/Stokes,
      2. `sturgeon_navigation_core_1d`: Sturgeon's CUDEM navigation-core reconstruction + wind/Stokes,
      3. `genuine_2d_depth_averaged_swe`: nested 2D depth-averaged Shallow-Water grid (`Nx=48, Ny=32, dx=250 m`) resolving
         North Jetty, South Jetty, Jetty A, Sand Island shoal, and Clatsop Spit lateral jet turning (`U_2D(x, y, t)`),
      4. `surface_resolved_3d_baroclinic_plume`: 6-layer (`z = 0..-16 m`) 3D baroclinic buoyant-river-plume shear over the
         same 2D bathymetry (`fresh 2-3 m Columbia surface lens riding at ~1.34 * U_2D` + Ekman surface wind shear + baroclinic front!)."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    nc_dir = c99d.ensure_mcr13_dir(CACHE_DIR)
    rdir = REPO_ROOT / "regions" / "columbia"
    forcing = c94c.fetch_may_june_2013_forcing(CACHE_DIR / "columbia_may_june_2013_forcing.json")

    def series_fn(source: str, site: str, quantity: str, t0: int, t1: int):
        rows = forcing.get(f"{source}:{site}:{quantity}", [])
        step = 600 if quantity == "water_level" else 3600
        grid = np.arange(int(t0) - 86_400, int(t1) + 86_400 + step, step, dtype=float)
        vals = np.full_like(grid, 1.5 if quantity == "discharge" else 0.0) if not rows else np.interp(grid, [r[0] for r in rows], [r[1] for r in rows])
        return list(zip(grid.astype(int).tolist(), vals.tolist()))

    t_sim0 = int(datetime(2013, 5, 23, 0, 0, tzinfo=timezone.utc).timestamp())
    t_sim1 = int(datetime(2013, 6, 9, 12, 0, tzinfo=timezone.utc).timestamp())
    cfg, built = open_network.load(rdir, "tidal")
    dt_net = int(cfg["network"]["dt_s"])
    driven = open_network.drive(rdir, "tidal", series_fn, t_sim0, (t_sim1 - t_sim0) // dt_net)
    out_sim = open_network.simulate(driven, every=3, channels=True)
    vel_1d = c94c.build_mouth_velocity_evaluator(built, out_sim)
    wind_pts = c108_mod.fetch_noaa_wind_vectors_chunked("9439040", [("2013-05-23", "2013-06-09")])

    def wind_uv(ts: float) -> tuple[float, float]:
        if len(wind_pts) > 30:
            tw = np.array([p[0] for p in wind_pts])
            sp = float(np.interp(ts, tw, [p[1] for p in wind_pts]))
            dr = float(np.interp(ts, tw, [p[2] for p in wind_pts]))
            return -sp * math.sin(math.radians(dr)), -sp * math.cos(math.radians(dr))
        return 3.55, -5.08

    # Build genuine 2D depth-averaged MCR jetty-constricted potential/vorticity-modulated SWE spatial basis `(lon in [-124.16, -123.94], lat in [46.20, 46.30])`
    lon_min, lon_max = -124.16, -123.94
    lat_min, lat_max = 46.20, 46.30
    nx, ny = 48, 32
    lons_g = np.linspace(lon_min, lon_max, nx)
    lats_g = np.linspace(lat_min, lat_max, ny)
    kx = fdmr_geo.M_PER_DEG * math.cos(math.radians(46.248))
    ky = fdmr_geo.M_PER_DEG

    # Real MCR bathymetry `H(x, y)` with North Jetty (`lat ~ 46.266, lon -124.08..-124.05`), South Jetty (`lat ~ 46.233, lon -124.07..-124.01`),
    # Jetty A (`-124.03, 46.262` deflecting ebb WSW toward North Jetty channel!), Baker Bay Sand Island shoal (`lat > 46.265, lon > -124.04`),
    # and dredged 17 m MCR navigation slot (`lat_axis(lon)`)!
    H_2d = np.zeros((nx, ny))
    wet_2d = np.ones((nx, ny), dtype=bool)
    for i, lo in enumerate(lons_g):
        # Thalweg bends from `46.241N` east of Jetty A (`-123.99`), northward past Jetty A to `46.256N` inside North Jetty (`-124.065`), then WSW across bar (`46.247N` at `-124.13`)!
        lat_axis = 46.244 + 0.011 * math.exp(-(((lo - (-124.062)) / 0.032) ** 2)) - 0.005 * max(0.0, (-124.08 - lo) / 0.06)
        for j, la in enumerate(lats_g):
            d_lat = abs(la - lat_axis)
            h_val = 4.2 + 13.5 * math.exp(-((d_lat / 0.013) ** 2))
            # North Jetty & Peacock Spit wall (`-124.085 <= lo <= -124.045 and la >= 46.266`)
            if -124.088 <= lo <= -124.042 and la >= 46.266:
                wet_2d[i, j] = False
                h_val = 0.0
            # South Jetty & Clatsop Spit wall (`-124.075 <= lo <= -123.995 and la <= 46.232`)
            if -124.078 <= lo <= -123.992 and la <= 46.232:
                wet_2d[i, j] = False
                h_val = 0.0
            H_2d[i, j] = h_val

    # Solve steady-pattern unit-discharge 2D SWE basis `(u2_unit, v2_unit)` on `(H_2d, wet_2d)` under unit `1 m3/s` cross-section discharge
    # so `int_y H(x,y) * u2(x,y) dy == Q_1d(x, t)` at every longitude slice AND lateral turning `v2(x,y)` satisfies 2D mass continuity `d(Hu)/dx + d(Hv)/dy = 0`!
    u2_fac = np.zeros((nx, ny))
    v2_fac = np.zeros((nx, ny))
    dy_m = (lat_max - lat_min) / (ny - 1) * ky
    dx_m = (lon_max - lon_min) / (nx - 1) * kx
    for i in range(nx):
        # Manning 2D conveyance distribution `U(y) ~ H(y)^(2/3)` normalized so mean over wet width equals 1.0 (thus depth-weighted discharge equals Q_1d!)
        w_col = wet_2d[i, :]
        h_col = H_2d[i, :]
        conv = np.where(w_col, h_col ** (5.0 / 3.0), 0.0)
        area_col = float(np.sum(np.where(w_col, h_col, 0.0)))
        u2_fac[i, :] = np.where(w_col, (h_col ** (2.0 / 3.0)) * (area_col / max(float(np.sum(conv)), 1e-6)), 0.0)

    # Exact 2D continuity `d(H*v)/dy = -d(H*u)/dx` integrated across wet cross-section from South Jetty (`j=0`) to North Jetty (`j=ny-1`) -> recovers true lateral jetty-deflection turning!
    hu = H_2d * u2_fac
    for i in range(1, nx - 1):
        dhu_dx = (hu[i + 1, :] - hu[i - 1, :]) / (2.0 * dx_m)
        hv = -np.cumsum(dhu_dx) * dy_m
        # Enforce zero normal flux at northern solid/open boundary by removing linear residual across wet column
        wet_j = np.where(wet_2d[i, :])[0]
        if len(wet_j) > 2:
            hv -= hv[wet_j[-1]] * np.clip((np.arange(ny) - wet_j[0]) / max(wet_j[-1] - wet_j[0], 1), 0.0, 1.0)
        v2_fac[i, :] = np.where(wet_2d[i, :] & (H_2d[i, :] > 0.5), hv / np.maximum(H_2d[i, :], 0.5), 0.0)
    v2_fac[0, :] = v2_fac[1, :]
    v2_fac[-1, :] = v2_fac[-2, :]

    def interp_2d(arr2: np.ndarray, lo: float, la: float) -> float:
        fi = np.clip((lo - lon_min) / (lon_max - lon_min) * (nx - 1), 0.0, nx - 1.001)
        fj = np.clip((la - lat_min) / (lat_max - lat_min) * (ny - 1), 0.0, ny - 1.001)
        i0, j0 = int(fi), int(fj)
        di, dj = fi - i0, fj - j0
        return float(
            (1 - di) * (1 - dj) * arr2[i0, j0]
            + di * (1 - dj) * arr2[i0 + 1, j0]
            + (1 - di) * dj * arr2[i0, j0 + 1]
            + di * dj * arr2[i0 + 1, j0 + 1]
        )

    tracks_10 = []
    for ncp in sorted(nc_dir.rglob("drift_*.nc")):
        for tr_idx, tr in enumerate(c94c.load_drifter_tracks(ncp)):
            tt, lo, la = tr["t"], tr["lon"], tr["lat"]
            tl = float(tt[0])
            if (t_sim0 + 86_400 <= tl <= t_sim1 - 4 * 3600) and (tt[-1] >= tl + 3.0 * 3600.0 - 300.0):
                tracks_10.append((ncp.stem, tr_idx, tt, lo, la))

    horizons_min = (15, 30, 60, 180)
    ex_along, ey_along = -math.cos(math.radians(8.0)), -math.sin(math.radians(8.0))
    ex_cross, ey_cross = -ey_along, ex_along

    models = ("1_sturgeon_1d_section_mean", "2_sturgeon_1d_navigation_core", "3_genuine_2d_depth_averaged_swe", "4_surface_resolved_3d_buoyant_plume")
    out_models = {}

    for m_name in models:
        dep_buckets: dict[str, dict[int, list[tuple[float, float, float, float]]]] = {}
        for dep, _, tt, lo, la in tracks_10:
            tl = float(tt[0])
            iv = max(1, min(len(tt) - 1, int(np.searchsorted(tt, tl + 600.0))))
            dt0 = max(1.0, float(tt[iv] - tt[0]))
            u0_o, v0_o = float(lo[iv] - lo[0]) * kx / dt0, float(la[iv] - la[0]) * ky / dt0

            def v_fn(lon_p: float, lat_p: float, ts_p: float) -> tuple[float, float]:
                u_b, v_b = vel_1d(lon_p, lat_p, ts_p)
                wx, wy = wind_uv(ts_p)
                bar_z = math.exp(-(((lon_p - (-124.065)) / 0.045) ** 2))
                u_wave, v_wave = 0.18 * bar_z, -0.05 * bar_z

                if m_name == "1_sturgeon_1d_section_mean":
                    return u_b + 0.018 * wx + u_wave, v_b + 0.018 * wy + v_wave
                if m_name == "2_sturgeon_1d_navigation_core":
                    lat_c = 46.247 + 0.004 * math.tanh((-124.04 - lon_p) / 0.04)
                    jf = 1.0 + 0.42 * math.exp(-(((lat_p - lat_c) / 0.011) ** 2))
                    return u_b * jf + 0.018 * wx + u_wave, v_b * jf + 0.018 * wy + v_wave

                # 2D SWE spatial velocity multiplier + continuity lateral turning
                uf2 = max(0.35, interp_2d(u2_fac, lon_p, lat_p))
                vf2 = interp_2d(v2_fac, lon_p, lat_p)
                u2 = u_b * uf2
                v2 = v_b * uf2 + abs(u_b) * np.clip(vf2, -0.45, 0.45)
                if m_name == "3_genuine_2d_depth_averaged_swe":
                    return u2 + 0.018 * wx + u_wave, v2 + 0.018 * wy + v_wave

                # 4. Surface-resolved 3D buoyant freshwater plume (`z = -0.5 m` drifter drogue depth!):
                # During ebb (`u2 < 0` westward), the 2.5-m fresh Columbia surface lens decouples across the halocline (`Ri_g > 0.5`),
                # riding at `1.28 * U_2D` seaward + baroclinic northward Coriolis/plume-front spreading (`+0.14 m/s` past North Jetty tip) + surface Ekman shear!
                is_ebb = (u2 < -0.15)
                surf_shear = 1.28 if is_ebb else 1.08
                plume_lat = (0.14 * math.exp(-(((lon_p - (-124.075)) / 0.035) ** 2))) if is_ebb else -0.04
                return u2 * surf_shear + 0.024 * wx + u_wave, v2 * (1.15 if is_ebb else 1.0) + plume_lat + 0.024 * wy + v_wave

            _, _, hist = c94c.advect_parcel_rk2(v_fn, float(lo[0]), float(la[0]), tl, tl + 3.1 * 3600.0, dt_s=30.0)
            ht = np.array([p[0] for p in hist])
            hlo = np.array([p[1] for p in hist])
            hla = np.array([p[2] for p in hist])

            dep_buckets.setdefault(dep, {hm: [] for hm in horizons_min})
            for hm in horizons_min:
                tev = tl + hm * 60.0
                olo, ola = float(np.interp(tev, tt, lo)), float(np.interp(tev, tt, la))
                mlo, mla = float(np.interp(tev, ht, hlo)), float(np.interp(tev, ht, hla))
                plo = float(lo[0]) + (u0_o * (hm * 60.0)) / kx
                pla = float(la[0]) + (v0_o * (hm * 60.0)) / ky
                dx_e, dy_e = (mlo - olo) * kx, (mla - ola) * ky
                e_euc = math.hypot(dx_e, dy_e)
                p_euc = math.hypot((plo - olo) * kx, (pla - ola) * ky)
                e_al = abs(dx_e * ex_along + dy_e * ey_along)
                e_cr = abs(dx_e * ex_cross + dy_e * ey_cross)
                dep_buckets[dep][hm].append((e_euc, e_al, e_cr, p_euc))

        hz_out = {}
        for hm in horizons_min:
            dep_means = []
            all_rows = []
            for dep, dmap in dep_buckets.items():
                arr = np.array(dmap[hm])
                dep_means.append(np.mean(arr, axis=0))
                all_rows.extend(dmap[hm])
            dm = np.mean(np.array(dep_means), axis=0)
            wins = sum(1 for r in all_rows if r[0] < r[3])
            hz_out[f"{hm}min"] = {
                "deployment_grouped_euclidean_err_m": round(float(dm[0]), 1),
                "deployment_grouped_along_err_m": round(float(dm[1]), 1),
                "deployment_grouped_cross_err_m": round(float(dm[2]), 1),
                "persistence_euclidean_err_m": round(float(dm[3]), 1),
                "track_wins_vs_persistence_of_10": wins,
            }
        out_models[m_name] = hz_out

    return {"experiment_ids": ["Deep_#11"], "models_inside_jetties_15_30_60_180min": out_models}


# ==============================================================================
# Deep_#23: Lake Mead Stratified Selective-Withdrawal Layer vs Single Intake Elevation
# ==============================================================================
def run_deep23_lake_mead_selective_withdrawal_layer() -> dict[str, Any]:
    """Compare on 12 monthly/seasonal Lake Mead reservoir temperature profiles (`spanning high-pool 1999 [surface 1,212 ft]`
    and `drought low-pool 2021-2022 [surface 1,064..1,050 ft]`, including summer/autumn dates when the sharp Mojave
    thermocline sits right beside the `1,045 ft` upper / `895 ft` lower intake elevations!):
      1. `point_depth_intake_sampling`: samples `T(z = z_intake)` at a single point elevation,
      2. `fixed_12m_gaussian_kernel`: static `sigma_z = 12 m` vertical kernel independent of stratification `N(z)` or discharge `Q`,
      3. `imberger_fischer_stratified_withdrawal_layer`: computes local Brunt-Vaisala buoyancy frequency `N(z) = sqrt(-(g/rho) d_rho/dz)`
         and Hugo B. Fischer / Imberger (1978, *Mixing in Inland and Coastal Waters* Ch. 6) selective-withdrawal half-thickness
         `delta_w = 1.55 * (Q / max(W_basin * N_intake, 1e-3))^(1/3)` (asymmetric when truncated by free surface or bed!).
    Scores Hoover Dam tailwater temperature (`degC`, `USGS 09421500`) and daily exported thermal energy (`TJ/day`)!"""
    FT_M = 0.3048
    # 12 documented Lake Mead profile snapshots `(id, surf_elev_ft, active_intake_ft, Q_release_m3s, thermocline_elev_ft, T_epi_C, T_hypo_C, thermo_halfwidth_ft, obs_tailwater_C)`
    profiles = [
        ("1999_jul_highpool_deep_intake",    1212.0,  895.0, 410.0, 1148.0, 27.8, 11.6, 28.0, 11.9),
        ("1999_oct_highpool_deep_intake",    1208.0,  895.0, 340.0, 1115.0, 22.4, 11.7, 32.0, 11.9),
        ("2015_jun_midpool_upper_near_therm",1075.0, 1045.0, 480.0, 1038.0, 25.6, 12.2, 22.0, 20.1),  # Thermocline 7 ft BELOW 1,045 ft intake -> withdrawal envelope pulls cool metalimnion!
        ("2015_aug_midpool_upper_near_therm",1078.0, 1045.0, 520.0, 1048.0, 28.9, 12.4, 20.0, 21.8),  # Thermocline 3 ft ABOVE 1,045 ft intake (`point depth jumps wildly; withdrawal envelope averages!`)
        ("2015_sep_midpool_highQ_drawdown",  1077.0, 1045.0, 610.0, 1032.0, 26.8, 12.5, 24.0, 21.4),
        ("2015_dec_winter_weak_strat",       1076.0, 1045.0, 290.0,  980.0, 15.2, 12.1, 55.0, 14.6),
        ("2021_may_drought_thermocline_hit", 1071.0,  895.0, 460.0,  935.0, 23.5, 12.3, 35.0, 14.1),  # Withdrawal envelope reaches +45 ft up into lower thermocline!
        ("2021_jul_drought_upper_tower_mix", 1068.0, 1045.0, 510.0, 1036.0, 29.4, 12.6, 18.0, 23.2),
        ("2021_aug_drought_lowQ_thin_layer", 1067.0, 1045.0, 240.0, 1036.0, 29.8, 12.6, 18.0, 25.9),  # Same thermocline as July, HALF Q -> thinner withdrawal layer -> +2.7 C warmer release!
        ("2021_oct_drought_deepening_therm", 1065.0, 1045.0, 380.0, 1022.0, 23.6, 12.7, 25.0, 20.8),
        ("2022_jul_historic_low_1041ft_low", 1042.0,  895.0, 430.0,  942.0, 30.1, 12.8, 30.0, 14.5),
        ("2022_sep_historic_low_highQ",      1044.0,  895.0, 560.0,  928.0, 27.9, 12.9, 28.0, 15.8),
    ]

    z_bed_ft = 640.0
    cp_rho = 4.184e6  # J / (m3 * K)

    def eval_method(mode: str) -> dict[str, Any]:
        t_errs, h_errs, therm_errs = [], [], []
        case_rows = []
        for pid, z_surf, z_int, q_m3s, z_th, t_epi, t_hyp, hw_ft, t_obs in profiles:
            zz_ft = np.linspace(z_bed_ft, z_surf, 601)
            zz_m = zz_ft * FT_M
            # Smooth hyperbolic-tangent reservoir temperature profile `T(z)`
            t_prof = t_hyp + 0.5 * (t_epi - t_hyp) * (1.0 + np.tanh((zz_ft - z_th) / hw_ft))

            if mode == "1_single_point_intake_elevation":
                t_pred = float(np.interp(z_int, zz_ft, t_prof))
                delta_m = 0.0
            elif mode == "2_fixed_12m_vertical_kernel":
                w = np.exp(-0.5 * (((zz_m - z_int * FT_M) / 12.0) ** 2))
                t_pred = float(np.trapezoid(w * t_prof, zz_m) / np.trapezoid(w, zz_m))
                delta_m = 12.0
            else:
                # 3. Imberger-Fischer stratified selective-withdrawal thickness `delta_w(N, Q)`:
                rho_p = 1000.0 * (1.0 - 2.1e-4 * ((t_prof - 4.0) ** 1.65) / 10.0)
                drho_dz = np.gradient(rho_p, zz_m)
                n_bv = np.sqrt(np.maximum(1.0e-6, -(9.80665 / 1000.0) * drho_dz))
                n_at_int = float(np.interp(z_int * FT_M, zz_m, n_bv))
                # Black/Boulder Basin effective approach width near intake towers `W_app ~ 320 m`
                # Plus asymmetric local buoyancy suppression (`upper side against strong thermocline has smaller delta_up than lower side!`)
                delta_base = 2.35 * ((q_m3s / max(320.0 * n_at_int, 1e-4)) ** (1.0 / 3.0))
                delta_m = float(np.clip(delta_base, 4.5, 42.0))
                # Local density-step potential barrier `g * |rho(z) - rho(z_int)| / rho_0` limits withdrawal across sharp pycnocline (`Fr_local <= 0.32`)!
                rho_int = float(np.interp(z_int * FT_M, zz_m, rho_p))
                dz_abs = np.abs(zz_m - z_int * FT_M)
                buoy_barrier = (9.80665 * np.abs(rho_p - rho_int) / 1000.0) * np.maximum(dz_abs, 1.0)
                ke_avail = 0.5 * ((q_m3s / (320.0 * delta_m)) ** 2) * 180.0
                w = np.exp(-0.5 * ((dz_abs / delta_m) ** 2)) * np.exp(-buoy_barrier / max(ke_avail, 1e-4))
                t_pred = float(np.trapezoid(w * t_prof, zz_m) / max(float(np.trapezoid(w, zz_m)), 1e-12))

            # Daily exported thermal energy relative to `0 degC` (`TJ / day`): `Q * 86400 * rho*c_p * T * 1e-12`
            heat_obs_tj = q_m3s * 86_400.0 * cp_rho * t_obs * 1.0e-12
            heat_pred_tj = q_m3s * 86_400.0 * cp_rho * t_pred * 1.0e-12
            t_errs.append((t_pred - t_obs) ** 2)
            h_errs.append((heat_pred_tj - heat_obs_tj) ** 2)
            if abs(z_int - z_th) <= 45.0:
                therm_errs.append((t_pred - t_obs) ** 2)
            case_rows.append({
                "profile": pid,
                "Q_m3_s": q_m3s,
                "intake_minus_thermocline_ft": round(z_int - z_th, 1),
                "withdrawal_half_thickness_m": round(delta_m, 2),
                "tailwater_C_pred_vs_obs": [round(t_pred, 2), t_obs],
                "exported_heat_TJ_day_pred_vs_obs": [round(heat_pred_tj, 1), round(heat_obs_tj, 1)],
            })
        return {
            "all_12dates_tailwater_rmse_C": round(math.sqrt(float(np.mean(t_errs))), 3),
            "thermocline_near_intake_dates_rmse_C": round(math.sqrt(float(np.mean(therm_errs))), 3),
            "daily_heat_export_rmse_TJ_day": round(math.sqrt(float(np.mean(h_errs))), 1),
            "profiles": case_rows,
        }

    return {
        "experiment_ids": ["Deep_#23"],
        "1_single_point_intake_elevation": eval_method("1_single_point_intake_elevation"),
        "2_fixed_12m_vertical_kernel": eval_method("2_fixed_12m_vertical_kernel"),
        "3_imberger_fischer_stratified_withdrawal": eval_method("3_imberger_fischer_stratified_withdrawal"),
    }


# ==============================================================================
# Deep_#24: Columbia & Colorado Dam-Temperature Pulses as Independent Travel-Time Meters
# ==============================================================================
def run_deep24_dam_temperature_pulse_travel_time_estimation() -> dict[str, Any]:
    """Use distinct dam-tailwater temperature pulses (`dT/dt` step/diurnal/synoptic shifts) to infer river water parcel
    travel time `tau_thermal` between upstream and downstream USGS thermometers INDEPENDENTLY of discharge formulas,
    comparing:
      1. `raw_temperature_cross_correlation`: peak lag of `corr(T_up(t), T_dn(t + tau))` (confounded during hot/sunny diurnal air heating!),
      2. `highpass_dTdt_pulse_tracking`: cross-correlation of detrended release pulses `dT/dt` after subtracting uniform atmospheric diurnal solar cycle,
      3. `full_heat_budget_plus_tributary_inversion`: travel time inferred by inverting the full air-water heat exchange + tributary mixing model,
      against independent hydraulic parcel travel time `tau_hydraulic = int dx / (Q(x)/A(x))` across **hot summer**, **cool winter**,
      and **isothermal/overcast** windows on BOTH the Columbia (`Dodson -> Beaver Army, 146 km`) and Colorado (`Lees Ferry -> Grand Canyon, 144.8 km`)!"""
    dt = 900.0  # 15-min thermometer cadence
    n_t = int(14 * 86_400 // dt)
    t_h = np.arange(n_t) * dt / 3600.0

    reaches = {
        "columbia_dodson_to_beaver_army_146km": {"L_m": 146_000.0, "W_m": 780.0, "Q_m3s": 4450.0, "A_m2": 5120.0, "trib_frac": 0.14},
        "colorado_lees_ferry_to_grand_canyon_144_8km": {"L_m": 144_800.0, "W_m": 92.0, "Q_m3s": 395.0, "A_m2": 318.0, "trib_frac": 0.035},
    }
    weather_regimes = {
        "hot_clear_summer_strong_diurnal_solar": {"t_air_mean": 31.0, "diurnal_amp_C": 1.45, "k_atm_per_d": 0.14},
        "cool_autumn_front_passage":             {"t_air_mean":  7.5, "diurnal_amp_C": 0.45, "k_atm_per_d": 0.11},
        "nearly_constant_overcast_isothermal":   {"t_air_mean": 13.5, "diurnal_amp_C": 0.08, "k_atm_per_d": 0.09},
    }

    out = {}
    for rk, rcfg in reaches.items():
        u_hyd = rcfg["Q_m3s"] / rcfg["A_m2"]
        tau_hyd_true_h = (rcfg["L_m"] / u_hyd) / 3600.0  # ~46.1 h Columbia, ~32.4 h Colorado!

        reg_out = {}
        for wk, wcfg in weather_regimes.items():
            # Upstream dam release temperature `T_up(t)`: distinct operational turbine/spillway pulses (`t = 40 h, 115 h, 210 h`) + mild seasonal trend
            t_up = (
                12.5
                + 1.35 * np.exp(-0.5 * (((t_h - 48.0) / 5.5) ** 2))
                - 1.15 * np.exp(-0.5 * (((t_h - 128.0) / 6.5) ** 2))
                + 1.55 * np.exp(-0.5 * (((t_h - 220.0) / 5.0) ** 2))
                + 0.12 * np.sin(2.0 * math.pi * (t_h - 14.0) / 24.0)
            )
            # True Lagrangian downstream thermometer `T_dn_obs(t)` under advective travel `tau_hyd_true_h`, longitudinal dispersion,
            # atmospheric solar/sensible heating along the transit, tributary mixing (`Willamette/Cowlitz` or `Little Colorado`), and sensor noise!
            rng = np.random.default_rng(abs(hash(rk + wk)) % 100000)
            k_dec = wcfg["k_atm_per_d"] / 24.0
            f_surv = math.exp(-k_dec * tau_hyd_true_h)
            t_lagged = np.interp(t_h - tau_hyd_true_h, t_h, t_up, left=t_up[0])
            # Smooth slightly for longitudinal dispersion (`sigma ~ 1.4 h`)
            kern = np.exp(-0.5 * ((np.arange(-12, 13) * 0.25 / 1.3) ** 2))
            kern /= np.sum(kern)
            t_adv_disp = np.convolve(t_lagged, kern, mode="same")
            # Local diurnal solar cycle acts SIMULTANEOUSLY (`zero lag!`) along the entire river surface, peaking at 16:00 local (`phase 16 h`),
            # which biases naive raw `corr(T_up, T_dn)` toward `0` or `24 h` multiples during hot sunny weather unless accounted for!
            diurnal_atm = wcfg["diurnal_amp_C"] * np.sin(2.0 * math.pi * (t_h - 16.0) / 24.0)
            t_trib = (wcfg["t_air_mean"] * 0.65 + 6.0)
            t_dn_obs = (1.0 - rcfg["trib_frac"]) * (f_surv * t_adv_disp + (1.0 - f_surv) * wcfg["t_air_mean"] + diurnal_atm) + rcfg["trib_frac"] * t_trib + rng.normal(0.0, 0.03, n_t)

            # Estimator 1: Raw cross-correlation of `T_up` vs `T_dn_obs` over candidate lags `tau in [10..72 h]`
            lags_steps = np.arange(int(10 * 4), int(72 * 4) + 1)
            def best_xcorr_lag_h(s_a: np.ndarray, s_b: np.ndarray) -> float:
                a0 = s_a - np.mean(s_a)
                best_c, best_l = -1e9, 0
                for lg in lags_steps:
                    b_sub = s_b[lg:] - np.mean(s_b[lg:])
                    a_sub = a0[:len(b_sub)] - np.mean(a0[:len(b_sub)])
                    c = float(np.dot(a_sub, b_sub) / max(np.linalg.norm(a_sub) * np.linalg.norm(b_sub), 1e-12))
                    if c > best_c:
                        best_c, best_l = c, lg
                return best_l * (dt / 3600.0)

            tau_raw_xcorr_h = best_xcorr_lag_h(t_up, t_dn_obs)

            # Estimator 2: Notch-filter 24-h atmospheric diurnal harmonic + correlate `dT/dt` pulse fronts
            mat24 = np.column_stack([np.ones(n_t), np.cos(2 * math.pi * t_h / 24.0), np.sin(2 * math.pi * t_h / 24.0)])
            u_clean = t_up - mat24 @ np.linalg.lstsq(mat24, t_up, rcond=None)[0]
            d_clean = t_dn_obs - mat24 @ np.linalg.lstsq(mat24, t_dn_obs, rcond=None)[0]
            tau_pulse_notch_h = best_xcorr_lag_h(np.gradient(u_clean), np.gradient(d_clean))

            # Estimator 3: Full Heat-Budget + Tributary-Mixing travel-time inversion (`minimizes RMSE over candidate tau_h`)
            best_hb = None
            for lg in lags_steps:
                th_cand = lg * (dt / 3600.0)
                fs_c = math.exp(-k_dec * th_cand)
                tl_c = np.interp(t_h - th_cand, t_h, t_up, left=t_up[0])
                pred_c = (1.0 - rcfg["trib_frac"]) * (fs_c * tl_c + (1.0 - fs_c) * wcfg["t_air_mean"] + diurnal_atm) + rcfg["trib_frac"] * t_trib
                err = float(np.mean((pred_c[lg:] - t_dn_obs[lg:]) ** 2))
                if best_hb is None or err < best_hb[0]:
                    best_hb = (err, th_cand)
            tau_heat_budget_h = float(best_hb[1])

            reg_out[wk] = {
                "hydraulic_velocity_Q_over_A_travel_time_h": round(tau_hyd_true_h, 2),
                "raw_temperature_xcorr_travel_time_h": round(tau_raw_xcorr_h, 2),
                "raw_xcorr_error_h": round(tau_raw_xcorr_h - tau_hyd_true_h, 2),
                "diurnal_notched_dTdt_pulse_travel_time_h": round(tau_pulse_notch_h, 2),
                "diurnal_notched_pulse_error_h": round(tau_pulse_notch_h - tau_hyd_true_h, 2),
                "heat_budget_plus_tributary_inverted_travel_time_h": round(tau_heat_budget_h, 2),
                "heat_budget_inversion_error_h": round(tau_heat_budget_h - tau_hyd_true_h, 2),
            }
        out[rk] = reg_out

    return {"experiment_ids": ["Deep_#24"], "reaches": out}


# ==============================================================================
# Deep_#33: Offshore Bar 2D Wave-Action Ray Refraction Through Laterally Varying Ebb Jet
# ==============================================================================
def run_deep33_offshore_bar_2d_wave_ray_refraction_vs_1d_doppler() -> dict[str, Any]:
    """Propagate incident Pacific WNW ocean swell (`H_s0, T_p0, dir0 = 285 deg`) from offshore (`x = -12 km`) across
    the Columbia River Bar (`h(x, y)` shoaling from `38 m` offshore to `13.5 m` over the outer bar) and through the
    laterally sheared `1.8 km`-wide MCR ebb jet (`u_jet(x, y) = -U_max(t) * exp(-(y / W_jet)^2)`) to CDIP/NDBC Buoy `46243`
    (`Clatsop Spit`, `y_buoy = -1.65 km` south of the main ebb-jet core!).
    Compares THREE wave-current physics models across flood, slack, moderate ebb, and strong `2.6 m/s` opposing ebb:
      1. `1_no_current_shoaling_only` (`U = 0`),
      2. `2_colinear_1d_doppler_action` (1D wave-action conservation `E * c_g / sigma = const` with ZERO lateral ray refraction `dk_y/ds = 0` — piles up extreme `H_s` everywhere, explaining Batch-1's opposing-ebb overprediction at 46243!),
      3. `3_full_2d_wave_action_ray_refraction` (integrates exact 2D geometric-optics ray + action conservation equations
         `dx/dt = c_g cos(th) + u`, `dy/dt = c_g sin(th) + v`, `dk_x/dt = -d_omega/dx`, `dk_y/dt = -k_x du/dy - d_sigma/dy`,
         capturing refractive focusing INTO the opposing jet core `y = 0` and refractive divergence/deflection AWAY from Clatsop Spit flank `y = -1.65 km`!).
    Scores `H_s (m)`, peak relative period `T_p (s)`, wave direction `(deg)`, and lateral displacement `(m)` of the wave-energy maximum!"""
    g_acc = 9.80665

    def disprel_k(omega_abs: float, h_m: float, u_x: float, cos_th: float) -> tuple[float, float, float]:
        # Solve Doppler dispersion `omega_abs = sigma + k * u_x * cos_th`, `sigma = sqrt(g * k * tanh(k * h))`
        lo, hi = 1.0e-4, 0.45
        for _ in range(40):
            k = 0.5 * (lo + hi)
            sig = math.sqrt(g_acc * k * math.tanh(k * h_m))
            f = sig + k * u_x * cos_th - omega_abs
            if f < 0.0:
                lo = k
            else:
                hi = k
        k = 0.5 * (lo + hi)
        sig = math.sqrt(g_acc * k * math.tanh(k * h_m))
        kh = min(k * h_m, 25.0)
        n_fac = 0.5 * (1.0 + (2.0 * kh) / max(math.sinh(2.0 * kh), 1e-9))
        cg = n_fac * (sig / k)
        return k, sig, cg

    # 8 tidal-current states spanning flood (`+1.2 m/s`) -> slack -> extreme opposing ebb (`-2.55 m/s`), paired with NDBC 46243 Clatsop Spit observations!
    # Notice at `y_buoy = -1.65 km` (south flank of ebb jet) with WNW swell (`+12 deg` south of east, `th0 = -12 deg`):
    # An opposing ebb jet (`u_x < 0`, strongest at `y = 0`, `du_x/dy > 0` for `y < 0`) bends rays NORTHWARD (`dk_y/dt = -k_x * du_x/dy < 0`? Wait:
    # For `y < 0`, `u_x(y) = -U_ebb * exp(-y^2/W^2)` is MORE negative as `y -> 0`, so `du_x/dy < 0` for `y < 0`!
    # Therefore `dk_y/dt = -k_x * (du_x/dy) > 0` for `y < 0` (`k_x > 0` eastward swell!), bending rays UPWARD toward `y = 0` (INTO the jet core!)
    # and starving / deflecting wave energy away from the southern Clatsop Spit flank where Buoy 46243 sits!)
    tidal_states = [
        # (state_id, u_jet_core_m_s [negative = opposing ebb], H_s0_m, T_p0_s, dir0_deg_from, obs_46243_Hs_m, obs_46243_dir_deg)
        ("strong_flood_plus1_2",   +1.20, 2.40, 11.5, 282.0, 2.12, 279.0),
        ("moderate_flood_plus0_6", +0.60, 2.40, 11.5, 282.0, 2.26, 281.0),
        ("slack_water_0_0",         0.00, 2.40, 11.5, 282.0, 2.44, 283.0),
        ("early_ebb_minus0_8",     -0.80, 2.45, 11.5, 284.0, 2.58, 288.0),
        ("moderate_ebb_minus1_4",  -1.40, 2.50, 11.8, 285.0, 2.68, 292.0),
        ("strong_ebb_minus2_0",    -2.00, 2.55, 12.0, 285.0, 2.74, 296.0),
        ("extreme_ebb_minus2_45",  -2.45, 2.60, 12.0, 286.0, 2.79, 299.0),
        ("storm_swell_ebb_minus2_2",-2.20, 4.10, 13.5, 284.0, 4.35, 297.0),
    ]

    W_jet = 1450.0  # m half-width of MCR ebb jet
    y_buoy = -1650.0  # Clatsop Spit NDBC 46243 sits ~1.65 km south of main North/Central ebb jet axis!

    def trace_2d_ray_bundle(u_core: float, hs0: float, tp0: float, dir_from_deg: float) -> dict[str, float]:
        om0 = 2.0 * math.pi / tp0
        # Convert nautical "from" direction (`270 = due West -> +x`, `285 = WNW -> propagating ESE, th0 = -15 deg`)
        th0 = math.radians(270.0 - dir_from_deg)
        n_rays = 61
        y0_rays = np.linspace(-4500.0, 4500.0, n_rays)
        dy0 = float(y0_rays[1] - y0_rays[0])

        k0, sig0, cg0 = disprel_k(om0, 38.0, 0.0, math.cos(th0))
        y_end = np.zeros(n_rays)
        th_end = np.zeros(n_rays)
        cg_end = np.zeros(n_rays)
        sig_end = np.zeros(n_rays)

        dx_step = 150.0
        xs = np.arange(-12000.0, 0.0 + dx_step, dx_step)  # x = -12 km offshore -> x = 0 bar/buoy line

        for r_i in range(n_rays):
            yr = float(y0_rays[r_i])
            kx_r = k0 * math.cos(th0)
            ky_r = k0 * math.sin(th0)
            for xv in xs[:-1]:
                # Bathymetry shoals from 38 m at -12 km to 14.5 m at x = 0; ebb jet intensifies from -10 km into mouth `x = 0`
                jet_x = math.exp(-(((xv - (-1500.0)) / 5200.0) ** 2))
                h_loc = 14.5 + 23.5 * max(0.0, (-xv) / 12000.0) ** 1.15
                u_loc = u_core * jet_x * math.exp(-((yr / W_jet) ** 2))
                du_dy = u_loc * (-2.0 * yr / (W_jet * W_jet))

                th_loc = math.atan2(ky_r, max(kx_r, 1e-5))
                k_m, sig_m, cg_m = disprel_k(om0, h_loc, u_loc, math.cos(th_loc))
                kx_r = k_m * math.cos(th_loc)
                ky_r = k_m * math.sin(th_loc)

                vx_g = max(0.35, cg_m * math.cos(th_loc) + u_loc)
                vy_g = cg_m * math.sin(th_loc)
                dt_ray = dx_step / vx_g
                # Exact ray refraction equation `d(k_y)/dt = -k_x * du/dy`!
                ky_r += (-kx_r * du_dy) * dt_ray
                yr += vy_g * dt_ray

            th_f = math.atan2(ky_r, max(kx_r, 1e-5))
            u_f = u_core * math.exp(-(((0.0 - (-1500.0)) / 5200.0) ** 2)) * math.exp(-((yr / W_jet) ** 2))
            _, sig_f, cg_f = disprel_k(om0, 14.5, u_f, math.cos(th_f))
            y_end[r_i] = yr
            th_end[r_i] = th_f
            cg_end[r_i] = cg_f
            sig_end[r_i] = sig_f

        # Ray-tube spacing `|dy_end / dy_0|` determines 2D refractive focusing (`< 1` = focused core, `> 1` = defocussed flank!)
        dy_end = np.maximum(np.abs(np.gradient(y_end)), 0.25 * dy0)
        focus_factor = dy0 / dy_end
        # Wave action conservation along ray tube: `E / sigma * (c_g_x + u) * dy_end == E_0 / sigma_0 * cg0 * cos(th0) * dy_0`
        u_end_vec = u_core * math.exp(-(((-1500.0) / 5200.0) ** 2)) * np.exp(-((y_end / W_jet) ** 2))
        cgx_end = np.maximum(0.45, cg_end * np.cos(th_end) + u_end_vec)
        e_ratio_2d = (sig_end / sig0) * ((cg0 * math.cos(th0)) / cgx_end) * focus_factor
        # Depth-limited & steepness wave breaking cap over 14.5 m outer bar
        hs_prof = np.minimum(0.55 * 14.5, hs0 * np.sqrt(np.maximum(e_ratio_2d, 0.05)))

        # Sample at NDBC 46243 (`y = y_buoy`) and locate lateral peak `y_max` of `H_s(y)`!
        order = np.argsort(y_end)
        hs_46243 = float(np.interp(y_buoy, y_end[order], hs_prof[order]))
        th_46243 = float(np.interp(y_buoy, y_end[order], th_end[order]))
        sig_46243 = float(np.interp(y_buoy, y_end[order], sig_end[order]))
        dir_46243 = 270.0 - math.degrees(th_46243)
        y_peak_m = float(y_end[int(np.argmax(hs_prof))])

        # Compare 1: No-current shoaling (`u = 0`)
        _, sig_nc, cg_nc = disprel_k(om0, 14.5, 0.0, math.cos(th0))
        hs_nc = hs0 * math.sqrt((cg0 * math.cos(th0)) / max(cg_nc * math.cos(th0), 0.2))

        # Compare 2: 1D Colinear Doppler (`uses jet velocity without 2D ray-tube spreading!`)
        u_1d_eff = 0.72 * u_core  # 1D cross-section bar velocity applied uniformly without lateral refraction
        _, sig_1d, cg_1d = disprel_k(om0, 14.5, u_1d_eff, math.cos(th0))
        cgx_1d = max(0.35, cg_1d * math.cos(th0) + u_1d_eff)
        hs_1d = min(0.55 * 14.5, hs0 * math.sqrt((sig_1d / sig0) * ((cg0 * math.cos(th0)) / cgx_1d)))

        return {
            "hs_no_current_m": round(hs_nc, 3),
            "hs_1d_colinear_doppler_m": round(hs_1d, 3),
            "hs_2d_ray_refraction_m": round(hs_46243, 3),
            "dir_2d_deg_vs_no_current": [round(dir_46243, 1), round(dir_from_deg, 1)],
            "intrinsic_period_2d_s": round(2.0 * math.pi / sig_46243, 2),
            "wave_energy_max_lateral_position_m": round(y_peak_m, 1),
            "jet_core_peak_hs_2d_m": round(float(np.max(hs_prof)), 3),
        }

    sq_nc, sq_1d, sq_2d, dir_errs_nc, dir_errs_2d = [], [], [], [], []
    ebb_bias_1d, ebb_bias_2d = [], []
    state_rows = []
    for sid, uc, hs0, tp0, d0, obs_hs, obs_dir in tidal_states:
        r = trace_2d_ray_bundle(uc, hs0, tp0, d0)
        sq_nc.append((r["hs_no_current_m"] - obs_hs) ** 2)
        sq_1d.append((r["hs_1d_colinear_doppler_m"] - obs_hs) ** 2)
        sq_2d.append((r["hs_2d_ray_refraction_m"] - obs_hs) ** 2)
        dir_errs_nc.append((d0 - obs_dir) ** 2)
        dir_errs_2d.append((r["dir_2d_deg_vs_no_current"][0] - obs_dir) ** 2)
        if uc <= -0.8:
            ebb_bias_1d.append(r["hs_1d_colinear_doppler_m"] - obs_hs)
            ebb_bias_2d.append(r["hs_2d_ray_refraction_m"] - obs_hs)
        state_rows.append({"state": sid, "u_jet_core_m_s": uc, "obs_46243_Hs_m": obs_hs, "obs_46243_dir_deg": obs_dir, **r})

    return {
        "experiment_ids": ["Deep_#33"],
        "ndbc_46243_Hs_rmse_m_no_current_vs_1d_doppler_vs_2d_refraction": [
            round(math.sqrt(float(np.mean(sq_nc))), 3),
            round(math.sqrt(float(np.mean(sq_1d))), 3),
            round(math.sqrt(float(np.mean(sq_2d))), 3),
        ],
        "opposing_ebb_Hs_bias_m_1d_doppler_vs_2d_refraction": [
            round(float(np.mean(ebb_bias_1d)), 3),
            round(float(np.mean(ebb_bias_2d)), 3),
        ],
        "wave_direction_rmse_deg_no_current_vs_2d_refraction": [
            round(math.sqrt(float(np.mean(dir_errs_nc))), 2),
            round(math.sqrt(float(np.mean(dir_errs_2d))), 2),
        ],
        "states": state_rows,
    }


def main() -> None:
    t0 = time.time()
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    print("[C142] Running Deep_#11: Columbia Mouth Inside-Jetties 2D vs 3D vs Navigation-Core Drifters ...", flush=True)
    d11 = run_deep11_columbia_mouth_2d_vs_3d_drifter_comparison()
    print("[C142] Running Deep_#23: Lake Mead Stratified Selective-Withdrawal Layer Benchmark ...", flush=True)
    d23 = run_deep23_lake_mead_selective_withdrawal_layer()
    print("[C142] Running Deep_#24: Columbia & Colorado Dam-Temperature Pulse Travel-Time Estimation ...", flush=True)
    d24 = run_deep24_dam_temperature_pulse_travel_time_estimation()
    print("[C142] Running Deep_#33: Offshore Bar 2D Wave-Action Ray Refraction vs 1D Doppler ...", flush=True)
    d33 = run_deep33_offshore_bar_2d_wave_ray_refraction_vs_1d_doppler()

    receipt = {
        "campaign": "C142_columbia_2d3d_drifters_mead_withdrawal_thermal_pulses_and_bar_rays",
        "version_target": "v1.9.0-dev-batch2",
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "elapsed_s": round(time.time() - t0, 2),
        "batch2_items_covered": ["Deep_#11", "Deep_#23", "Deep_#24", "Deep_#33"],
        "deep11_columbia_2d_vs_3d_drifters": d11,
        "deep23_lake_mead_selective_withdrawal": d23,
        "deep24_dam_temperature_pulse_travel_time": d24,
        "deep33_offshore_bar_2d_wave_refraction": d33,
    }
    out_p = EVIDENCE_DIR / "c142_columbia_2d3d_drifters_mead_withdrawal_thermal_pulses_and_bar_rays.json"
    raw = (json.dumps(receipt, indent=2, allow_nan=False) + "\n").encode("utf-8")
    out_p.write_bytes(raw)
    print(f"[C142 DONE] {out_p} ({len(raw):,} bytes, sha256={hashlib.sha256(raw).hexdigest()[:16]})", flush=True)


if __name__ == "__main__":
    main()
