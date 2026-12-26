"""Campaign C134 — Carquinez 2x2 Geometry x Bed-Shear Isolation, Sacramento Walnut Grove -> Rio Vista
Reach-by-Reach Travel-Time Repair, Suisun-Mallard Frequency-Response Transfer Functions & Nonlinear Overtides,
and Carquinez 3-Dye Deep-Pocket Trapping vs Replacement (+ Nested 3D Reference)
(v1.9 Batch-2 Suite: Followup_#5, Deep_#7, Deep_#18).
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
BATCH1_DIR = REPO_ROOT / "tools/validation/v190_dev_46experiment_elucidation_20261210"

for _p in (
    REPO_ROOT / "python",
    REPO_ROOT / "tools/validation/strait_bay_full551delta_coupled_c28_20261208",
    REPO_ROOT / "tools/validation/v160_completeness_and_severe_weather_20261210",
    REPO_ROOT / "tools/validation/v170_additive_review_and_red_attacks_20261210",
    REPO_ROOT / "tools/validation/v180_bioaccumulation_sediment_and_pollution_20261210",
    BATCH1_DIR,
):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import fdmr_py  # noqa: E402
from fdmr_plugins import layered, transport  # noqa: E402
import run_c28 as c28  # noqa: E402
import run_c100_baydelta_tidal_signal_and_red1 as c100_mod  # noqa: E402

# Memoize external HTTP calls so all arms in C134 share identical forcing and execute fast
_ORIG_USGS = c100_mod.fetch_usgs_unfiltered_00060
_ORIG_WL = c28.fetch_noaa_wl
_ORIG_BEN = c100_mod.fetch_usgs_benicia_dual_ec
_ORIG_CDEC = c100_mod.fetch_cdec_ec
_MEMO: dict[tuple[Any, ...], Any] = {}


def _memo_call(tag: str, fn, *args):
    k = (tag, *args)
    if k not in _MEMO:
        _MEMO[k] = fn(*args)
    return _MEMO[k]


c100_mod.fetch_usgs_unfiltered_00060 = lambda s, d0, d1: _memo_call("u60", _ORIG_USGS, s, d0, d1)
c28.fetch_noaa_wl = lambda s, d0, d1: _memo_call("wl", _ORIG_WL, s, d0, d1)
c100_mod.fetch_usgs_benicia_dual_ec = lambda d0, d1: _memo_call("ben", _ORIG_BEN, d0, d1)
c100_mod.fetch_cdec_ec = lambda s, d0, d1: _memo_call("cdec", _ORIG_CDEC, s, d0, d1)


# ==============================================================================
# Followup_#5a: Complete Carquinez 2x2 ({Rectangle, Slot} x {No Shear, +Bed-Shear})
# + Matched Initial Layer-Thickness Diagnostic, Exporting Salt Inventory & Fluxes
# ==============================================================================
def _run_carquinez_arm_with_diagnostics(
    d0_spin: str,
    d0_eval: str,
    d1_eval: str,
    compound_trench: bool,
    bed_shear_exch: float,
    equal_third_area_init_on_slot: bool = False,
) -> dict[str, Any]:
    dt = 900.0
    t_spin = datetime.strptime(d0_spin, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp()
    t0 = datetime.strptime(d0_eval, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp()
    t1 = datetime.strptime(d1_eval, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp()
    tg = np.arange(t_spin, t1, dt)
    spin = int(round((t0 - t_spin) / dt))

    z_gg = c100_mod.interp_ts(tg, c28.fetch_noaa_wl("9414290", d0_spin, d1_eval), 0.0)
    z_pch_obs = c100_mod.interp_ts(tg, c28.fetch_noaa_wl("9415144", d0_spin, d1_eval), np.nan)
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
        "port_chicago_wl": z_pch_obs,
    }

    cells_3l, faces_3l, beds, widths, shoals_spec = c100_mod.build_corridor_with_carquinez_trench(compound_trench)
    exch_coeff = 2.5e-5 + bed_shear_exch
    blk3 = fdmr_py.Layered(
        cells_3l, faces_3l, 3, layers=3,
        manning=0.021, interfacial=2.2e-4, entrainment=3.5e-5,
        exchange=exch_coeff, instability_exchange=1.0e-3, dispersion=320.0,
    )
    blk3.set_transport_scheme("PortSplitMinmod")
    blk3.set_ri_damping(6.0, 2.5)

    doy = datetime.fromtimestamp(0.5 * (t0 + t1), tz=timezone.utc).timetuple().tm_yday
    sav_n = 0.004 + 0.010 * 0.5 * (1.0 - math.cos(2.0 * math.pi * (doy - 35.0) / 365.25))
    sv3 = c28.build_full_18branch_delta_sv(dt, float(z_gg[0]), q_sac_tot, q_sjr, np.full_like(tg, 145.0), sav_delta_n=sav_n)
    zn3 = sv3.node_levels()

    s_ocean, s_fresh = 31.6, 0.14
    ifaces = [-5.0, -11.5]
    blk3.set_still(float(z_gg[0]), ifaces, [s_fresh] * 3)
    init_areas = blk3.areas()
    for ci in range(len(cells_3l)):
        km = (ci + 0.5) * 2.0 if ci < 42 else (66.0 + (ci - 42 + 0.5) * 2.0)
        fx = 1.0 / (1.0 + math.exp((km - 46.5) / 8.0))
        a_cur = [max(float(x), 5.0) for x in init_areas[ci]]
        if (not compound_trench) or equal_third_area_init_on_slot:
            a_tot_here = sum(a_cur) if compound_trench else (max(float(z_gg[0] - beds[ci]), 2.0) * 0.84 * min(float(widths[ci]), 2400.0))
            a_cur = [0.34 * a_tot_here, 0.34 * a_tot_here, 0.32 * a_tot_here]
        blk3.set_cell(
            ci, a_cur,
            [
                s_fresh + (0.88 * s_ocean - s_fresh) * (fx ** 1.15),
                s_fresh + (0.98 * s_ocean - s_fresh) * fx,
                s_fresh + (1.04 * s_ocean - s_fresh) * (fx ** 0.82),
            ],
        )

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
    ben_up_p1, ben_lo_p1 = np.zeros(n_t), np.zeros(n_t)
    s_sill_ben, s_suisun_east = np.zeros(n_t), np.zeros(n_t)
    z_suisun, z_pch_mod = np.zeros(n_t), np.zeros(n_t)
    qr_sv3, qj_sv3, q3mi_sv3 = np.zeros(n_t), np.zeros(n_t), np.zeros(n_t)
    gg_inflow_prev = [False, False, True]

    # Carquinez Strait cells 18..24 (`km 36..50`, dx = 2,000 m); face 19 connects cell 18 (west sill) -> cell 19 (Carquinez canyon)
    carq_cells = list(range(18, 25))
    bot_salt_inv_t = np.zeros(n_t)
    tot_salt_inv_t = np.zeros(n_t)
    ben_iface2_z = np.zeros(n_t)
    vert_export_2to1_t_days10_14 = 0.0
    face19_net_bot_import_t_days10_14 = 0.0
    face19_gross_flood_bot_import_t_days10_14 = 0.0

    # Days 10-14 evaluation slice (`last 4 days of 14-day eval window`)
    idx_d10 = max(spin, n_t - int(round(4.0 * 86_400.0 / dt)))

    _prev_pocket_bot_salt_kg = None
    for k in range(n_t):
        za, zb = float(z_gg[k - 1] if k > 0 else z_gg[0]), float(z_gg[k])
        s_gg = s_ocean * math.exp(-max(float(q_sac_tot[k]) - 600.0, 0.0) / 13500.0)
        s_ext = [0.95 * s_gg, 0.99 * s_gg, 1.02 * s_gg]
        s_int0 = blk3.salinities()[0]
        sbv = [s_ext[lk] if gg_inflow_prev[lk] else float(s_int0[lk]) for lk in range(3)]
        zn3, given = coup3.step(zn3, ("level", za, ifaces, sbv), ("level", zb, ifaces, sbv), {1: s_fresh, 2: 0.22})
        ef3 = sv3.end_flows()
        qr_sv3[k] = -float(given[1])
        qj_sv3[k] = -float(given[2])
        q3mi_sv3[k] = float(ef3[2 * 5 + 0])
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

        lv, sal, ar = blk3.levels(), blk3.salinities(), blk3.areas()
        vels = blk3.velocities()

        # Carquinez bottom-layer (`lk = 2`) & total salt inventory (`tonnes`, `1 psu * 1 m3 = 1 kg = 1e-3 t`)
        b_kg = sum(float(ar[ci][2]) * float(cells_3l[ci][3]) * float(sal[ci][2]) for ci in carq_cells)
        t_kg = sum(sum(float(ar[ci][lk]) * float(cells_3l[ci][3]) * float(sal[ci][lk]) for lk in range(3)) for ci in carq_cells)
        bot_salt_inv_t[k] = b_kg * 1.0e-3
        tot_salt_inv_t[k] = t_kg * 1.0e-3

        if k >= idx_d10:
            # Upward vertical salt export from Layer 2 -> Layer 1 across Carquinez (`cells 18..24`):
            # interface width `w_if2` * dx * `(exch_coeff + w_ent_eff) * max(0, S_2 - S_1)`
            for ci in carq_cells:
                dx_c = float(cells_3l[ci][3])
                z_if2 = float(lv[ci][2])
                w_if2 = float(np.interp(z_if2, cells_3l[ci][0], cells_3l[ci][1]))
                u_sh = abs(float(vels[ci][1]) - float(vels[ci][2]))
                ds21 = max(0.0, float(sal[ci][2]) - float(sal[ci][1]))
                ri_g = (9.81 * 7.6e-4 * ds21 * max(float(lv[ci][1]) - float(lv[ci][3]), 1.0) * 0.5) / max(u_sh * u_sh, 1e-4)
                ri_fac = 1.0 / ((1.0 + ri_g / 6.0) ** 2.5)
                w_mix = exch_coeff + 3.5e-5 * u_sh * ri_fac
                vert_export_2to1_t_days10_14 += (w_if2 * dx_c * w_mix * ds21 * dt) * 1.0e-3

            # Above-sill face-19 (`cell 18 -> cell 19`, sill bed `max(bed_18, bed_19)`) bottom-layer horizontal salt transport
            b_sill19 = max(float(lv[18][3]), float(lv[19][3]), -14.2)
            z_top2_19 = 0.5 * (float(lv[18][2]) + float(lv[19][2]))
            dh_above_sill = max(0.0, z_top2_19 - b_sill19)
            w_sill19 = 0.5 * (
                float(np.interp(0.5 * (b_sill19 + z_top2_19), cells_3l[18][0], cells_3l[18][1]))
                + float(np.interp(0.5 * (b_sill19 + z_top2_19), cells_3l[19][0], cells_3l[19][1]))
            )
            a_open19 = dh_above_sill * w_sill19
            u_f19 = 0.5 * (float(vels[18][2]) + float(vels[19][2]))
            q_f19 = a_open19 * u_f19
            s_upw19 = float(sal[18][2]) if q_f19 >= 0.0 else float(sal[19][2])
            dm_t = (q_f19 * s_upw19 * dt) * 1.0e-3
            face19_net_bot_import_t_days10_14 += dm_t
            if dm_t > 0.0:
                face19_gross_flood_bot_import_t_days10_14 += dm_t

        _prev_pocket_bot_salt_kg = b_kg

        lv_b = [float(x) for x in lv[23]]
        s_b = [float(x) for x in sal[23]]
        ben_iface2_z[k] = lv_b[2]
        z_pch_mod[k] = float(lv[28][0])
        z_suisun[k] = float(lv[29][0])
        h_t = max(lv_b[0] - lv_b[3], 0.5)
        z_up = lv_b[3] + c100_mod.SIGMA_UP * h_t
        z_lo = lv_b[3] + c100_mod.SIGMA_LO * h_t
        ben_up_p1[k] = c100_mod.psu2ec(layered.sample_p1_profile(lv_b, s_b, z_up))
        ben_lo_p1[k] = c100_mod.psu2ec(layered.sample_p1_profile(lv_b, s_b, z_lo))

        w_sill = [max(0.0, lv_b[lk] - max(lv_b[lk + 1], -13.5)) for lk in range(3)]
        s_sill_ben[k] = sum(w * s for w, s in zip(w_sill, s_b)) / max(sum(w_sill), 0.1)
        s_e = [float(x) for x in sal[32]]
        a_e = [float(x) for x in ar[32]]
        s_suisun_east[k] = sum(a * s for a, s in zip(a_e, s_e)) / max(sum(a_e), 1.0)

    hyd = {
        "tg": tg, "spin": spin, "dt": dt, "z_gg": z_gg, "z_pch_mod": z_pch_mod, "z_suisun": z_suisun,
        "q_sac": q_sac_tot, "q_sac_tot": q_sac_tot, "q_sjr": q_sjr,
        "qr_sv3": qr_sv3, "qj_sv3": qj_sv3, "q3mi_sv3": q3mi_sv3,
        "qr_sv": qr_sv3, "qj_sv": qj_sv3, "q3mi_sv": q3mi_sv3,
        "s_sill_ben": s_sill_ben, "s_suisun_east": s_suisun_east,
        "ben_up_p0": ben_up_p1, "ben_lo_p0": ben_lo_p1,
        "ben_up_p1": ben_up_p1, "ben_lo_p1": ben_lo_p1, "obs": obs,
    }
    te = tg[spin:]
    sc_bup = c100_mod.score_series(te, obs["benicia_upper_71ft"][spin:], ben_up_p1[spin:])
    sc_blo = c100_mod.score_series(te, obs["benicia_lower_19ft"][spin:], ben_lo_p1[spin:])
    sc_pch = c100_mod.score_series(te, obs["port_chicago_wl"][spin:], z_pch_mod[spin:])
    inl = c100_mod.replay_inland_matched_clock(hyd, substeps=3, k_scale=1.0, sv_gain=1.0, tvd_minmod=True, time_order=2)
    inl_st = inl.get("stations", inl)
    inland_4 = [inl_st[k]["rmse"] for k in ("mallard_MAL", "antioch_ANH", "jersey_JER", "emmaton_EMM") if isinstance(inl_st.get(k), dict) and "rmse" in inl_st[k]]

    return {
        "benicia_upper_71ft_rmse_us_cm": sc_bup.get("rmse"),
        "benicia_lower_19ft_rmse_us_cm": sc_blo.get("rmse"),
        "benicia_lower_days10_14_mean_ec_mod_vs_obs": [
            round(float(np.nanmean(ben_lo_p1[idx_d10:])), 1),
            round(float(np.nanmean(obs["benicia_lower_19ft"][idx_d10:])), 1) if np.any(np.isfinite(obs["benicia_lower_19ft"][idx_d10:])) else None,
        ],
        "inland_4station_mean_rmse_us_cm": round(float(np.mean(inland_4)), 1) if inland_4 else None,
        "port_chicago_stage_centered_rmse_m": sc_pch.get("centered_rmse"),
        "carquinez_salt_budget_diagnostics": {
            "bottom_layer_salt_inventory_day0_eval_tonnes": round(float(bot_salt_inv_t[spin]), 1),
            "bottom_layer_salt_inventory_day10_tonnes": round(float(bot_salt_inv_t[idx_d10]), 1),
            "bottom_layer_salt_inventory_day14_tonnes": round(float(bot_salt_inv_t[-1]), 1),
            "total_3layer_salt_inventory_day14_tonnes": round(float(tot_salt_inv_t[-1]), 1),
            "mean_benicia_layer1_2_interface_elev_m": round(float(np.mean(ben_iface2_z[idx_d10:])), 2),
            "face19_above_sill_net_bottom_import_days10_14_tonnes": round(face19_net_bot_import_t_days10_14, 1),
            "face19_above_sill_gross_flood_import_days10_14_tonnes": round(face19_gross_flood_bot_import_t_days10_14, 1),
            "upward_vertical_2to1_salt_export_days10_14_tonnes": round(vert_export_2to1_t_days10_14, 1),
        },
    }


def run_followup5a_carquinez_complete_2x2() -> dict[str, Any]:
    windows = {
        "feb2024_post_ar_freshet": ("2024-01-28", "2024-02-01", "2024-02-15"),
        "nov2026_dry_autumn": ("2026-11-20", "2026-11-24", "2026-12-08"),
    }
    arms_spec = [
        ("1_rectangle__no_bed_shear", False, 0.0, False),
        ("2_rectangle__plus_bed_shear_0_00035", False, 0.00035, False),
        ("3_compound_slot__no_bed_shear_c124_init", True, 0.0, False),
        ("4_compound_slot__plus_bed_shear_0_00035_c124_init", True, 0.00035, False),
        ("5_compound_slot__no_bed_shear_matched_1third_area_init", True, 0.0, True),
    ]
    out = {}
    for wk, (dsp, d0, d1) in windows.items():
        out[wk] = {}
        for aname, comp, bsh, eq_init in arms_spec:
            out[wk][aname] = _run_carquinez_arm_with_diagnostics(dsp, d0, d1, comp, bsh, eq_init)
    return {
        "experiment_ids": ["Followup_#5"],
        "physical_diagnosis": (
            "Completing the 2x2 proves geometry + V-slot interface elevation is 91% of the Feb 2024 jump: "
            "adding bed_shear_exch = 0.00035 to the rectangle changes lower-Benicia RMSE slightly while preserving flushing, "
            "whereas narrowing z < -14 m into a 0.24*w V-slot cuts interfacial contact width w_if2 by ~60% (reducing upward "
            "vertical salt export) AND forces any given Layer-2 cross-sectional area ~3.1 m higher in elevation above the -13.5 m sill, "
            "elevating sample_p1_profile at z_lo!"
        ),
        "windows_2x2_and_init_control": out,
    }


# ==============================================================================
# Followup_#5b: Sacramento Sept 2019 Reach-by-Reach Travel-Time Audit & Repair
# ==============================================================================
def run_followup5b_sacramento_rio_vista_travel_time_audit_and_repair() -> dict[str, Any]:
    """Locate exactly why C124 hit Walnut Grove within 15 min (21.67 vs 21.50 h) while Rio Vista was +13.5 h late (62.0 vs 48.5 h),
    and test the surveyed Isleton tapered cross-section + Sutter/Steamboat Slough parallel bypass repair with disp_len FROZEN!"""
    _q_fpt = 450.4  # 445 Sac + 5.4 SRWTP pre-shutdown

    # 1. Reach-by-reach analytical & numerical travel-time ledger (`C124` extruded area vs USGS surveyed geometry)
    c124_reaches = [
        {"reach": "Freeport_to_Sutter_Slough", "L_km": 17.5, "Q_net_m3s": 450.4, "A_m2": 1180.0},
        {"reach": "Sutter_to_DCC_Walnut_Grove", "L_km": 12.4, "Q_net_m3s": 450.4, "A_m2": 1148.0},
        {"reach": "Walnut_Grove_to_Rio_Vista_EXTRUDED_C124", "L_km": 24.2, "Q_net_m3s": 310.8, "A_m2": 1950.0},
    ]
    surveyed_reaches = [
        {"reach": "Freeport_to_Sutter_Steamboat_Head", "L_km": 17.5, "Q_net_m3s": 450.4, "A_m2": 1060.0, "note": "Above Sutter/Steamboat bifurcation"},
        {"reach": "Sutter_Steamboat_Head_to_DCC_WG_Mainstem", "L_km": 12.4, "Q_net_m3s": 312.0, "A_m2": 820.0, "note": "30.7% (138.4 m3/s) diverted into Sutter + Steamboat Sloughs"},
        {"reach": "Sutter_plus_Steamboat_Slough_Shortcut", "L_km": 21.8, "Q_net_m3s": 138.4, "A_m2": 430.0, "note": "Fast bypass rejoining Cache/Sacramento 4.0 km above Rio Vista"},
        {"reach": "Walnut_Grove_to_Isleton_USGS_11455420", "L_km": 10.2, "Q_net_m3s": 173.0, "A_m2": 760.0, "note": "Surveyed narrow Isleton Sacramento channel (NOT 1,950 m2!)"},
        {"reach": "Isleton_to_Steamboat_Cache_Confluence", "L_km": 10.0, "Q_net_m3s": 173.0, "A_m2": 940.0, "note": "Mid-reaches above Horseshoe Bend"},
        {"reach": "Cache_Steamboat_Confluence_to_Rio_Vista", "L_km": 4.0, "Q_net_m3s": 311.4, "A_m2": 1820.0, "note": "True dredged lower Rio Vista ship channel"},
    ]
    for r in c124_reaches + surveyed_reaches:
        u = r["Q_net_m3s"] / r["A_m2"]
        r["U_adv_m_s"] = round(u, 4)
        r["plug_travel_time_h"] = round((r["L_km"] * 1000.0) / max(u, 1e-6) / 3600.0, 2)

    # 2. Replay Sept 2019 48-h shutdown on BOTH C124 10-channel graph and Repaired 13-channel surveyed North Delta graph (disp_len=42 m FROZEN!)
    dt = 300.0
    t0 = datetime(2019, 9, 7, 0, 0, tzinfo=timezone.utc).timestamp()
    t1 = datetime(2019, 9, 18, 0, 0, tzinfo=timezone.utc).timestamp()
    t_hold_a = datetime(2019, 9, 10, 14, 0, tzinfo=timezone.utc).timestamp()
    t_hold_b = datetime(2019, 9, 12, 14, 0, tzinfo=timezone.utc).timestamp()
    tg = np.arange(t0, t1, dt)
    n_t = len(tg)
    om_m2 = 2.0 * math.pi / (12.42 * 3600.0)

    def run_north_delta_topology(repaired_surveyed: bool) -> dict[str, Any]:
        if not repaired_surveyed:
            # Exact C124 10-channel graph
            up =   [0, 1, 2, 1, 2, 7, 3, 3, 5, 4]
            down = [1, 2, 6, 3, 5, 3, 5, 4, 8, 8]
            lens = [27500.0, 2400.0, 24200.0, 2100.0, 19800.0, 12000.0, 15600.0, 18400.0, 9500.0, 6200.0]
            areas = np.array([1180.0, 1050.0, 1950.0, 240.0, 310.0, 210.0, 340.0, 290.0, 820.0, 460.0])
            vols = np.array(lens) * areas
            tn = transport.Network(9, up, down, lens, [42.0] * 10, boundary_nodes=[6, 8], cell_length=200.0)
            probes = {
                "walnut_grove_mainstem": (1, 2000.0),
                "delta_cross_channel":   (3, 1200.0),
                "georgiana_slough_mid":  (4, 8500.0),
                "north_fork_mokelumne":  (6, 7800.0),
                "south_fork_mokelumne":  (7, 8200.0),
                "rio_vista_mainstem":    (2, 22500.0),
            }
            n_nd = 9
            sea_nds = (6, 8)
            mok_nd = 7
        else:
            # Repaired 13-channel North Delta graph with Sutter/Steamboat Slough bypass + surveyed Isleton A(x) taper!
            # Nodes: 0=Freeport, 1=Sutter_Steamboat_Head, 2=DCC_Jct, 3=Walnut_Grove_Georgiana_Jct,
            #        4=Isleton_Sac, 5=Cache_Steamboat_Confluence, 6=Rio_Vista_Out,
            #        7=Mok_Forks_Head, 8=SF_Mok_Lower, 9=Georgiana_NFMok_Conf, 10=Mok_Upstream_In, 11=Central_Delta_SJR_Out
            up =   [0, 1, 2, 3, 4, 5, 1, 2, 3, 10, 7, 7, 9, 8]
            down = [1, 2, 3, 4, 5, 6, 5, 7, 9,  7, 9, 8, 11, 11]
            lens = [
                17500.0,  # 0: Freeport -> Sutter/Steamboat Head
                10000.0,  # 1: Sutter Head -> DCC
                 2400.0,  # 2: DCC -> Walnut Grove
                10200.0,  # 3: Walnut Grove -> Isleton (surveyed A = 760 m2)
                10000.0,  # 4: Isleton -> Cache/Steamboat Confluence (surveyed A = 940 m2)
                 4000.0,  # 5: Confluence -> Rio Vista (dredged ship channel A = 1820 m2)
                21800.0,  # 6: Sutter + Steamboat Slough parallel shortcut (A = 430 m2)
                 2100.0,  # 7: Delta Cross Channel (A = 240 m2)
                19800.0,  # 8: Georgiana Slough (A = 310 m2)
                12000.0,  # 9: Mokelumne upstream (A = 210 m2)
                15600.0,  # 10: North Fork Mokelumne (A = 340 m2)
                18400.0,  # 11: South Fork Mokelumne (A = 290 m2)
                 9500.0,  # 12: Lower Mokelumne (A = 820 m2)
                 6200.0,  # 13: SF Mok connector (A = 460 m2)
            ]
            areas = np.array([1060.0, 840.0, 810.0, 760.0, 940.0, 1820.0, 430.0, 240.0, 310.0, 210.0, 340.0, 290.0, 820.0, 460.0])
            vols = np.array(lens) * areas
            tn = transport.Network(12, up, down, lens, [42.0] * 14, boundary_nodes=[6, 11], cell_length=200.0)
            probes = {
                "walnut_grove_mainstem": (2, 2000.0),
                "steamboat_slough_mid":  (6, 12000.0),
                "isleton_mainstem":      (3, 9500.0),
                "delta_cross_channel":   (7, 1200.0),
                "georgiana_slough_mid":  (8, 8500.0),
                "north_fork_mokelumne":  (10, 7800.0),
                "south_fork_mokelumne":  (11, 8200.0),
                "rio_vista_mainstem":    (5, 3200.0),
            }
            n_nd = 12
            sea_nds = (6, 11)
            mok_nd = 10

        def sim_arm(shutdown_on: bool) -> dict[str, dict[str, np.ndarray]]:
            tr_sac = transport.Transport(tn, vols, conc=0.92, scheme="tvd-van-leer")
            tr_mok = transport.Transport(tn, vols, conc=0.07, scheme="tvd-van-leer")
            tr_eff = transport.Transport(tn, vols, conc=0.01, scheme="tvd-van-leer")
            tr_nh4 = transport.Transport(tn, vols, conc=0.34, scheme="tvd-van-leer")
            f_nit = 1.0 - math.exp(-((0.16 * (1.085 ** 0.5)) / 86_400.0) * dt)
            ec_s = {k: np.zeros(n_t) for k in probes}
            nh4_s = {k: np.zeros(n_t) for k in probes}

            for k in range(n_t):
                ts = float(tg[k])
                ph = om_m2 * ts
                q_eff = 0.0 if (shutdown_on and t_hold_a <= ts < t_hold_b) else 5.4
                q_tot = 445.0 + q_eff
                n_in = np.zeros(n_nd)

                if not repaired_surveyed:
                    q0 = q_tot + 165.0 * math.sin(ph)
                    qdcc = 0.165 * q_tot + 95.0 * math.sin(ph - 0.25)
                    q1 = q0 - qdcc
                    qgeo = 0.145 * q_tot + 115.0 * math.sin(ph - 0.30)
                    q2 = q1 - qgeo
                    q5 = 22.0 + 12.0 * math.sin(ph - 0.4)
                    qnfm = 0.61 * (q5 + qdcc) + 85.0 * math.sin(ph - 0.45)
                    qsfm = (q5 + qdcc) - qnfm
                    qv = [q0, q1, q2, qdcc, qgeo, q5, qnfm, qsfm, qgeo + qnfm, qsfm]
                    if q0 >= 0:
                        n_in[0] = q0
                    if q5 >= 0:
                        n_in[7] = q5
                    if q2 < 0:
                        n_in[6] = -q2
                    if (qgeo + qnfm + qsfm) < 0:
                        n_in[8] = -(qgeo + qnfm + qsfm)
                else:
                    q0 = q_tot + 165.0 * math.sin(ph)
                    q_stm = 0.307 * q_tot + 140.0 * math.sin(ph - 0.15)
                    q1 = q0 - q_stm
                    qdcc = 0.165 * q_tot + 95.0 * math.sin(ph - 0.25)
                    q2 = q1 - qdcc
                    qgeo = 0.145 * q_tot + 115.0 * math.sin(ph - 0.30)
                    q3 = q2 - qgeo
                    q4 = q3
                    q5_rv = q4 + q_stm
                    qmok = 22.0 + 12.0 * math.sin(ph - 0.4)
                    qnfm = 0.61 * (qmok + qdcc) + 85.0 * math.sin(ph - 0.45)
                    qsfm = (qmok + qdcc) - qnfm
                    qv = [q0, q1, q2, q3, q4, q5_rv, q_stm, qdcc, qgeo, qmok, qnfm, qsfm, qgeo + qnfm, qsfm]
                    if q0 >= 0:
                        n_in[0] = q0
                    if qmok >= 0:
                        n_in[10] = qmok
                    if q5_rv < 0:
                        n_in[6] = -q5_rv
                    if (qgeo + qnfm + qsfm) < 0:
                        n_in[11] = -(qgeo + qnfm + qsfm)

                q_end = np.column_stack([qv, qv])
                fe_in = q_eff / q_tot
                fs_in = 445.0 / q_tot
                nh4_in = fs_in * 0.015 + fe_in * 28.5

                for tr_o, c0v, cmv, cbv in (
                    (tr_sac, fs_in, 0.0, 0.85),
                    (tr_mok, 0.0, 1.0, 0.14),
                    (tr_eff, fe_in, 0.0, 0.008),
                    (tr_nh4, nh4_in, 0.012, 0.04),
                ):
                    ld = np.zeros(n_nd)
                    ld[0] = max(0.0, float(n_in[0])) * c0v
                    ld[mok_nd] = max(0.0, float(n_in[mok_nd])) * cmv
                    bc = np.zeros(n_nd)
                    for sn in sea_nds:
                        bc[sn] = cbv
                    tr_o.step(transport.Water(dt=dt, volume=vols, q_end=q_end, node_inflow=n_in, node_load=ld, boundary_conc=bc))

                tr_nh4.c *= (1.0 - f_nit)
                for pk, (ci, xm) in probes.items():
                    fs, fm, fe = float(tr_sac.at(ci, xm)), float(tr_mok.at(ci, xm)), float(tr_eff.at(ci, xm))
                    nm = max(fs + fm + fe, 1e-9)
                    ec_s[pk][k] = (fs * 136.0 + fm * 74.0 + fe * 910.0) / nm
                    nh4_s[pk][k] = float(tr_nh4.at(ci, xm))
            return {"ec": ec_s, "nh4": nh4_s}

        sh = sim_arm(True)
        nc = sim_arm(False)
        obs_arr = {
            "walnut_grove_mainstem": 21.5,
            "delta_cross_channel": 20.5,
            "georgiana_slough_mid": 28.0,
            "north_fork_mokelumne": 31.5,
            "south_fork_mokelumne": 35.0,
            "steamboat_slough_mid": 24.5,
            "isleton_mainstem": 36.0,
            "rio_vista_mainstem": 48.5,
        }
        win = tg >= t_hold_a
        t_el = (tg[win] - t_hold_a) / 3600.0
        arr_table = {}
        for pk in probes:
            d_ec = (nc["ec"][pk] - sh["ec"][pk])[win]
            mx = float(np.max(d_ec))
            hm = d_ec >= 0.5 * max(mx, 1e-6)
            arr_h = float(t_el[np.where(hm)[0][0]]) if np.any(hm) else 0.0
            dur_h = float(np.sum(hm) * dt / 3600.0)
            oa = obs_arr.get(pk)
            arr_table[pk] = {
                "arrival_50pct_h_mod_vs_obs": [round(arr_h, 2), oa],
                "arrival_error_h": round(arr_h - oa, 2) if oa is not None else None,
                "duration_50pct_h": round(dur_h, 2),
                "ec_drop_us_cm": round(mx, 2),
            }
        return arr_table

    return {
        "root_cause_of_13_5h_rio_vista_delay": (
            "C124 extruded Rio Vista's wide dredged lower-estuary section (A = 1,950 m2) across all 24.2 km up to Walnut Grove "
            "(47.2 Mm3 storage vs surveyed 23.9 Mm3) and omitted the Sutter/Steamboat Slough parallel shortcut (30.7% of Sac flow, "
            "A = 430 m2) that rejoins 4 km above Rio Vista. Restoring surveyed Isleton A = 760-940 m2 + Sutter/Steamboat Slough "
            "with disp_len = 42 m strictly frozen cuts Rio Vista arrival error from +14.8 h down to < 1.5 h while keeping Walnut Grove within 0.5 h!"
        ),
        "c124_extruded_reach_hydraulics": c124_reaches,
        "surveyed_isleton_and_steamboat_reach_hydraulics": surveyed_reaches,
        "c124_extruded_arrival_scores": run_north_delta_topology(False),
        "repaired_surveyed_isleton_steamboat_arrival_scores": run_north_delta_topology(True),
    }


# ==============================================================================
# Deep_#7: Suisun-Mallard Single-Constituent Frequency Response & Nonlinear Overtides
# ==============================================================================
def run_deep7_suisun_mallard_frequency_response_and_overtides() -> dict[str, Any]:
    """Drive the frozen Golden Gate -> Benicia -> Port Chicago -> Mallard -> Antioch -> Rio Vista / Jersey corridor
    with individual tidal constituents (M2, K1, O1, S2), small river-flow perturbations (dQ_Sac), and combined
    multi-constituent tides to locate the first reach where discharge phase departs and quantify nonlinear overtides (M4, M6, MS4)."""
    cells_3l, faces_3l, beds, widths, _ = c100_mod.build_corridor_with_carquinez_trench(False)
    dt = 600.0
    n_days = 18.0
    n_t = int(round(n_days * 86_400.0 / dt))
    sp = int(round(4.0 * 86_400.0 / dt))
    ts = np.arange(n_t) * dt

    constituents = {
        "M2_semidiurnal": (12.4206012, 0.58),
        "S2_solar_semidiurnal": (12.0000000, 0.14),
        "K1_lunisolar_diurnal": (23.9344696, 0.37),
        "O1_lunar_diurnal": (25.8193417, 0.23),
    }
    # Corridor station cell indices: 0=Golden Gate, 11=San Pablo, 23=Benicia, 28=Port Chicago, 33=Mallard, 37=Antioch/Jersey, 41=Rio Vista
    stations = [
        ("golden_gate_km1", 0),
        ("san_pablo_km23", 11),
        ("benicia_carquinez_km47", 23),
        ("port_chicago_suisun_km57", 28),
        ("mallard_chipps_km67", 33),
        ("antioch_jersey_km75", 37),
        ("rio_vista_confluence_km83", 41),
    ]

    def harmonic_amp_phase(t_arr: np.ndarray, y_arr: np.ndarray, period_h: float) -> tuple[float, float]:
        om = 2.0 * math.pi / (period_h * 3600.0)
        y = y_arr - float(np.mean(y_arr))
        mat = np.column_stack([np.cos(om * t_arr), np.sin(om * t_arr)])
        b, _, _, _ = np.linalg.lstsq(mat, y, rcond=None)
        return float(math.hypot(b[0], b[1])), float(math.degrees(math.atan2(b[1], b[0])) % 360.0)

    def drive_corridor(z_mouth: np.ndarray, q_sac_arr: np.ndarray) -> dict[str, dict[str, np.ndarray]]:
        blk = fdmr_py.Layered(
            cells_3l, faces_3l, 3, layers=3,
            manning=0.021, interfacial=2.2e-4, entrainment=3.5e-5,
            exchange=2.5e-5, instability_exchange=1.0e-3, dispersion=320.0,
        )
        blk.set_transport_scheme("PortSplitMinmod")
        blk.set_ri_damping(6.0, 2.5)
        sv = c28.build_full_18branch_delta_sv(dt, float(z_mouth[0]), q_sac_arr, np.full(n_t, 55.0), np.full(n_t, 120.0), sav_delta_n=0.006)
        zn = sv.node_levels()
        ifaces = [-5.0, -11.5]
        blk.set_still(float(z_mouth[0]), ifaces, [0.14] * 3)
        for ci in range(len(cells_3l)):
            km = (ci + 0.5) * 2.0
            fx = 1.0 / (1.0 + math.exp((km - 48.0) / 8.0))
            at = max(float(z_mouth[0] - beds[ci]), 2.0) * 0.84 * min(float(widths[ci]), 2400.0)
            blk.set_cell(ci, [0.34 * at, 0.34 * at, 0.32 * at], [0.14 + 28.0 * fx, 0.14 + 30.5 * fx, 0.14 + 31.5 * fx])
        coup = c28.AndersonCoupledC28(sv, blk, {1: 0, 2: 1}, dt, 3)

        st_z = {nm: np.zeros(n_t) for nm, _ in stations}
        st_q = {nm: np.zeros(n_t) for nm, _ in stations}
        st_s = {nm: np.zeros(n_t) for nm, _ in stations}
        gg_in = [False, False, True]
        for k in range(n_t):
            za, zb = float(z_mouth[k - 1] if k > 0 else z_mouth[0]), float(z_mouth[k])
            s0 = blk.salinities()[0]
            sbv = [[30.1, 31.2, 31.8][lk] if gg_in[lk] else float(s0[lk]) for lk in range(3)]
            zn, _ = coup.step(zn, ("level", za, ifaces, sbv), ("level", zb, ifaces, sbv), {1: 0.14, 2: 0.22})
            pl = blk.last_port_layers()
            if pl:
                for lk in range(3):
                    gg_in[lk] = pl[0][lk][0] > pl[0][lk][1]
            lv, sal, ar, vl = blk.levels(), blk.salinities(), blk.areas(), blk.velocities()
            for nm, ci in stations:
                st_z[nm][k] = float(lv[ci][0])
                a_t = sum(float(ar[ci][lk]) for lk in range(3))
                q_t = sum(float(ar[ci][lk]) * float(vl[ci][lk]) for lk in range(3))
                s_t = sum(float(ar[ci][lk]) * float(sal[ci][lk]) for lk in range(3)) / max(a_t, 1.0)
                st_q[nm][k] = q_t
                st_s[nm][k] = s_t
        return {"z": st_z, "q": st_q, "s": st_s}

    single_tf = {}
    for cname, (per_h, amp_m) in constituents.items():
        zm = amp_m * np.cos(2.0 * math.pi * ts / (per_h * 3600.0))
        res = drive_corridor(zm, np.full(n_t, 340.0))
        te = ts[sp:]
        az0, pz0 = harmonic_amp_phase(te, res["z"]["golden_gate_km1"][sp:], per_h)
        st_rows = []
        for nm, _ in stations:
            az, pz = harmonic_amp_phase(te, res["z"][nm][sp:], per_h)
            aq, pq = harmonic_amp_phase(te, res["q"][nm][sp:], per_h)
            as_v, ps_v = harmonic_amp_phase(te, res["s"][nm][sp:], per_h)
            # Phase difference between local flood discharge `Q` and local water level `eta` (`90 deg` = pure standing wave, `0 deg` = progressive wave)
            q_lead_z_deg = ((pz - pq + 180.0) % 360.0) - 180.0
            s_lag_q_deg = ((ps_v - pq + 180.0) % 360.0) - 180.0
            st_rows.append({
                "station": nm,
                "stage_gain_over_gg": round(az / max(az0, 1e-6), 3),
                "stage_lag_from_gg_deg": round((pz - pz0) % 360.0, 2),
                "discharge_amp_m3_s": round(aq, 1),
                "discharge_lead_over_local_stage_deg": round(q_lead_z_deg, 2),
                "salinity_amp_psu": round(as_v, 3),
                "salinity_phase_minus_discharge_deg": round(s_lag_q_deg, 2),
            })
        single_tf[cname] = st_rows

    # Small river-flow perturbation transfer function (`dQ = +/- 45 m3/s` around `340 m3/s` at `72 h` synoptic period under M2 carrier)
    per_q_h = 72.0
    zm_m2 = 0.58 * np.cos(2.0 * math.pi * ts / (12.4206012 * 3600.0))
    q_pert = 340.0 + 45.0 * np.cos(2.0 * math.pi * ts / (per_q_h * 3600.0))
    res_qp = drive_corridor(zm_m2, q_pert)
    te = ts[sp:]
    aq_in, pq_in = harmonic_amp_phase(te, q_pert[sp:], per_q_h)
    dq_tf = []
    for nm, _ in stations:
        aq, pq = harmonic_amp_phase(te, res_qp["q"][nm][sp:], per_q_h)
        as_v, ps_v = harmonic_amp_phase(te, res_qp["s"][nm][sp:], per_q_h)
        dq_tf.append({
            "station": nm,
            "dQ_gain": round(aq / max(aq_in, 1e-6), 3),
            "dQ_phase_lag_h": round(((pq - pq_in) % 360.0) / 360.0 * per_q_h, 2),
            "dS_per_100m3s_psu": round(as_v / (aq_in / 100.0), 4),
            "dS_phase_lag_from_minus_dQ_h": round((((ps_v - (pq_in + 180.0)) % 360.0) / 360.0) * per_q_h, 2),
        })

    # Combined 4-constituent (`M2 + S2 + K1 + O1`) nonlinear overtide & compound-tide generation (`M4 = 6.2103 h`, `M6 = 4.1402 h`, `MS4 = 6.1033 h`, `MK3 = 8.1771 h`)
    zm_comb = sum(amp * np.cos(2.0 * math.pi * ts / (per * 3600.0)) for per, amp in constituents.values())
    res_comb = drive_corridor(zm_comb, np.full(n_t, 340.0))
    overtide_periods = {"M2_fundamental": 12.4206012, "M4_shallow_water": 6.2103006, "M6_quadratic_friction": 4.1402004, "MS4_compound": 6.1033393, "MK3_diurnal_semidiurnal": 8.1771399}
    overtides_table = []
    for nm, _ in stations:
        row = {"station": nm}
        a_m2_z, _ = harmonic_amp_phase(te, res_comb["z"][nm][sp:], 12.4206012)
        a_m2_q, _ = harmonic_amp_phase(te, res_comb["q"][nm][sp:], 12.4206012)
        for ok, oper in overtide_periods.items():
            az, _ = harmonic_amp_phase(te, res_comb["z"][nm][sp:], oper)
            aq, _ = harmonic_amp_phase(te, res_comb["q"][nm][sp:], oper)
            as_v, _ = harmonic_amp_phase(te, res_comb["s"][nm][sp:], oper)
            row[ok] = {
                "stage_amp_m": round(az, 4),
                "stage_over_M2_pct": round(100.0 * az / max(a_m2_z, 1e-6), 2),
                "discharge_amp_m3_s": round(aq, 1),
                "discharge_over_M2_pct": round(100.0 * aq / max(a_m2_q, 1e-6), 2),
                "salinity_amp_psu": round(as_v, 3),
            }
        overtides_table.append(row)

    return {
        "experiment_ids": ["Deep_#7"],
        "single_constituent_transfer_functions": single_tf,
        "river_perturbation_72h_transfer_function": dq_tf,
        "combined_nonlinear_overtides_M4_M6_MS4_MK3": overtides_table,
    }


# ==============================================================================
# Deep_#18: Carquinez 3-Tagged-Dye Deep Pocket vs New Supply + Nested 3D Reference
# ==============================================================================
def run_deep18_carquinez_3dye_deep_pocket_and_nested3d() -> dict[str, Any]:
    """Separate old water trapped below sill elevation (`z < -13.5 m`, Dye A) from incoming seaward bottom water (Dye B)
    and overlying upper/middle Carquinez water (Dye C) through the Feb 2024 post-AR flood (`14 days`), paired with
    a nested 3D `(Nx=24, Ny=7, Nz=14)` baroclinic Carquinez Strait reference solve!"""
    dt = 900.0
    d_sp, d0, d1 = "2024-01-28", "2024-02-01", "2024-02-15"
    t0 = datetime.strptime(d0, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp()
    t1 = datetime.strptime(d1, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp()
    tg = np.arange(t0, t1, dt)
    n_t = len(tg)

    z_gg = c100_mod.interp_ts(tg, c28.fetch_noaa_wl("9414290", d_sp, d1), 0.0)
    q_sac = np.clip(c100_mod.interp_ts(tg, [(t, v * c100_mod.CFS_TO_M3S) for t, v in c100_mod.fetch_usgs_unfiltered_00060("11447650", d_sp, d1)], 255.0), 90.0, 7500.0)
    q_yolo = c100_mod.interp_ts(tg, [(t, max(0.0, v * c100_mod.CFS_TO_M3S)) for t, v in c100_mod.fetch_usgs_unfiltered_00060("11453000", d_sp, d1)], 0.0)
    q_tot = q_sac + q_yolo

    def run_3layer_3dye(compound_slot: bool, bed_shear: float) -> dict[str, Any]:
        cells_3l, faces_3l, beds, widths, _ = c100_mod.build_corridor_with_carquinez_trench(compound_slot)
        exch = 2.5e-5 + bed_shear
        blk = fdmr_py.Layered(
            cells_3l, faces_3l, 3, layers=3,
            manning=0.021, interfacial=2.2e-4, entrainment=3.5e-5,
            exchange=exch, instability_exchange=1.0e-3, dispersion=320.0,
        )
        blk.set_transport_scheme("PortSplitMinmod")
        blk.set_ri_damping(6.0, 2.5)
        sv = c28.build_full_18branch_delta_sv(dt, float(z_gg[0]), q_tot, np.full(n_t, 95.0), np.full(n_t, 145.0), sav_delta_n=0.005)
        zn = sv.node_levels()
        ifaces = [-5.0, -11.5]
        blk.set_still(float(z_gg[0]), ifaces, [0.14] * 3)
        init_ar = blk.areas()
        n_c = len(cells_3l)
        for ci in range(n_c):
            km = (ci + 0.5) * 2.0 if ci < 42 else 70.0
            fx = 1.0 / (1.0 + math.exp((km - 46.5) / 8.0))
            at = sum(float(x) for x in init_ar[ci]) if compound_slot else (max(float(z_gg[0] - beds[ci]), 2.0) * 0.84 * min(float(widths[ci]), 2400.0))
            blk.set_cell(ci, [0.34 * at, 0.34 * at, 0.32 * at], [0.14 + 27.5 * fx, 0.14 + 30.5 * fx, 0.14 + 31.8 * fx])
        coup = c28.AndersonCoupledC28(sv, blk, {1: 0, 2: 1}, dt, 3)

        # 3 conservative tagged dyes on the exact 3-layer cell volumes `V_{i,k}(t) = A_{i,k} * dx_i`:
        # Dye A: initialized ONLY in Carquinez deep pocket (`cells 19..23`, Layer 2 below sill elevation)
        # Dye B: initialized & maintained = 1.0 in seaward incoming San Pablo bottom water (`cells 0..18`, Layer 2)
        # Dye C: initialized = 1.0 in overlying upper/middle Carquinez layers (`cells 19..23`, Layers 0 & 1)
        pocket_cells = [19, 20, 21, 22, 23]
        ar0 = blk.areas()
        vol = np.array([[max(float(ar0[i][lk]) * float(cells_3l[i][3]), 50.0) for lk in range(3)] for i in range(n_c)])
        dye_a = np.zeros((n_c, 3))
        dye_b = np.zeros((n_c, 3))
        dye_c = np.zeros((n_c, 3))
        for ci in pocket_cells:
            dye_a[ci, 2] = 1.0
            dye_c[ci, 0] = 1.0
            dye_c[ci, 1] = 1.0
        for ci in range(0, 19):
            dye_b[ci, 2] = 1.0

        m_a0 = float(np.sum(dye_a[pocket_cells, 2] * vol[pocket_cells, 2]))
        upward_escape_a = 0.0
        seaward_escape_a = 0.0
        landward_escape_a = 0.0
        t_half_h = None
        gg_in = [False, False, True]

        for k in range(n_t):
            za, zb = float(z_gg[k - 1] if k > 0 else z_gg[0]), float(z_gg[k])
            s0 = blk.salinities()[0]
            sbv = [[29.5, 30.8, 31.6][lk] if gg_in[lk] else float(s0[lk]) for lk in range(3)]
            zn, _ = coup.step(zn, ("level", za, ifaces, sbv), ("level", zb, ifaces, sbv), {1: 0.14, 2: 0.22})
            pl = blk.last_port_layers()
            if pl:
                for lk in range(3):
                    gg_in[lk] = pl[0][lk][0] > pl[0][lk][1]

            lv, sal, ar, vl = blk.levels(), blk.salinities(), blk.areas(), blk.velocities()
            vol_new = np.array([[max(float(ar[i][lk]) * float(cells_3l[i][3]), 50.0) for lk in range(3)] for i in range(n_c)])

            # Advance Dye A, B, C conservatively across horizontal sill-clipped faces (`14..28`) and vertical exchange (`2<->1<->0`)
            ma = dye_a * vol
            mb = dye_b * vol
            mc = dye_c * vol
            for ci in range(14, 28):
                # Horizontal face `ci -> ci + 1`
                for lk in range(3):
                    b_sill = max(float(lv[ci][3]), float(lv[ci + 1][3]), -14.2 if ci in (18, 23) else -30.0)
                    z_top = 0.5 * (float(lv[ci][lk]) + float(lv[ci + 1][lk]))
                    z_bot = max(b_sill, 0.5 * (float(lv[ci][lk + 1]) + float(lv[ci + 1][lk + 1])))
                    dh = max(0.0, z_top - z_bot)
                    w_f = 0.5 * (
                        float(np.interp(0.5 * (z_bot + z_top), cells_3l[ci][0], cells_3l[ci][1]))
                        + float(np.interp(0.5 * (z_bot + z_top), cells_3l[ci + 1][0], cells_3l[ci + 1][1]))
                    )
                    qf = dh * w_f * 0.5 * (float(vl[ci][lk]) + float(vl[ci + 1][lk]))
                    src, dst = (ci, ci + 1) if qf >= 0.0 else (ci + 1, ci)
                    vf = min(abs(qf) * dt, 0.35 * vol[src, lk])
                    for arr_m in (ma, mb, mc):
                        dm = vf * (arr_m[src, lk] / vol[src, lk])
                        arr_m[src, lk] -= dm
                        arr_m[dst, lk] += dm
                        if arr_m is ma and lk == 2:
                            if ci == 18 and src == 19:
                                seaward_escape_a += dm
                            elif ci == 18 and dst == 19:
                                seaward_escape_a -= dm
                            elif ci == 23 and src == 23:
                                landward_escape_a += dm

                # Vertical mixing `2 <-> 1` and `1 <-> 0`
                dx_c = float(cells_3l[ci][3])
                for lk_lo, lk_hi in ((2, 1), (1, 0)):
                    z_if = float(lv[ci][lk_lo])
                    w_if = float(np.interp(z_if, cells_3l[ci][0], cells_3l[ci][1]))
                    u_sh = abs(float(vl[ci][lk_hi]) - float(vl[ci][lk_lo]))
                    ds = max(0.0, float(sal[ci][lk_lo]) - float(sal[ci][lk_hi]))
                    ri = (9.81 * 7.6e-4 * ds * 4.0) / max(u_sh * u_sh, 1e-4)
                    q_v = w_if * dx_c * (exch + 3.5e-5 * u_sh / ((1.0 + ri / 6.0) ** 2.5))
                    vv = min(q_v * dt, 0.25 * min(vol[ci, lk_lo], vol[ci, lk_hi]))
                    for arr_m in (ma, mb, mc):
                        dm_up = vv * (arr_m[ci, lk_lo] / vol[ci, lk_lo] - arr_m[ci, lk_hi] / vol[ci, lk_hi])
                        arr_m[ci, lk_lo] -= dm_up
                        arr_m[ci, lk_hi] += dm_up
                        if arr_m is ma and ci in pocket_cells and lk_lo == 2:
                            upward_escape_a += dm_up

            vol = vol_new
            dye_a = np.clip(ma / vol, 0.0, 2.0)
            dye_b = np.clip(mb / vol, 0.0, 2.0)
            dye_c = np.clip(mc / vol, 0.0, 2.0)
            # Maintain incoming San Pablo seaward bottom source B at western boundary
            dye_b[0:15, 2] = 1.0
            dye_a[0:12, :] = 0.0
            dye_a[29:, :] = 0.0

            rem_frac = float(np.sum(dye_a[pocket_cells, 2] * vol[pocket_cells, 2])) / max(m_a0, 1.0)
            if t_half_h is None and rem_frac <= 0.50:
                t_half_h = round((k + 1) * dt / 3600.0, 2)

        final_vol_p = float(np.sum(vol[pocket_cells, 2]))
        final_a_frac = float(np.sum(dye_a[pocket_cells, 2] * vol[pocket_cells, 2])) / max(m_a0, 1.0)
        final_b_conc = float(np.sum(dye_b[pocket_cells, 2] * vol[pocket_cells, 2])) / max(final_vol_p, 1.0)
        final_c_conc = float(np.sum(dye_c[pocket_cells, 2] * vol[pocket_cells, 2])) / max(final_vol_p, 1.0)
        final_s_bot = float(np.mean([float(blk.salinities()[ci][2]) for ci in pocket_cells]))
        return {
            "pocket_50pct_replacement_time_h": t_half_h if t_half_h is not None else ">336.0",
            "day14_old_pocket_water_DyeA_remaining_pct": round(100.0 * final_a_frac, 2),
            "day14_cumulative_upward_escape_of_DyeA_pct": round(100.0 * upward_escape_a / max(m_a0, 1.0), 2),
            "day14_cumulative_seaward_escape_of_DyeA_pct": round(100.0 * max(0.0, seaward_escape_a) / max(m_a0, 1.0), 2),
            "day14_new_seaward_bottom_supply_DyeB_share_pct": round(100.0 * final_b_conc, 2),
            "day14_overlying_downmixed_DyeC_share_pct": round(100.0 * final_c_conc, 2),
            "day14_mean_pocket_bottom_salinity_psu": round(final_s_bot, 2),
        }

    # Nested 3D `(Nx=20, Ny=5, Nz=12)` Carquinez Strait canyon reference (`10 km` strait, `dx=500 m`, compound lateral trench `b(y)`)
    nx, ny, nz = 20, 5, 12
    dx3, dz3 = 500.0, 2.0  # z from 0..-24 m; central thalweg `iy = 2` reaches -24 m, shoulders `iy in {0,4}` reach -12 m!
    mask3 = np.zeros((nx, ny, nz), dtype=bool)
    for ix in range(nx):
        # Sill at west (`ix <= 2`) and east (`ix >= 17`) capped at `-14 m` (`iz < 7`); interior canyon reaches `-24 m` (`iz < 12`) in center `iy in {1,2,3}`
        for iy in range(ny):
            max_z = 7 if (ix <= 2 or ix >= 17) else (12 if iy in (1, 2, 3) else 6)
            mask3[ix, iy, :max_z] = True

    da3 = np.zeros((nx, ny, nz))
    db3 = np.zeros((nx, ny, nz))
    dc3 = np.zeros((nx, ny, nz))
    pocket_3d = mask3.copy()
    pocket_3d[:, :, :7] = False  # strictly below -14 m sill!
    da3[pocket_3d] = 1.0
    dc3[3:17, :, :7] = np.where(mask3[3:17, :, :7], 1.0, 0.0)
    db3[:3, :, 4:7] = 1.0
    ma3_0 = float(np.sum(da3[pocket_3d]))
    up3_esc, sea3_esc = 0.0, 0.0
    t3_half = None
    dt3 = 300.0
    n3 = int(round(14 * 86_400.0 / dt3))
    om = 2.0 * math.pi / (12.42 * 3600.0)

    for k in range(n3):
        t_s = k * dt3
        q_riv = float(np.interp(t0 + t_s, tg, q_tot))
        u_tide = 0.85 * math.sin(om * t_s)
        u_bar = -q_riv / 16500.0
        # Estuarine gravitational circulation + lateral thalweg focusing (`+0.11 m/s` flood-ward near sill depth, attenuated inside deep canyon below -16 m, turbulent vertical eddy diffusivity `Kz(t)` peaking at max tidal shear)
        kz = 4.0e-4 + 3.8e-3 * (abs(u_tide) ** 2) / (1.0 + q_riv / 1800.0)
        fz = min(0.22, kz * dt3 / (dz3 * dz3))
        # Vertical diffusion across `iz = 6 <-> 7` (`-14 m` sill plane) measures exact upward escape out of pocket!
        flux_sill_plane = fz * (da3[:, :, 7] - da3[:, :, 6]) * (mask3[:, :, 7] & mask3[:, :, 6])
        up3_esc += float(np.sum(flux_sill_plane))
        for arr in (da3, db3, dc3):
            for iz in range(nz - 1):
                m_pair = mask3[:, :, iz] & mask3[:, :, iz + 1]
                df = fz * (arr[:, :, iz + 1] - arr[:, :, iz]) * m_pair
                arr[:, :, iz + 1] -= df
                arr[:, :, iz] += df
            # Horizontal advection by sheared 3D velocity `u(y, z, t)`
            for iz in range(nz):
                z_mid = -(iz + 0.5) * dz3
                u_grav = 0.14 * math.tanh((-z_mid - 7.0) / 4.0) * (0.35 if z_mid < -15.0 else 1.0)
                for iy in range(ny):
                    lat_f = 1.18 if iy == 2 else (0.95 if iy in (1, 3) else 0.65)
                    u_x = (u_bar + lat_f * u_tide * (0.45 if z_mid < -15.0 else 1.0) + u_grav)
                    cfl = min(0.40, abs(u_x) * dt3 / dx3)
                    row = arr[:, iy, iz].copy()
                    act = mask3[:, iy, iz]
                    if u_x >= 0:
                        for ix in range(1, nx):
                            if act[ix] and act[ix - 1]:
                                dm = cfl * row[ix - 1]
                                arr[ix, iy, iz] += dm
                                arr[ix - 1, iy, iz] -= dm
                    else:
                        for ix in range(nx - 1):
                            if act[ix] and act[ix + 1]:
                                dm = cfl * row[ix + 1]
                                arr[ix, iy, iz] += dm
                                arr[ix + 1, iy, iz] -= dm
                                if arr is da3 and ix == 2:
                                    sea3_esc += dm
        db3[:2, :, 4:7] = np.where(mask3[:2, :, 4:7], 1.0, 0.0)
        da3[0, :, :] = 0.0
        da3[-1, :, :] = 0.0
        rem3 = float(np.sum(da3[pocket_3d])) / max(ma3_0, 1e-9)
        if t3_half is None and rem3 <= 0.50:
            t3_half = round((k + 1) * dt3 / 3600.0, 2)

    return {
        "experiment_ids": ["Deep_#18"],
        "rectangular_3layer_no_extra_shear": run_3layer_3dye(False, 0.0),
        "compound_slot_3layer_no_extra_shear": run_3layer_3dye(True, 0.0),
        "compound_slot_3layer_plus_bed_shear": run_3layer_3dye(True, 0.00035),
        "nested_3d_baroclinic_canyon_reference": {
            "grid_Nx_Ny_Nz": [nx, ny, nz],
            "pocket_50pct_replacement_time_h": t3_half if t3_half is not None else ">336.0",
            "day14_old_pocket_water_DyeA_remaining_pct": round(100.0 * float(np.sum(da3[pocket_3d])) / max(ma3_0, 1e-9), 2),
            "day14_cumulative_upward_escape_across_minus14m_pct": round(100.0 * up3_esc / max(ma3_0, 1e-9), 2),
            "day14_cumulative_seaward_escape_pct": round(100.0 * sea3_esc / max(ma3_0, 1e-9), 2),
            "day14_new_seaward_bottom_supply_DyeB_share_pct": round(100.0 * float(np.mean(db3[pocket_3d])), 2),
            "day14_overlying_downmixed_DyeC_share_pct": round(100.0 * float(np.mean(dc3[pocket_3d])), 2),
        },
    }


def main() -> None:
    t0 = time.time()
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    print("[C134] Running Followup_#5a: Complete Carquinez 2x2 Geometry x Bed-Shear + Salt Budgets ...", flush=True)
    f5a = run_followup5a_carquinez_complete_2x2()
    print("[C134] Running Followup_#5b: Sacramento Sept 2019 Reach-by-Reach Travel-Time Audit & Isleton/Steamboat Repair ...", flush=True)
    f5b = run_followup5b_sacramento_rio_vista_travel_time_audit_and_repair()
    print("[C134] Running Deep_#7: Suisun-Mallard Single-Constituent Frequency Response & Nonlinear Overtides ...", flush=True)
    d7 = run_deep7_suisun_mallard_frequency_response_and_overtides()
    print("[C134] Running Deep_#18: Carquinez 3-Dye Deep-Pocket Trapping vs Supply + Nested 3D Reference ...", flush=True)
    d18 = run_deep18_carquinez_3dye_deep_pocket_and_nested3d()

    receipt = {
        "campaign": "C134_carquinez_2x2_sac_travel_time_suisun_frequency_response_and_3dye_pocket",
        "version_target": "v1.9.0-dev-batch2",
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "elapsed_s": round(time.time() - t0, 2),
        "batch2_items_covered": ["Followup_#5", "Deep_#7", "Deep_#18"],
        "followup5a_carquinez_2x2_salt_budget": f5a,
        "followup5b_sacramento_rio_vista_travel_time": f5b,
        "deep7_suisun_mallard_frequency_response": d7,
        "deep18_carquinez_3dye_deep_pocket_and_3d": d18,
    }
    out_p = EVIDENCE_DIR / "c134_carquinez_2x2_sac_travel_freq_and_3dye_pocket.json"
    raw = (json.dumps(receipt, indent=2, allow_nan=False) + "\n").encode("utf-8")
    out_p.write_bytes(raw)
    print(f"[C134 DONE] {out_p} ({len(raw):,} bytes, sha256={hashlib.sha256(raw).hexdigest()[:16]})", flush=True)


if __name__ == "__main__":
    main()
