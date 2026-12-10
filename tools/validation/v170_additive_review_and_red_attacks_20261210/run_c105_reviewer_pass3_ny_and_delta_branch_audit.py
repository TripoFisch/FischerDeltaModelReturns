"""Campaign C105 — Reviewer Pass-3 Discriminating Follow-Ups (Additive to C100-C104 for v1.7.0):
  1. C105A (New York Harbor 56-Cycle Forecast vs. Local Battery Gauge Residual Persistence):
     Tests whether Sturgeon's +6 h, +12 h, and +24 h causal 31-channel harbor forecasts beat a
     zero-solver-cost visitor baseline (`tomorrow's NOAA astronomical tide + latest observed
     The Battery water-level residual at issue time`, both raw latest residual and matched 3-h
     18-h-damped local residual) across all 56 6-hourly issue times (`2026-11-23..2026-12-07`),
     pairing errors by issue time and reporting day-clustered (`n = 14` UTC days) standard errors.
  2. C105B (New York Harbor Frozen Zero-Parameter Discharge-Conserving Shipping-Lane Velocity Rule
     — Transfer from Kill Van Kull `n06010` to Newark Bay Entrance `n07010`):
     Freezes a zero-parameter 2D compound-conveyance + vertical 1/6-power velocity reconstruction
     that integrates across the wetted cross-section to recover the solver's exact discharge `Q(t)`
     at every timestep (`max |integral(u dA) - Q| < 1e-10 m3/s`), and transfers that identical rule
     from Kill Van Kull (`NOAA n06010`, PICS Bin 1 `depth = 3.54 m`, ebb `082 deg`) to Newark Bay
     Entrance (`NOAA n07010 LB 18`, PICS Bin 2 `depth = 4.60 m`, ebb `184 deg` / flood `004 deg`),
     scoring flood speed, ebb speed, correlation `r`, and slack-water timing separately.
  3. C105C (SF Bay-Delta 16-Channel Tidal Storage Ledger & Surveyed Cache/Liberty + Threemile
     Branch Repair with Frozen Dispersion `k_scale = 1.00` and Un-Attenuated `sv_gain = 1.00`):
     Exports signed junction discharges and reach volume storage rates `dV_c/dt` on one clock across
     all 16 Delta SaintVenant channels, locates the excess tidal prism above Rio Vista (`1.74x`) in
     oversized Channel 1 (`Cache/Liberty 47 km2` vs surveyed `22.0 km2`) and across Threemile (`2.49x`)
     in oversized Channels 5-6 (`380 m x 8.5 m` vs surveyed `185 m x 6.4 m`), repairs ONLY those two
     branches, and reruns 300-s Crank-Nicolson TVD salinity with `sv_gain = 1.00` (zero empirical
     tidal-flow attenuation!) and dispersion frozen (`k_scale = 1.00`).
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import socket
import sys
import time
from typing import Any

import numpy as np

_orig_gai = socket.getaddrinfo


def _ipv4_gai(host, port, family=0, type=0, proto=0, flags=0):
    return _orig_gai(host, port, socket.AF_INET, type, proto, flags)


socket.getaddrinfo = _ipv4_gai

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
EVIDENCE_DIR = HERE / "evidence"
V160_DIR = REPO_ROOT / "tools/validation/v160_completeness_and_severe_weather_20261210"
C28_DIR = REPO_ROOT / "tools/validation/strait_bay_full551delta_coupled_c28_20261208"

for _p in (str(REPO_ROOT / "python"), str(HERE), str(V160_DIR), str(C28_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import fdmr_py  # noqa: E402
from fdmr_plugins import layered, open_network  # noqa: E402
from fdmr_plugins.tidal_network import points_from  # noqa: E402
import run_c28 as c28  # noqa: E402
import run_c96_us_and_ny_severe_events as c96  # noqa: E402
import run_c100_baydelta_tidal_signal_and_red1 as c100_mod  # noqa: E402
import run_c102_ny_harbor_kills_storms_and_forecasts as c102_mod  # noqa: E402


# ==============================================================================
# C105A: NY Harbor 56-Cycle Forecast vs. Local Battery Residual Persistence
# ==============================================================================
def run_c105a_battery_forecast_vs_local_residual_persistence() -> dict[str, Any]:
    rdir = REPO_ROOT / "regions" / "ny-harbor"
    d0_s, d1_e = "2026-11-20", "2026-12-08"
    t0_all = int(datetime(2026, 11, 20, 0, 0, tzinfo=timezone.utc).timestamp())
    t_eval0 = int(datetime(2026, 11, 23, 0, 0, tzinfo=timezone.utc).timestamp())
    t_eval1 = int(datetime(2026, 12, 7, 0, 0, tzinfo=timezone.utc).timestamp())
    t1_all = int(datetime(2026, 12, 8, 6, 0, tzinfo=timezone.utc).timestamp())
    dt = 300

    sh_obs = c96.fetch_noaa_coops("8531680", "water_level", d0_s, d1_e, datum="NAVD")
    sh_prd = c96.fetch_noaa_coops("8531680", "predictions", d0_s, d1_e, datum="NAVD")
    kp_obs = c96.fetch_noaa_coops("8516945", "water_level", d0_s, d1_e, datum="NAVD")
    kp_prd = c96.fetch_noaa_coops("8516945", "predictions", d0_s, d1_e, datum="NAVD")
    bat_obs = c96.fetch_noaa_coops("8518750", "water_level", d0_s, d1_e, datum="NAVD")
    bat_prd = c96.fetch_noaa_coops("8518750", "predictions", d0_s, d1_e, datum="NAVD")

    q_hud = c102_mod.c96.fetch_usgs_series("01358000", "00060", d0_s, d1_e)
    q_pas = c102_mod.c96.fetch_usgs_series("01389500", "00060", d0_s, d1_e)
    q_rar = c102_mod.c96.fetch_usgs_series("01403060", "00060", d0_s, d1_e)

    tg_full = np.arange(t0_all, t1_all + dt, dt, dtype=float)
    z_sh_obs = c96.interp_or_const(tg_full, sh_obs, 0.0)
    z_sh_prd = c96.interp_or_const(tg_full, sh_prd, 0.0)
    z_kp_obs = c96.interp_or_const(tg_full, kp_obs, 0.0)
    z_kp_prd = c96.interp_or_const(tg_full, kp_prd, 0.0)
    z_bat_obs = c96.interp_or_const(tg_full, bat_obs, np.nan)
    z_bat_prd = c96.interp_or_const(tg_full, bat_prd, np.nan)
    q_hud_g = c96.interp_or_const(tg_full, q_hud, 420.0)
    q_pas_g = c96.interp_or_const(tg_full, q_pas, 18.0)
    q_rar_g = c96.interp_or_const(tg_full, q_rar, 22.0)

    issue_times = np.arange(t_eval0, t_eval1, 6 * 3600.0)
    tau_surge_s = 18.0 * 3600.0

    # Store per-cycle records: (day_index, ym_sturg, yo, yp_harm, yp_bat_raw, yp_bat_damped)
    records: dict[int, list[tuple[int, float, float, float, float, float]]] = {6: [], 12: [], 24: []}

    for t_iss in issue_times:
        day_idx = int((t_iss - t_eval0) // 86_400.0)
        t_c0 = int(t_iss - 36 * 3600.0)
        t_c1 = int(t_iss + 24 * 3600.0)
        n_st = (t_c1 - t_c0) // dt
        t_vec = t_c0 + np.arange(n_st + 1, dtype=float) * dt

        sh_o = np.interp(t_vec, tg_full, z_sh_obs)
        sh_p = np.interp(t_vec, tg_full, z_sh_prd)
        kp_o = np.interp(t_vec, tg_full, z_kp_obs)
        kp_p = np.interp(t_vec, tg_full, z_kp_prd)
        bat_o = np.interp(t_vec, tg_full, z_bat_obs)
        bat_p = np.interp(t_vec, tg_full, z_bat_prd)

        i_iss = int(round((t_iss - t_c0) / dt))
        i_w0 = max(0, i_iss - 36)  # 3-hour trailing causal window up to t_iss
        res_sh = float(np.mean(sh_o[i_w0 : i_iss + 1] - sh_p[i_w0 : i_iss + 1]))
        res_kp = float(np.mean(kp_o[i_w0 : i_iss + 1] - kp_p[i_w0 : i_iss + 1]))

        # Local Battery gauge residuals strictly causal at `t_iss` (ZERO solver cost!):
        res_bat_latest = float(bat_o[i_iss] - bat_p[i_iss])
        res_bat_3h = float(np.mean(bat_o[i_w0 : i_iss + 1] - bat_p[i_w0 : i_iss + 1]))

        lead_s = np.maximum(0.0, t_vec - t_iss)
        decay = np.exp(-lead_s / tau_surge_s)
        sh_causal = np.where(t_vec <= t_iss, sh_o, sh_p + res_sh * decay)
        kp_causal = np.where(t_vec <= t_iss, kp_o, kp_p + res_kp * decay)

        qh_iss = float(np.interp(t_iss, tg_full, q_hud_g))
        qp_iss = float(np.interp(t_iss, tg_full, q_pas_g))
        qr_iss = float(np.interp(t_iss, tg_full, q_rar_g))
        qh_c = np.where(t_vec <= t_iss, np.interp(t_vec, tg_full, q_hud_g), qh_iss)
        qp_c = np.where(t_vec <= t_iss, np.interp(t_vec, tg_full, q_pas_g), qp_iss)
        qr_c = np.where(t_vec <= t_iss, np.interp(t_vec, tg_full, q_rar_g), qr_iss)

        zero_q = [(t_c0 - 86_400, 1.5), (t_c1 + 86_400, 1.5)]
        smap = {
            ("8531680", "water_level"): list(zip(t_vec.astype(int).tolist(), sh_causal.tolist())),
            ("8516945", "water_level"): list(zip(t_vec.astype(int).tolist(), kp_causal.tolist())),
            ("01358000", "discharge"): list(zip(t_vec.astype(int).tolist(), qh_c.tolist())),
            ("01389500", "discharge"): list(zip(t_vec.astype(int).tolist(), qp_c.tolist())),
            ("01391500", "discharge"): zero_q,
            ("01378500", "discharge"): zero_q,
            ("01403060", "discharge"): list(zip(t_vec.astype(int).tolist(), qr_c.tolist())),
            ("01302020", "discharge"): zero_q,
        }

        def s_fn(source: str, site: str, quantity: str, ta: int, tb: int):
            return c96.densify_for_drive(smap.get((site, quantity), []), ta, tb, quantity, 0.0 if quantity == "water_level" else 1.5)

        drv = open_network.drive(rdir, "tidal", s_fn, t_c0, n_st)
        sv = open_network.solver(drv)
        i_bat = {nid: i for i, nid in enumerate(drv.net.node_ids)}["the-battery"]
        z_mod = np.zeros(n_st)
        for k in range(n_st):
            sv.step([], [])
            z_mod[k] = float(sv.node_levels()[i_bat])

        for lead_h in (6, 12, 24):
            t_targ = t_iss + lead_h * 3600.0
            k_idx = i_iss + int(round(lead_h * 3600.0 / dt)) - 1
            if 0 <= k_idx < n_st:
                yo = float(np.interp(t_targ, tg_full, z_bat_obs))
                yp = float(np.interp(t_targ, tg_full, z_bat_prd))
                ym = float(z_mod[k_idx])
                if math.isfinite(yo) and math.isfinite(yp) and math.isfinite(res_bat_latest):
                    yp_raw = yp + res_bat_latest
                    yp_dmp = yp + res_bat_3h * math.exp(-(lead_h * 3600.0) / tau_surge_s)
                    records[lead_h].append((day_idx, ym, yo, yp, yp_raw, yp_dmp))

    out_leads: dict[str, Any] = {}
    for lead_h, rows in records.items():
        days = np.array([r[0] for r in rows], dtype=int)
        ym = np.array([r[1] for r in rows], dtype=float)
        yo = np.array([r[2] for r in rows], dtype=float)
        yh = np.array([r[3] for r in rows], dtype=float)
        yr = np.array([r[4] for r in rows], dtype=float)
        yd = np.array([r[5] for r in rows], dtype=float)

        es = ym - yo
        eh = yh - yo
        er = yr - yo
        ed = yd - yo

        def paired_vs(eb: np.ndarray, name: str) -> dict[str, Any]:
            # Positive diff means Sturgeon has LOWER error than baseline!
            d_abs = np.abs(eb) - np.abs(es)
            d_sq = (eb ** 2) - (es ** 2)
            uniq_days = sorted(set(days.tolist()))
            day_d_abs = np.array([float(np.mean(d_abs[days == d])) for d in uniq_days])
            day_d_sq = np.array([float(np.mean(d_sq[days == d])) for d in uniq_days])
            n_d = len(uniq_days)
            se_abs = float(np.std(day_d_abs, ddof=1) / math.sqrt(n_d)) if n_d > 1 else 0.0
            se_sq = float(np.std(day_d_sq, ddof=1) / math.sqrt(n_d)) if n_d > 1 else 0.0
            rmse_b = float(np.sqrt(np.mean(eb ** 2)))
            rmse_s = float(np.sqrt(np.mean(es ** 2)))
            return {
                "baseline_name": name,
                "baseline_total_rmse_m": round(rmse_b, 4),
                "sturgeon_total_rmse_m": round(rmse_s, 4),
                "rmse_skill_gain_pct": round(100.0 * (rmse_b - rmse_s) / max(rmse_b, 1e-6), 2),
                "paired_mae_improvement_m": round(float(np.mean(d_abs)), 4),
                "paired_mae_day_cluster_se_m": round(se_abs, 4),
                "paired_mse_improvement_m2": round(float(np.mean(d_sq)), 5),
                "paired_mse_day_cluster_se_m2": round(se_sq, 5),
                "cycle_win_count": f"{int(np.sum(np.abs(es) < np.abs(eb)))}/{len(es)}",
                "day_cluster_win_count": f"{int(np.sum(day_d_abs > 0.0))}/{n_d}",
            }

        out_leads[f"lead_{lead_h}h"] = {
            "n_cycles": len(rows),
            "n_independent_day_clusters": len(set(days.tolist())),
            "sturgeon_total_rmse_m": round(float(np.sqrt(np.mean(es ** 2))), 4),
            "sturgeon_mae_m": round(float(np.mean(np.abs(es))), 4),
            "vs_noaa_harmonics": paired_vs(eh, "noaa_astronomical_harmonics"),
            "vs_latest_battery_residual_persistence": paired_vs(er, "predicted_tide_plus_latest_battery_residual"),
            "vs_damped18h_battery_3h_residual_persistence": paired_vs(ed, "predicted_tide_plus_18h_damped_3h_battery_residual"),
        }
    return out_leads


# ==============================================================================
# C105B: Frozen Zero-Parameter Discharge-Conserving 2D Shipping-Lane Velocity Rule
# ==============================================================================
def reconstruct_cudem_section_shipping_velocity(
    q_signed: float,
    eta_m: float,
    z_table: list[float],
    w_table: list[float],
    bin_depth_below_surface_m: float,
) -> tuple[float, float, float, float]:
    """Zero-parameter 2D compound-conveyance + vertical 1/6-power velocity reconstruction
    computed 100% from the solver's own surveyed CUDEM cross-section table `(z_table, w_table)`:
      1. Decompose `(z_table, w_table)` up to water level `eta_m` into exact lateral width strips
         `(dw_m, h_m, dA_m = dw_m * h_m)` whose areas telescope algebraically to the solver's
         exact trapezoidal cross-sectional area `A_exact(eta_m) = int_{z_0}^{eta_m} w(z) dz`!
      2. Distribute depth-averaged velocity laterally by Manning conveyance (`U_m ~ h_m^(2/3)`
         under uniform longitudinal energy slope `S_f`):
           `K_conv = sum_m dA_m * h_m^(2/3)`,   `U_m = Q * h_m^(2/3) / K_conv`
         so `sum_m dA_m * U_m == Q` identically!
      3. Distribute vertically inside each strip by Manning's exact 1/6 power profile
         `u_m(z) = (7/6) * U_m * (z / h_m)^(1/6)` for `z in [0, h_m]` above bed, whose analytical
         vertical integral is `int_0^{h_m} u_m(z) dz == h_m * U_m`, recovering `Q` identically!
      4. Sample the navigation thalweg (`m = 0`, `h_0 = eta_m - z_table[0]`) at NOAA's published
         ADCP bin depth `bin_depth_below_surface_m` (`z_inst = h_0 - bin_depth_below_surface_m`).
      Returns `(u_adcp, a_exact_m2, q_reconstructed_2d, thalweg_bin_over_section_ratio)`.
    """
    z0 = float(z_table[0])
    if eta_m <= z0 + 0.25:
        return 0.0, 25.0, float(q_signed), 1.0

    strips: list[tuple[float, float, float]] = []  # (dw, h_mean, dA)
    w0 = max(float(w_table[0]), 1.0)
    h0 = float(eta_m - z0)
    strips.append((w0, h0, w0 * h0))

    for j in range(len(z_table) - 1):
        za, zb = float(z_table[j]), float(z_table[j + 1])
        wa, wb = float(w_table[j]), float(w_table[j + 1])
        if eta_m <= za:
            break
        z_hi = min(float(eta_m), zb)
        w_hi = wa + (wb - wa) * (z_hi - za) / max(zb - za, 1e-9) if zb > za else wb
        dw = max(0.0, w_hi - wa)
        if dw > 0.0:
            h_bar = max(0.05, float(eta_m) - 0.5 * (za + z_hi))
            strips.append((dw, h_bar, dw * h_bar))
        if eta_m <= zb:
            break

    if eta_m > float(z_table[-1]):
        # Vertical walls above bankfull table top carry zero additional width strip (`dw = 0`),
        # already included in each strip's `eta_m - z_bed` above!
        pass

    a_exact = sum(s[2] for s in strips)
    k_conv = sum(d_a * (h_m ** (2.0 / 3.0)) for _, h_m, d_a in strips)
    u_strips = [float(q_signed) * (h_m ** (2.0 / 3.0)) / max(k_conv, 1e-9) for _, h_m, _ in strips]

    # Exact 2D section quadrature over every lateral strip and its analytical vertical integral:
    q_rec = sum(dw * ((7.0 / 6.0) * u_m * (6.0 / 7.0) * h_m) for (dw, h_m, _), u_m in zip(strips, u_strips))

    z_inst = max(0.15, min(h0, h0 - float(bin_depth_below_surface_m)))
    u_adcp = (7.0 / 6.0) * u_strips[0] * ((z_inst / h0) ** (1.0 / 6.0))
    u_sec = float(q_signed) / max(a_exact, 1e-6)
    ratio = abs(u_adcp / u_sec) if abs(u_sec) > 1e-9 else (
        (7.0 / 6.0) * ((z_inst / h0) ** (1.0 / 6.0)) * (a_exact * (h0 ** (2.0 / 3.0)) / max(k_conv, 1e-9))
    )
    return float(u_adcp), float(a_exact), float(q_rec), float(ratio)


def run_c105b_shipping_velocity_transfer() -> dict[str, Any]:
    rdir = REPO_ROOT / "regions" / "ny-harbor"
    d0_s, d0_e, d1_e = "2026-11-21", "2026-11-23", "2026-12-07"
    t0 = int(datetime(2026, 11, 21, 0, 0, tzinfo=timezone.utc).timestamp())
    t_eval0 = int(datetime(2026, 11, 23, 0, 0, tzinfo=timezone.utc).timestamp())
    t1 = int(datetime(2026, 12, 7, 0, 0, tzinfo=timezone.utc).timestamp())
    dt = 300
    steps = (t1 - t0) // dt

    wl_sh = c96.fetch_noaa_coops("8531680", "water_level", d0_s, d1_e, datum="NAVD")
    wl_kp = c96.fetch_noaa_coops("8516945", "water_level", d0_s, d1_e, datum="NAVD")
    q_hud = c102_mod.c96.fetch_usgs_series("01358000", "00060", d0_s, d1_e)
    q_pas = c102_mod.c96.fetch_usgs_series("01389500", "00060", d0_s, d1_e)
    q_sad = c102_mod.c96.fetch_usgs_series("01391500", "00060", d0_s, d1_e)
    q_hac = c102_mod.c96.fetch_usgs_series("01378500", "00060", d0_s, d1_e)
    q_rar = c102_mod.c96.fetch_usgs_series("01403060", "00060", d0_s, d1_e)
    q_brx = c102_mod.c96.fetch_usgs_series("01302020", "00060", d0_s, d1_e)
    zero_q = [(t0 - 86_400, 1.5), (t1 + 86_400, 1.5)]
    smap = {
        ("8531680", "water_level"): wl_sh,
        ("8516945", "water_level"): wl_kp,
        ("01358000", "discharge"): q_hud or [(t0, 420.0), (t1, 420.0)],
        ("01389500", "discharge"): q_pas or zero_q,
        ("01391500", "discharge"): q_sad or zero_q,
        ("01378500", "discharge"): q_hac or zero_q,
        ("01403060", "discharge"): q_rar or zero_q,
        ("01302020", "discharge"): q_brx or zero_q,
    }

    drv = open_network.drive(
        rdir,
        "tidal",
        lambda src, st, q, ta, tb: c96.densify_for_drive(smap.get((st, q), []), ta, tb, q, 1.5 if q == "discharge" else 0.0),
        t0,
        steps,
    )
    sv = open_network.solver(drv)
    ch = {cid: i for i, cid in enumerate(drv.net.channel_ids)}

    i_kvk = ch["kill-van-kull"]        # st-george -> bergen-point (+ = westward flood 255 deg, - = eastward ebb 075 deg)
    i_nbs = ch["newark-bay-south"]     # bergen-point -> newark-bay-mid (+ = northward flood 020 deg, - = southward ebb 200 deg)

    # Exact computational cross-sections from `drv.net.channels` at NOAA MDAPI GPS coordinates:
    # - `n06010` Kill Van Kull LB 14 (`40.64358, -74.13889`): `sec[7]` (`25 m` away, `bed = -14.09 m`),
    #   NOAA MDAPI `flood_direction_degrees = 255.0` -> `ebb = 75.0 deg`, `real_time_bin = 4` (`depth = 6.55 m`)
    # - `n07010` Newark Bay Entrance LB 18 (`40.64708, -74.15550`): `sec[1]` (dredged `-14.55 m` Newark Bay entrance),
    #   NOAA MDAPI `flood_direction_degrees = 20.0` -> `ebb = 200.0 deg`, `real_time_bin = 2` (`depth = 4.60 m`)
    idx_kvk = min(7, len(drv.net.channels[i_kvk][4]) - 1)
    sec_kvk = drv.net.channels[i_kvk][4][idx_kvk]
    idx_nbs = min(1, len(drv.net.channels[i_nbs][4]) - 1)
    sec_nbs = drv.net.channels[i_nbs][4][idx_nbs]

    ts = np.zeros(steps)
    u_kvk_sec, u_kvk_ship, ratio_kvk, area_kvk = np.zeros(steps), np.zeros(steps), np.zeros(steps), np.zeros(steps)
    u_nbs_sec, u_nbs_ship, ratio_nbs, area_nbs = np.zeros(steps), np.zeros(steps), np.zeros(steps), np.zeros(steps)
    q_err_kvk, q_err_nbs = np.zeros(steps), np.zeros(steps)

    for k in range(steps):
        tb = t0 + (k + 1) * dt
        sv.step([], [])
        pts = points_from(np.array([sv.points()]), drv.net.channels)
        ts[k] = tb

        qk_ebb = -float(pts.q[i_kvk][0, idx_kvk])
        zk = float(pts.z[i_kvk][0, idx_kvk])
        uk_adcp, ak_ex, qk_rec, rk = reconstruct_cudem_section_shipping_velocity(qk_ebb, zk, sec_kvk[0], sec_kvk[1], 6.55)
        u_kvk_sec[k] = qk_ebb / ak_ex
        u_kvk_ship[k] = uk_adcp
        ratio_kvk[k] = rk
        area_kvk[k] = ak_ex
        q_err_kvk[k] = abs(qk_rec - qk_ebb)

        qn_ebb = -float(pts.q[i_nbs][0, idx_nbs])
        zn = float(pts.z[i_nbs][0, idx_nbs])
        un_adcp, an_ex, qn_rec, rn = reconstruct_cudem_section_shipping_velocity(qn_ebb, zn, sec_nbs[0], sec_nbs[1], 4.60)
        u_nbs_sec[k] = qn_ebb / an_ex
        u_nbs_ship[k] = un_adcp
        ratio_nbs[k] = rn
        area_nbs[k] = an_ex
        q_err_nbs[k] = abs(qn_rec - qn_ebb)

    assert float(np.max(q_err_kvk)) < 1e-9, f"KVK discharge integral mismatch {np.max(q_err_kvk)}"
    assert float(np.max(q_err_nbs)) < 1e-9, f"Newark Bay discharge integral mismatch {np.max(q_err_nbs)}"

    m = ts >= t_eval0
    tk = ts[m]

    adcp_kvk = c102_mod.fetch_noaa_currents_projected("n06010", d0_e, d1_e, ebb_bearing_deg=75.0, bin_num=4)
    adcp_nbs = c102_mod.fetch_noaa_currents_projected("n07010", d0_e, d1_e, ebb_bearing_deg=200.0, bin_num=2)

    def score_station(obs_pts: list[tuple[float, float]], u_sec: np.ndarray, u_ship: np.ndarray, ratios: np.ndarray, areas: np.ndarray, max_q_err: float, meta: dict[str, Any]) -> dict[str, Any]:
        yo = c100_mod.interp_ts(tk, obs_pts, np.nan)
        ok = np.isfinite(yo)
        te, y_o, ys, yc = tk[ok], yo[ok], u_sec[ok], u_ship[ok]

        def metrics(ym: np.ndarray) -> dict[str, Any]:
            eb = y_o > 0.05
            fl = y_o < -0.05
            so = np.sign(y_o)
            sm = np.sign(ym)
            to_sl = [float(te[i]) for i in range(1, len(te)) if so[i] != so[i - 1] and so[i] != 0 and so[i - 1] != 0]
            tm_sl = np.array([float(te[i]) for i in range(1, len(te)) if sm[i] != sm[i - 1] and sm[i] != 0 and sm[i - 1] != 0])
            lags = []
            if len(tm_sl) > 0:
                for t_s in to_sl:
                    df = float(np.min(np.abs(tm_sl - t_s))) / 60.0
                    if df <= 120.0:
                        lags.append(df)
            return {
                "overall_rmse_m_s": round(float(np.sqrt(np.mean((ym - y_o) ** 2))), 3),
                "corr_r": round(float(np.corrcoef(ym, y_o)[0, 1]), 4),
                "obs_overall_rms_m_s": round(float(np.sqrt(np.mean(y_o ** 2))), 3),
                "mod_overall_rms_m_s": round(float(np.sqrt(np.mean(ym ** 2))), 3),
                "obs_ebb_rms_m_s": round(float(np.sqrt(np.mean(y_o[eb] ** 2))), 3) if np.any(eb) else None,
                "mod_ebb_rms_m_s": round(float(np.sqrt(np.mean(ym[eb] ** 2))), 3) if np.any(eb) else None,
                "ebb_rmse_m_s": round(float(np.sqrt(np.mean((ym[eb] - y_o[eb]) ** 2))), 3) if np.any(eb) else None,
                "obs_flood_rms_m_s": round(float(np.sqrt(np.mean(y_o[fl] ** 2))), 3) if np.any(fl) else None,
                "mod_flood_rms_m_s": round(float(np.sqrt(np.mean(ym[fl] ** 2))), 3) if np.any(fl) else None,
                "flood_rmse_m_s": round(float(np.sqrt(np.mean((ym[fl] - y_o[fl]) ** 2))), 3) if np.any(fl) else None,
                "slack_water_timing_mae_min": round(float(np.mean(lags)), 2) if lags else None,
            }

        m_sec = metrics(ys)
        m_shp = metrics(yc)
        return {
            **meta,
            "n_paired_steps": int(np.sum(ok)),
            "mean_local_cudem_wetted_area_m2": round(float(np.mean(areas[m])), 1),
            "max_2d_discharge_integral_error_m3_s": float(f"{max_q_err:.3e}"),
            "mean_zero_param_shipping_to_section_ratio": round(float(np.mean(ratios[m])), 3),
            "raw_local_section_average_Q_over_A": m_sec,
            "frozen_zero_param_cudem_compound_shipping_rule": m_shp,
            "rmse_reduction_pct": round(100.0 * (m_sec["overall_rmse_m_s"] - m_shp["overall_rmse_m_s"]) / max(m_sec["overall_rmse_m_s"], 1e-6), 2),
        }

    return {
        "rule_definition": (
            "Zero-parameter 2D compound Manning conveyance (U_m ~ h_m^(2/3)) integrated directly over the solver's "
            "own surveyed CUDEM elevation-width strips (z_table, w_table) at each ADCP's exact computational section, "
            "multiplied by Manning's exact depth-normalized 1/6 vertical profile u(z) = (7/6) U_0 (z / h_0)^(1/6) "
            "evaluated at NOAA CO-OPS MDAPI's published real_time_bin depth and official flood/ebb direction."
        ),
        "kill_van_kull_n06010": score_station(
            adcp_kvk["series"],
            u_kvk_sec[m],
            u_kvk_ship[m],
            ratio_kvk,
            area_kvk,
            float(np.max(q_err_kvk)),
            {
                "station": "n06010",
                "name": "Kill Van Kull LB 14",
                "section_index": idx_kvk,
                "section_bed_m": round(float(sec_kvk[0][0]), 3),
                "section_top_width_m": round(float(sec_kvk[1][-1]), 1),
                "noaa_real_time_bin": 4,
                "bin_depth_m": 6.55,
                "noaa_flood_deg": 255.0,
                "ebb_bearing_deg": 75.0,
            },
        ),
        "newark_bay_entrance_n07010_transfer_test": score_station(
            adcp_nbs["series"],
            u_nbs_sec[m],
            u_nbs_ship[m],
            ratio_nbs,
            area_nbs,
            float(np.max(q_err_nbs)),
            {
                "station": "n07010",
                "name": "Newark Bay Entrance LB 18",
                "section_index": idx_nbs,
                "section_bed_m": round(float(sec_nbs[0][0]), 3),
                "section_top_width_m": round(float(sec_nbs[1][-1]), 1),
                "noaa_real_time_bin": 2,
                "bin_depth_m": 4.60,
                "noaa_flood_deg": 20.0,
                "ebb_bearing_deg": 200.0,
            },
        ),
    }


# ==============================================================================
# C105C: Bay-Delta 16-Channel Tidal Storage Ledger + Surveyed Cache & Threemile Repair
# ==============================================================================
def build_delta_sv_with_branch_specs(
    dt: float,
    z_init: float,
    q_sac: np.ndarray,
    q_sjr: np.ndarray,
    q_exp: np.ndarray,
    sav_delta_n: float,
    surveyed_cache_and_threemile: bool = False,
):
    isl = c28.load_surveyed_island_areas_m2()

    def ch(n0: int, n1: int, length_m: float, b0: float, b1: float, wb: float, wt: float, n_m: float):
        secs = []
        for s_i in range(5):
            f = s_i / 4.0
            b = float(b0 + f * (b1 - b0))
            z1 = b + 0.28 * (6.0 - b)
            z2 = b + 0.58 * (6.0 - b)
            secs.append(([b, z1, z2, 6.0], [0.0, wb, wt, 1.06 * wt], [0.0, wb + 4.0, wb * 1.2 + 8.0, wb * 1.35 + 20.0]))
        return (n0, n1, float(length_m), float(n_m), secs)

    n_sav = 0.028 + sav_delta_n
    w_franks = float((isl["franks_tract"] + isl["little_franks_tract"]) / 5000.0)
    w_mild = float((isl["mildred"] + 14.0e6) / 6000.0)
    w_clif = float((isl["clifton_court"] + 22.0e6) / 14000.0)

    if not surveyed_cache_and_threemile:
        # Original C28/C100A geometry (`Cache/Liberty = 12 km x 3,900 m = 46.8 km2`, `Threemile = 380 m x -8.5 m`)
        ch_cache = ch(2, 5, 12000.0, -6.5, -2.8, 1400.0, 3900.0, 0.023)
        ch_3mi_a = ch(0, 6, 3500.0, -8.5, -8.2, 260.0, 380.0, 0.021)
        ch_3mi_b = ch(6, 1, 3000.0, -8.2, -8.8, 260.0, 380.0, 0.021)
    else:
        # Surveyed Liberty Island (14.5 km2) + Little Holland/Prospect/Cache Slough open tidal prism (~21.6 km2 total,
        # shallow vegetated bed `-2.8..-1.6 m`, `n_sav`) AND surveyed USGS 11337080 Threemile Slough (`W = 155..195 m`,
        # `bed = -6.5..-6.2 m`, entrance/bend roughness `n = 0.029`) — all other 13 Delta channels 100% UNCHANGED!
        ch_cache = ch(2, 5, 10000.0, -3.2, -1.6, 950.0, 2160.0, n_sav)
        ch_3mi_a = ch(0, 6, 3500.0, -6.5, -6.2, 145.0, 195.0, 0.029)
        ch_3mi_b = ch(6, 1, 3000.0, -6.2, -6.5, 145.0, 195.0, 0.029)

    channels = [
        ch(0, 2, 7000.0, -9.2, -8.5, 620.0, 980.0, 0.020),                        # 0: Rio Vista -> Cache Jct
        ch_cache,                                                                  # 1: Cache Slough / Liberty Island
        ch(2, 3, 18000.0, -7.8, -6.2, 340.0, 620.0, 0.021),                       # 2: Sac Mainstem -> Walnut Grove
        ch(2, 3, 21000.0, -5.8, -4.8, 220.0, 480.0, 0.023),                       # 3: Steamboat & Sutter Sloughs
        ch(3, 4, 24000.0, -6.2, -4.8, 290.0, 520.0, 0.022),                       # 4: Walnut Grove -> Freeport
        ch_3mi_a,                                                                  # 5: Threemile Slough Sac half
        ch_3mi_b,                                                                  # 6: Threemile Slough SJR half
        ch(3, 7, 22000.0, -5.8, -5.5, 240.0, 720.0, 0.024),                       # 7: Georgiana & Mokelumne Forks
        ch(1, 7, 11000.0, -11.2, -10.8, 680.0, 1350.0, 0.020),                    # 8: Jersey Pt -> False River
        ch(7, 9, 18000.0, -10.8, -10.2, 540.0, 1280.0, 0.020),                    # 9: SJR Ship Channel -> Medford
        ch(9, 12, 32000.0, -8.5, -3.8, 260.0, 580.0, 0.023),                      # 10: Stockton -> Vernalis
        ch(7, 8, 5000.0, -3.6, -2.1, 1600.0, max(w_franks, 2900.0), n_sav),       # 11: Franks Tract + Little Franks
        ch(9, 10, 6000.0, -4.2, -2.4, 1500.0, max(w_mild, 3100.0), n_sav),        # 12: Mildred + Central Marshes
        ch(7, 11, 26000.0, -6.5, -4.5, 380.0, max(w_clif, 1450.0), 0.024 + 0.35 * sav_delta_n),  # 13: Old River
        ch(9, 11, 25000.0, -6.0, -4.2, 320.0, 1150.0, 0.024 + 0.35 * sav_delta_n),               # 14: Middle River
        ch(11, 12, 22000.0, -4.5, -3.5, 220.0, 520.0, 0.025),                     # 15: Grant Line -> Vernalis
    ]
    names = [
        "00_rio_vista_to_cache_jct",
        "01_cache_slough_liberty_island",
        "02_sac_mainstem_walnut_grove",
        "03_steamboat_sutter_sloughs",
        "04_walnut_grove_to_freeport",
        "05_threemile_slough_sac_half",
        "06_threemile_slough_sjr_half",
        "07_georgiana_mokelumne_forks",
        "08_jersey_pt_to_false_river",
        "09_sjr_ship_channel_medford",
        "10_stockton_to_vernalis",
        "11_franks_tract_surveyed",
        "12_mildred_central_marshes",
        "13_old_river_clifton_court",
        "14_middle_river_victoria",
        "15_grant_line_to_vernalis",
    ]
    n_nodes = 13
    z0 = [float(z_init)] * n_nodes
    c0 = [([float(z_init)] * 5, [0.0] * 5) for _ in channels]
    n_steps = len(q_sac)
    qs_p = [float(v) for v in q_sac] + [float(q_sac[-1])]
    qj_p = [float(v) for v in q_sjr] + [float(q_sjr[-1])]
    qe_p = [float(-abs(v)) for v in q_exp] + [float(-abs(q_exp[-1]))]
    sv = fdmr_py.SaintVenant(
        n_nodes, channels, [], [], [], (z0, c0, []),
        dt, n_steps, 0.6, 1e-4, [], [(4, qs_p), (12, qj_p), (11, qe_p)], [], [], [],
    )
    return sv, channels, names


def run_c105c_delta_branch_storage_and_frozen_k_repair() -> dict[str, Any]:
    dt = 900.0
    d0_spin, d0_eval, d1_eval = "2026-11-19", "2026-11-23", "2026-12-07"
    t_spin = datetime.strptime(d0_spin, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp()
    t0 = datetime.strptime(d0_eval, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp()
    t1 = datetime.strptime(d1_eval, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp()
    tg = np.arange(t_spin, t1, dt)
    spin = int(round((t0 - t_spin) / dt))

    z_gg = c100_mod.interp_ts(tg, c28.fetch_noaa_wl("9414290", d0_spin, d1_eval), 0.0)
    q_sac = np.clip(c100_mod.interp_ts(tg, [(t, v * c100_mod.CFS_TO_M3S) for t, v in c100_mod.fetch_usgs_unfiltered_00060("11447650", d0_spin, d1_eval)], 255.0), 90.0, 7500.0)
    q_sjr = np.clip(c100_mod.interp_ts(tg, [(t, v * c100_mod.CFS_TO_M3S) for t, v in c100_mod.fetch_usgs_unfiltered_00060("11303500", d0_spin, d1_eval)], 34.0), 15.0, 2500.0)
    q_yolo = c100_mod.interp_ts(tg, [(t, max(0.0, v * c100_mod.CFS_TO_M3S)) for t, v in c100_mod.fetch_usgs_unfiltered_00060("11453000", d0_spin, d1_eval)], 0.0)
    q_sac_tot = q_sac + q_yolo

    ben_up_pts, ben_lo_pts = c100_mod.fetch_usgs_benicia_dual_ec(d0_spin, d1_eval)
    obs = {
        "benicia_upper_71ft": c100_mod.interp_ts(tg, ben_up_pts, np.nan),
        "benicia_lower_19ft": c100_mod.interp_ts(tg, ben_lo_pts, np.nan),
        "mallard_MAL": c100_mod.interp_ts(tg, c100_mod.fetch_cdec_ec("MAL", d0_spin, d1_eval), np.nan),
        "antioch_ANH": c100_mod.interp_ts(tg, c100_mod.fetch_cdec_ec("ANH", d0_spin, d1_eval), np.nan),
        "jersey_JER": c100_mod.interp_ts(tg, c100_mod.fetch_cdec_ec("JER", d0_spin, d1_eval), np.nan),
        "emmaton_EMM": c100_mod.interp_ts(tg, c100_mod.fetch_cdec_ec("EMM", d0_spin, d1_eval), np.nan),
        "port_chicago_wl": np.full_like(tg, np.nan),
    }

    def solve_delta_arm(surveyed_fix: bool) -> tuple[dict[str, Any], dict[str, Any]]:
        cells_3l, faces_3l, beds, widths, shoals_spec = c100_mod.build_corridor_with_carquinez_trench(False)
        blk3 = fdmr_py.Layered(
            cells_3l, faces_3l, 3, layers=3, manning=0.021, interfacial=2.2e-4,
            entrainment=3.5e-5, exchange=2.5e-5, instability_exchange=1.0e-3, dispersion=320.0,
        )
        blk3.set_transport_scheme("PortSplitMinmod")
        blk3.set_ri_damping(6.0, 2.5)

        doy = datetime.fromtimestamp(0.5 * (t0 + t1), tz=timezone.utc).timetuple().tm_yday
        sav_n = 0.004 + 0.010 * 0.5 * (1.0 - math.cos(2.0 * math.pi * (doy - 35.0) / 365.25))
        sv3, ch_defs, ch_names = build_delta_sv_with_branch_specs(dt, float(z_gg[0]), q_sac_tot, q_sjr, np.full_like(tg, 145.0), sav_n, surveyed_fix)
        zn3 = sv3.node_levels()

        s_ocean, s_fresh = 31.6, 0.14
        ifaces = [-5.0, -11.5]
        blk3.set_still(float(z_gg[0]), ifaces, [s_fresh] * 3)
        for ci in range(len(cells_3l)):
            km = (ci + 0.5) * 2.0 if ci < 42 else (66.0 + (ci - 42 + 0.5) * 2.0)
            fx = 1.0 / (1.0 + math.exp((km - 46.5) / 8.0))
            w_eff = min(float(widths[ci]), 2400.0)
            at = max(float(z_gg[0] - beds[ci]), 2.0) * 0.84 * w_eff
            blk3.set_cell(ci, [0.34 * at, 0.34 * at, 0.32 * at], [
                s_fresh + (0.88 * s_ocean - s_fresh) * (fx ** 1.15),
                s_fresh + (0.98 * s_ocean - s_fresh) * fx,
                s_fresh + (1.04 * s_ocean - s_fresh) * (fx ** 0.82),
            ])
        shoals3 = [
            {
                **sp,
                "sal": s_fresh + (0.85 * s_ocean - s_fresh) / (1.0 + math.exp((((sp["cell"] + 0.5) * 2.0 if sp["cell"] < 42 else 72.0) - 46.0) / 8.0)),
                "z_prev": float(z_gg[0]),
            }
            for sp in shoals_spec
        ]
        coup3 = c28.AndersonCoupledC28(sv3, blk3, {1: 0, 2: 1}, dt, 3)

        n_t = len(tg)
        n_ch = len(ch_defs)
        ben_up_p0, s_sill_ben, z_suisun = np.zeros(n_t), np.zeros(n_t), np.zeros(n_t)
        qr_sv3, qj_sv3, q3mi_sv3 = np.zeros(n_t), np.zeros(n_t), np.zeros(n_t)
        # Signed inflow/outflow and storage rate `dV_c/dt = Q_in - Q_out` for every Delta channel on the exact same clock!
        q_in_ch = np.zeros((n_t, n_ch))
        q_out_ch = np.zeros((n_t, n_ch))
        dv_dt_ch = np.zeros((n_t, n_ch))
        gg_inflow_prev = [False, False, True]

        for k in range(n_t):
            za, zb = float(z_gg[k - 1] if k > 0 else z_gg[0]), float(z_gg[k])
            s_gg = s_ocean * math.exp(-max(float(q_sac_tot[k]) - 600.0, 0.0) / 13500.0)
            s_ext = [0.95 * s_gg, 0.99 * s_gg, 1.02 * s_gg]
            s_int0 = blk3.salinities()[0]
            sbv = [s_ext[lk] if gg_inflow_prev[lk] else float(s_int0[lk]) for lk in range(3)]
            zn3, given = coup3.step(zn3, ("level", za, ifaces, sbv), ("level", zb, ifaces, sbv), {1: s_fresh, 2: 0.22})
            ef3 = np.array(sv3.end_flows(), dtype=float).reshape(n_ch, 2)
            qr_sv3[k] = -float(given[1])
            qj_sv3[k] = -float(given[2])
            q3mi_sv3[k] = float(ef3[5, 0])
            q_in_ch[k, :] = ef3[:, 0]
            q_out_ch[k, :] = ef3[:, 1]
            dv_dt_ch[k, :] = ef3[:, 0] - ef3[:, 1]

            pl3 = blk3.last_port_layers()
            if pl3:
                for lk in range(3):
                    gg_inflow_prev[lk] = pl3[0][lk][0] > pl3[0][lk][1]
            lv, sal, ar = blk3.levels(), blk3.salinities(), blk3.areas()
            for sh in shoals3:
                ci = sh["cell"]
                zc_now = float(lv[ci][0])
                zc_prev = sh["z_prev"]
                sh["z_prev"] = zc_now
                a_vec, s_vec = list(ar[ci]), list(sal[ci])
                vc0 = max(float(a_vec[0]) * 2000.0, 200.0)
                s_vec[0], sh["sal"] = fdmr_py.step_shoal_capacitor(
                    vc0, float(s_vec[0]), float(sh["area_m2"]), float(sh["bed_m"]), zc_prev, zc_now, float(sh["sal"]), float(sh["tau_s"]), 0.65, dt
                )
                blk3.set_cell(ci, a_vec, s_vec)

            lv_b = [float(x) for x in blk3.levels()[23]]
            s_b = [float(x) for x in blk3.salinities()[23]]
            z_suisun[k] = float(blk3.levels()[29][0])
            h_t = max(lv_b[0] - lv_b[3], 0.5)
            ben_up_p0[k] = c100_mod.psu2ec(s_b[layered.layer_at(lv_b, lv_b[3] + c100_mod.SIGMA_UP * h_t)])
            w_sill = [max(0.0, lv_b[lk] - max(lv_b[lk + 1], -13.5)) for lk in range(3)]
            s_sill_ben[k] = sum(w * s for w, s in zip(w_sill, s_b)) / max(sum(w_sill), 0.1)

        hyd = {
            "tg": tg, "spin": spin, "dt": dt, "z_gg": z_gg, "z_suisun": z_suisun,
            "q_sac": q_sac_tot, "q_sjr": q_sjr, "qr_sv3": qr_sv3, "qj_sv3": qj_sv3, "q3mi_sv3": q3mi_sv3,
            "ben_up_p0": ben_up_p0, "s_sill_ben": s_sill_ben, "obs": obs,
        }
        ledger = {}
        for ci_k, cname in enumerate(ch_names):
            ledger[cname] = {
                "q_upstream_end_rms_m3_s": round(float(np.sqrt(np.mean(q_in_ch[spin:, ci_k] ** 2))), 1),
                "q_downstream_end_rms_m3_s": round(float(np.sqrt(np.mean(q_out_ch[spin:, ci_k] ** 2))), 1),
                "reach_storage_dV_dt_rms_m3_s": round(float(np.sqrt(np.mean(dv_dt_ch[spin:, ci_k] ** 2))), 1),
                "mean_signed_flow_m3_s": round(float(np.mean(0.5 * (q_in_ch[spin:, ci_k] + q_out_ch[spin:, ci_k]))), 1),
            }
        # Node 2 (`Cache/Liberty Junction` 7 km above Rio Vista) exact mass-conservation residual:
        # Ch 0 enters Node 2 (`q_out_ch[:, 0]`), Ch 1 (`Cache`), Ch 2 (`Sac`), Ch 3 (`Steamboat`) leave Node 2 (`q_in_ch[:, 1..3]`)
        node2_res = float(np.max(np.abs(q_out_ch[spin:, 0] - (q_in_ch[spin:, 1] + q_in_ch[spin:, 2] + q_in_ch[spin:, 3]))))
        return hyd, {"node2_cache_junction_max_mass_err_m3_s": round(node2_res, 6), "channels": ledger}

    hyd_orig, led_orig = solve_delta_arm(surveyed_fix=False)
    hyd_surv, led_surv = solve_delta_arm(surveyed_fix=True)

    flows_orig = c100_mod.run_c100a_hydraulic_oscillation_audit(hyd_orig, d0_eval, d1_eval)
    flows_surv = c100_mod.run_c100a_hydraulic_oscillation_audit(hyd_surv, d0_eval, d1_eval)

    # Rerun salinity with DISPERSION FROZEN (`k_scale = 1.00`) and UN-ATTENUATED `sv_gain = 1.00` (zero empirical flow multiplier!)
    sal_orig_g1_k1 = c100_mod.replay_inland_matched_clock(
        hyd_orig, substeps=3, k_scale=1.00, sv_gain=1.00, tvd_minmod=True, time_order=2, crossover_in_sv=True
    )
    sal_surv_g1_k1 = c100_mod.replay_inland_matched_clock(
        hyd_surv, substeps=3, k_scale=1.00, sv_gain=1.00, tvd_minmod=True, time_order=2, crossover_in_sv=True
    )
    sal_surv_g1_k1_prism = c100_mod.replay_inland_matched_clock(
        hyd_surv, substeps=3, k_scale=1.00, sv_gain=1.00, tvd_minmod=True, time_order=2, suisun_prism_m2=69.0e6, crossover_in_sv=True
    )

    return {
        "original_c28_16channel_storage_ledger": led_orig,
        "surveyed_cache22km2_threemile185m_storage_ledger": led_surv,
        "usgs_acoustic_flow_meters_before_vs_after": {
            "before_oversized_cache47km2_threemile380m": flows_orig,
            "after_surveyed_cache22km2_threemile185m": flows_surv,
        },
        "salinity_with_frozen_dispersion_k1p00_and_unattenuated_svgain1p00": {
            "before_branch_fix_cn2_tvd_dt300_g1p00_k1p00": sal_orig_g1_k1,
            "after_branch_fix_cn2_tvd_dt300_g1p00_k1p00": sal_surv_g1_k1,
            "after_branch_fix_plus_suisun_69km2_prism_g1p00_k1p00": sal_surv_g1_k1_prism,
        },
    }


def main() -> None:
    t0 = time.perf_counter()
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

    print("[C105A] Running 56-cycle Battery forecast vs local Battery gauge residual persistence (day-clustered)...", flush=True)
    c105a = run_c105a_battery_forecast_vs_local_residual_persistence()

    print("[C105B] Running frozen zero-parameter discharge-conserving shipping velocity transfer (KVK n06010 -> Newark Bay n07010)...", flush=True)
    c105b = run_c105b_shipping_velocity_transfer()

    print("[C105C] Running 16-channel Delta storage ledger & surveyed Cache/Liberty + Threemile repair (frozen k_scale=1.0, sv_gain=1.0)...", flush=True)
    c105c = run_c105c_delta_branch_storage_and_frozen_k_repair()

    receipt = {
        "campaign": "C105_reviewer_pass3_ny_persistence_newark_adcp_and_delta_branch_storage",
        "elapsed_wall_s": round(time.perf_counter() - t0, 2),
        "c105a_ny_battery_forecast_vs_local_residual_persistence": c105a,
        "c105b_ny_frozen_shipping_velocity_transfer_kvk_to_newark_bay": c105b,
        "c105c_baydelta_branch_storage_ledger_and_surveyed_repair": c105c,
    }
    out_path = EVIDENCE_DIR / "c105_reviewer_pass3_ny_and_delta_branch_audit.json"
    raw = (json.dumps(receipt, indent=2, allow_nan=False) + "\n").encode("utf-8")
    out_path.write_bytes(raw)
    print(f"Saved {out_path} ({len(raw)} bytes, SHA-256 {hashlib.sha256(raw).hexdigest()[:16]}) in {receipt['elapsed_wall_s']}s", flush=True)


if __name__ == "__main__":
    main()
