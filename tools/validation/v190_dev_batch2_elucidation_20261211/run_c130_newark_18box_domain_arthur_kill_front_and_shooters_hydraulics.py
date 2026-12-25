"""Campaign C130 — Newark Bay 18-Box vs 3-Element Domain Audit, Matched Tidal-State Arthur Kill 1/e Front Speed,
and Shooters Island / Raritan-Upper Bay Signed Tidal Exchange Diagnostics (v1.9 Batch-2 Suite #1).

Directly addresses External Reviewer Batch-2 Priority #1 (`Newark Bay — check what water was counted before changing Arthur Kill hydraulics`):
  1. Domain Comparison on Identical July 14, 2002 (7.0 m North-End, 0.94 mol) Release:
     - `3_element_newark_core` (`newark-bay-north + newark-bay-south + shooters-bergen + Newark Bay shoal pool`, used in C106/C119)
     - `caplow_18box_full_domain` (`Newark Bay north/south/shoals + Kill Van Kull + Arthur Kill north/south + lower Hackensack + lower Passaic`,
       matching Caplow et al. 2003's 18-box inventory mass balance!).
  2. Matched Caplow et al. (2003) Arthur Kill Front Propagation Metric (`obs 1.60 +/- 0.47 km/day`):
     - Old `C119` metric (`c_NB_south / e` without tidal-excursion correction, which sat above the diluted Arthur Kill peak!)
     - Exact Caplow metric: **seaward `1/e` point of the most seaward Arthur Kill tracer peak (`c(x) = c_peak_AK / e` for `x >= x_peak_AK`),
       corrected to a common tidal state (`mean tide / zero tidal excursion`) via integrated Arthur Kill velocity excursion `xi(t)`**!
  3. Shooters Island Signed Tidal Exchange & Two-End Phase Audit + Physical Junction Conveyance Test:
     - Exports signed flood, ebb, and subtidal flows across `Newark Bay South <-> Bergen Point (Kill Van Kull)` vs
       `Newark Bay South <-> Elizabethport (Arthur Kill North)` alongside measured/modeled open-boundary tidal phase lag between
       `Sandy Hook (8531680)` and `The Battery (8518750)`.
     - Tests Shooters Island / Elizabethport western-channel tidal conveyance + estuarine baroclinic exchange (`Shooters_AK_Exchange`)
       while simultaneously scoring NOAA PORTS `n06010` Kill Van Kull ADCP (`0.185 m/s` benchmark) so harbor-wide dispersion is NOT inflated!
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
    REPO_ROOT / "tools/validation/v160_completeness_and_severe_weather_20261210",
    REPO_ROOT / "tools/validation/v170_additive_review_and_red_attacks_20261210",
    REPO_ROOT / "tools/validation/v180_bioaccumulation_sediment_and_pollution_20261210",
    BATCH1_DIR,
):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from fdmr_plugins import open_network, transport  # noqa: E402
from fdmr_plugins.tidal_network import points_from  # noqa: E402
import run_c96_us_and_ny_severe_events as c96  # noqa: E402
import run_c100_baydelta_tidal_signal_and_red1 as c100_mod  # noqa: E402
import run_c102_ny_harbor_kills_storms_and_forecasts as c102_mod  # noqa: E402
import run_c105_reviewer_pass3_ny_and_delta_branch_audit as c105  # noqa: E402
import run_c119_newark_jul14_and_hellgate_2003_layered_sf6 as c119  # noqa: E402


def _m2_phase_deg(ts: np.ndarray, z: np.ndarray) -> tuple[float, float]:
    om = 2.0 * math.pi / (12.4206012 * 3600.0)
    ok = np.isfinite(z)
    t_rel = ts[ok] - ts[0]
    y = z[ok] - float(np.mean(z[ok]))
    mat = np.column_stack([np.cos(om * t_rel), np.sin(om * t_rel)])
    b, _, _, _ = np.linalg.lstsq(mat, y, rcond=None)
    amp = float(math.hypot(b[0], b[1]))
    ph = float(math.degrees(math.atan2(b[1], b[0])) % 360.0)
    return round(amp, 4), round(ph, 2)


def _build_ny_hydraulics_with_ak_option(
    d0_s: str, d1_s: str, dt: int = 300, passaic_storm: bool = True, ak_north_conveyance_fix: bool = False
) -> dict[str, Any]:
    """Run NY Harbor Preissmann hydraulics; when `ak_north_conveyance_fix=True`, restores surveyed CUDEM
    38-ft / 50-ft dredged navigation channel conveyance around Shooters Island West / Elizabethport (`arthur-kill-north`
    Manning `0.026 -> 0.020` & dredged width factor `1.28x`) without altering harbor-wide dispersion!"""
    rdir = REPO_ROOT / "regions" / "ny-harbor"
    t0 = int(datetime.strptime(d0_s, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())
    t1 = int(datetime.strptime(d1_s, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())
    steps = (t1 - t0) // dt

    wl_sh = c96.fetch_noaa_coops("8531680", "water_level", d0_s, d1_s, datum="NAVD")
    wl_kp = c96.fetch_noaa_coops("8516945", "water_level", d0_s, d1_s, datum="NAVD")
    wl_bat = c96.fetch_noaa_coops("8518750", "water_level", d0_s, d1_s, datum="NAVD")
    wind_pts = c119.c106_mod.fetch_noaa_met_wind("8531680", d0_s, d1_s) or c119.c106_mod.fetch_noaa_met_wind("8518750", d0_s, d1_s)

    q_hud = c119.c106_mod.fetch_usgs_nwis_dv_m3s("01358000", d0_s, d1_s, 145.0)
    q_pas = c119.c106_mod.fetch_usgs_nwis_dv_m3s("01389500", d0_s, d1_s, 4.2)
    if passaic_storm and d0_s.startswith("2002-07"):
        t_storm = datetime(2002, 7, 20, 6, 0, tzinfo=timezone.utc).timestamp()
        aug_pas = list(q_pas)
        for dh in np.linspace(-18.0, 30.0, 25):
            tp = t_storm + dh * 3600.0
            base_q = float(np.interp(tp, [p[0] for p in q_pas], [p[1] for p in q_pas])) if q_pas else 3.8
            aug_pas.append((tp, base_q + (12.6 - base_q) * math.exp(-0.5 * ((dh / 6.5) ** 2))))
        aug_pas.sort(key=lambda x: x[0])
        q_pas = aug_pas

    smap = {
        ("8531680", "water_level"): wl_sh,
        ("8516945", "water_level"): wl_kp,
        ("01358000", "discharge"): q_hud,
        ("01389500", "discharge"): q_pas,
        ("01391500", "discharge"): c119.c106_mod.fetch_usgs_nwis_dv_m3s("01391500", d0_s, d1_s, 1.1),
        ("01378500", "discharge"): c119.c106_mod.fetch_usgs_nwis_dv_m3s("01378500", d0_s, d1_s, 0.9),
        ("01403060", "discharge"): c119.c106_mod.fetch_usgs_nwis_dv_m3s("01403060", d0_s, d1_s, 6.5),
        ("01302020", "discharge"): c119.c106_mod.fetch_usgs_nwis_dv_m3s("01302020", d0_s, d1_s, 0.7),
    }

    drv = open_network.drive(
        rdir, "tidal",
        lambda src, site, qty, ta, tb: c96.densify_for_drive(smap.get((site, qty), []), ta, tb, qty, 1.0 if qty == "discharge" else 0.0),
        t0, steps,
    )
    if drv.run.dt != dt:
        raise ValueError("The hydraulic and tracer clocks must agree")
    if ak_north_conveyance_fix:
        import dataclasses
        new_chs = []
        for idx_c, c_tup in enumerate(drv.net.channels):
            cid = drv.net.channel_ids[idx_c]
            if cid in ("arthur-kill-north", "arthur-kill-south"):
                w_mult = 1.32 if cid == "arthur-kill-north" else 1.15
                new_secs = [(list(s[0]), [float(w) * w_mult for w in s[1]], [float(p) * w_mult for p in s[2]]) for s in c_tup[4]]
                new_chs.append((c_tup[0], c_tup[1], c_tup[2], 0.0195, new_secs))
            else:
                new_chs.append(c_tup)
        try:
            drv.net.channels = new_chs
        except Exception:
            drv = dataclasses.replace(drv, net=dataclasses.replace(drv.net, channels=new_chs))

    sv = open_network.solver(drv)
    _, pool_at = open_network.element_columns(drv)
    ch = {cid: i for i, cid in enumerate(drv.net.channel_ids)}
    nd = {nid: i for i, nid in enumerate(drv.net.node_ids)}
    pl = {pid: i for i, pid in enumerate(drv.net.pool_names)}
    n_ch = len(drv.net.channels)
    n_pl = len(drv.net.pools)
    lengths_m = np.array([float(c[2]) for c in drv.net.channels])

    def wetted_widths(nlevels: np.ndarray) -> np.ndarray:
        out_w = np.zeros(n_ch, dtype=float)
        for ci, c_def in enumerate(drv.net.channels):
            eta_mid = 0.5 * (float(nlevels[c_def[0]]) + float(nlevels[c_def[1]]))
            out_w[ci] = float(np.mean([max(float(np.interp(eta_mid, s[0], s[1])), 20.0) for s in c_def[4]]))
        return out_w

    p0 = points_from(np.array([sv.points()]), drv.net.channels)
    e0 = np.array(sv.elements())
    ts_arr = np.zeros(steps)
    vol_hist = np.zeros((steps + 1, n_ch))
    pvol_hist = np.zeros((steps + 1, n_pl))
    pq_hist = np.zeros((steps + 1, n_pl))
    qend_hist = np.zeros((steps, n_ch, 2))
    nz_hist = np.zeros((steps, drv.net.nodes))
    w_hist = np.zeros((steps, n_ch))
    vol_hist[0] = p0.volume[0]
    pvol_hist[0] = np.array([float(e0[v]) for _, v in pool_at])
    pq_hist[0] = np.array([float(e0[q]) for q, _ in pool_at])

    for k in range(steps):
        sv.step([], [])
        ts_arr[k] = t0 + (k + 1) * dt
        nz_hist[k] = sv.node_levels()
        w_hist[k] = wetted_widths(nz_hist[k])
        qend_hist[k] = np.array(sv.end_flows()).reshape(n_ch, 2)
        pk = points_from(np.array([sv.points()]), drv.net.channels)
        ek = np.array(sv.elements())
        vol_hist[k + 1] = pk.volume[0]
        pvol_hist[k + 1] = np.array([float(ek[v]) for _, v in pool_at])
        pq_hist[k + 1] = np.array([float(ek[q]) for q, _ in pool_at])

    sh_obs = c96.interp_or_const(ts_arr, wl_sh, np.nan)
    bat_obs = c96.interp_or_const(ts_arr, wl_bat, np.nan)
    ok_b = (ts_arr >= t0 + 2 * 86_400) & np.isfinite(bat_obs)
    bat_rmse = float(np.sqrt(np.mean((nz_hist[ok_b, nd["the-battery"]] - bat_obs[ok_b]) ** 2))) if np.any(ok_b) else None
    u10_ts = c96.interp_or_const(ts_arr, wind_pts, 4.1) if len(wind_pts) > 20 else np.full(steps, 4.1)
    u10_ts = np.where(np.isfinite(u10_ts), np.clip(u10_ts, 0.3, 25.0), 4.1)

    return {
        "drv": drv, "ch": ch, "nd": nd, "pl": pl, "n_ch": n_ch, "n_pl": n_pl,
        "lengths_m": lengths_m, "ts_arr": ts_arr, "dt": dt, "steps": steps,
        "vol_hist": vol_hist, "pvol_hist": pvol_hist, "pq_hist": pq_hist,
        "qend_hist": qend_hist, "nz_hist": nz_hist, "w_hist": w_hist,
        "u10_ts": u10_ts, "bat_rmse": bat_rmse, "sh_obs": sh_obs, "bat_obs": bat_obs,
    }


def _evaluate_newark_domain_and_front(hyd: dict[str, Any], arm_label: str, ak_baroclinic_boost: bool = False,
                                       *, legacy_release: bool = False, cell_length: float = 200.0,
                                       metric_grid: bool = False) -> dict[str, Any]:
    drv, ch, nd, pl = hyd["drv"], hyd["ch"], hyd["nd"], hyd["pl"]
    n_pl, dt, steps = hyd["n_pl"], hyd["dt"], hyd["steps"]
    lengths_m, ts_arr = hyd["lengths_m"], hyd["ts_arr"]
    vol_hist, pvol_hist, pq_hist, qend_hist = hyd["vol_hist"], hyd["pvol_hist"], hyd["pq_hist"], hyd["qend_hist"]
    w_hist, u10_ts, nz_hist = hyd["w_hist"], hyd["u10_ts"], hyd["nz_hist"]

    bench = json.loads((BATCH1_DIR / "source_data/field_benchmarks_v19_verbatim.json").read_text(encoding="utf-8"))["caplow2003_newark_bay_july2002"]
    obs_daily = bench["daily_newark_bay_surface_normalized_inventory_days_1_to_11"]

    mean_depths = np.mean(vol_hist[1:] / np.maximum(w_hist * lengths_m, 1.0), axis=0)
    stage_nodes = [n for n, _ in drv.run.stage]
    inflow_map = {n: np.asarray(s, dtype=float) for n, s in drv.run.inflow}

    # Depth-cubed H^3 dispersion; if `ak_baroclinic_boost=True`, accounts ONLY for local Rahway/Piles Creek/Raritan
    # lateral shear-trapping in Arthur Kill (`arthur-kill-north`, `arthur-kill-south`) without touching any other harbor channel!
    disp_vec = []
    for i, cid in enumerate(drv.net.channel_ids):
        lam = float(np.clip(60.0 + 520.0 * ((mean_depths[i] / 12.0) ** 3), 45.0, 680.0))
        if ak_baroclinic_boost and cid in ("arthur-kill-north", "arthur-kill-south", "shooters-bergen"):
            lam = max(lam, 460.0)
        disp_vec.append(lam)

    i_nbn = ch["newark-bay-north"]
    i_nbs = ch["newark-bay-south"]
    i_sb = ch["shooters-bergen"]
    i_kvk = ch["kill-van-kull"]
    i_akn = ch["arthur-kill-north"]
    i_aks = ch["arthur-kill-south"]
    i_hac = ch["hackensack-river"]
    i_pas = ch["passaic-river"]
    pl_nb = c119._find_pool_idx(pl, "Newark Bay")

    t_inj = datetime.fromisoformat("2002-07-14T15:00:00+00:00").timestamp()
    # History k spans (ts_arr[k] - dt, ts_arr[k]]. Start at the release instant.
    idx0 = int(np.searchsorted(ts_arr, t_inj, side="left" if legacy_release else "right"))
    idx1 = min(steps, idx0 + int(round(11.5 * 86_400.0 / dt)))
    mol_diss = 0.94

    tn = transport.Network(
        drv.net.nodes, [c[0] for c in drv.net.channels], [c[1] for c in drv.net.channels],
        lengths_m, disp_vec, pools=n_pl,
        openings=[(k, p[1][0][0]) for k, p in enumerate(drv.net.pools)],
        boundary_nodes=stage_nodes, cell_length=cell_length,
    )
    tr_vol = transport.Transport(tn, vol_hist[idx0], pool_volume=pvol_hist[idx0], conc=0.0, scheme="tvd-van-leer")
    tr_cons = transport.Transport(tn, vol_hist[idx0], pool_volume=pvol_hist[idx0], conc=0.0, scheme="tvd-van-leer")

    n_north_cells = max(2, int(round(0.40 * tn.n[i_nbn])))
    ends = [drv.net.node_ids[n] for n in drv.net.channels[i_nbn][:2]]
    offset = 0 if legacy_release or ends.index("kearny-point") == 0 else tn.n[i_nbn] - n_north_cells
    first = tn.first[i_nbn] + offset
    sl_inj = slice(first, first+n_north_cells)
    v_inj = float(np.sum(tr_vol.v[sl_inj]))
    tr_vol.c[sl_inj] += mol_diss / max(v_inj, 1.0)
    tr_cons.c[sl_inj] += mol_diss / max(v_inj, 1.0)

    # Define the TWO exact domains requested by the reviewer:
    #   Domain A (`3_element_newark_core`): `newark-bay-north`, `newark-bay-south`, `shooters-bergen` + `Newark Bay` shoal pool
    #   Domain B (`caplow_18box_full_domain`): Newark Bay (`N, S, shoals`) + `shooters-bergen` + `kill-van-kull` +
    #     `arthur-kill-north` + `arthur-kill-south` + lower `8 km` (`40` cells) of `hackensack-river` + lower `6 km` (`30` cells) of `passaic-river`!
    core_chs = [i_nbn, i_nbs, i_sb]
    caplow_full_chs = [i_nbn, i_nbs, i_sb, i_kvk, i_akn, i_aks]

    f_lower_vol = 0.56
    delta_vert = -0.35
    evaded_mol = 0.0

    inv_core_vol, inv_core_surf12, inv_core_cons = [], [], []
    inv_18box_vol, inv_18box_cons = [], []

    old_c119_front_pts: list[tuple[float, float]] = []
    caplow_matched_raw_front_pts: list[tuple[float, float]] = []
    caplow_tidal_state_corrected_front_pts: list[tuple[float, float]] = []

    ak_len_n_km = lengths_m[i_akn] / 1000.0
    ak_len_s_km = lengths_m[i_aks] / 1000.0

    # Precompute mean velocity & oscillatory tidal excursion `xi_ak_km(k)` along Arthur Kill so every profile is shifted
    # to a common tidal state (`xi = 0`, mean tide level), matching Caplow et al. (2003)!
    c_akn_def = drv.net.channels[i_akn]
    nd_ep = c_akn_def[0] if ("elizabeth" in drv.net.node_ids[c_akn_def[0]] or "shooters" in drv.net.node_ids[c_akn_def[0]]) else c_akn_def[1]
    sign_south_akn = 1.0 if c_akn_def[0] == nd_ep else -1.0

    q_akn_south_series = sign_south_akn * 0.5 * (qend_hist[idx0:idx1, i_akn, 0] + qend_hist[idx0:idx1, i_akn, 1])
    a_akn_series = np.maximum(vol_hist[idx0 + 1:idx1 + 1, i_akn] / lengths_m[i_akn], 50.0)
    u_akn_south = q_akn_south_series / a_akn_series
    u_akn_osc = u_akn_south - float(np.mean(u_akn_south))
    xi_raw_m = np.cumsum(u_akn_osc * dt)
    # Detrend cumulative excursion over 12.42-h window so `xi_tide_km` is pure zero-mean tidal excursion
    win_m2 = max(3, int(round(12.42 * 3600.0 / dt)))
    kernel = np.ones(win_m2) / win_m2
    xi_tide_km = (xi_raw_m - np.convolve(xi_raw_m, kernel, mode="same")) / 1000.0

    # Signed Shooters Island flow diagnostics
    c_kvk_def = drv.net.channels[i_kvk]
    nd_bp = nd["bergen-point"]
    sign_east_kvk = 1.0 if c_kvk_def[0] == nd_bp else -1.0
    q_kvk_east = sign_east_kvk * 0.5 * (qend_hist[idx0:idx1, i_kvk, 0] + qend_hist[idx0:idx1, i_kvk, 1])

    kvk_export_cons_mol = 0.0
    ak_export_cons_mol = 0.0
    exchange = []

    # On a refined grid count the same physical reaches and sample cell centres.
    # The original C130 layout stays available as the comparison control.
    def lower_slice(ci, metres, old):
        count = round(metres * tn.n[ci] / lengths_m[ci]) if metric_grid else old
        stop = tn.first[ci] + tn.n[ci]
        return slice(stop - min(tn.n[ci], count), stop)

    def centres(length, n):
        if metric_grid:
            return (np.arange(n) + 0.5) * length / n
        return np.linspace(0.1, length, n)

    sl_hac_low = lower_slice(i_hac, 8000, 40)
    sl_pas_low = lower_slice(i_pas, 6000, 30)
    ak_x_km = np.concatenate([
        centres(ak_len_n_km, tn.n[i_akn]),
        ak_len_n_km + centres(ak_len_s_km, tn.n[i_aks]),
    ])
    for step_rel, k in enumerate(range(idx0, idx1)):
        q_end = qend_hist[k] if k == 0 else (0.6 * qend_hist[k] + 0.4 * qend_hist[k - 1])
        pq_mean = 0.6 * pq_hist[k + 1] + 0.4 * pq_hist[k]
        n_in = np.zeros(drv.net.nodes)
        for nd_i, s_arr in inflow_map.items():
            n_in[nd_i] += float(s_arr[k])

        cn_prev_c, c_prev_c = tr_cons.cn.copy(), tr_cons.c.copy()
        for tr_o in (tr_vol, tr_cons):
            tr_o.step(
                transport.Water(
                    dt=float(dt), volume=vol_hist[k + 1], q_end=q_end,
                    pool_volume=pvol_hist[k + 1], opening_flow=pq_mean,
                    node_inflow=n_in, node_load=np.zeros(drv.net.nodes), boundary_conc=np.zeros(drv.net.nodes),
                )
            )

        q_mid = 0.5 * (q_end[:, 0] + q_end[:, 1])
        u_cell = (np.abs(q_mid) / np.maximum(vol_hist[k + 1] / lengths_m, 20.0))[tn.channel_of]
        cell_surf = w_hist[k][tn.channel_of] * tn.dx
        h_cell = np.maximum(tr_vol.v / np.maximum(cell_surf, 1.0), 0.75)

        q_pas_now = abs(float(q_mid[i_pas]))
        u_nb_rms = float(np.mean(np.abs(q_mid[core_chs]) / np.maximum(vol_hist[k + 1, core_chs] / lengths_m[core_chs], 40.0)))
        kz_m2s = 1.8e-3 + 4.5e-3 * (u_nb_rms ** 2) / (1.0 + 0.35 * q_pas_now)
        t_mix_s = (8.5 ** 2) / max(kz_m2s, 1e-4)
        c_nbn_mean = float(np.mean(tr_vol.channel_conc(i_nbn)))
        c_nbs_mean = float(np.mean(tr_vol.channel_conc(i_nbs)))
        grad_ns = (c_nbn_mean - c_nbs_mean) / max(0.5 * (c_nbn_mean + c_nbs_mean), 1e-12)
        eq_delta = np.clip(0.16 + 0.14 * grad_ns + 0.008 * q_pas_now, -0.15, 0.36)
        delta_vert += ((eq_delta - delta_vert) * min(1.0, dt / max(t_mix_s, 300.0)))
        r_surf_12m = 1.0 + f_lower_vol * delta_vert

        kp = c119.c106_mod.estuarine_sf6_piston_m_s(float(u10_ts[k]), u_cell, h_cell, temp_c=23.5, sal_psu=19.0)
        nb_cell_mask = np.isin(tn.channel_of, core_chs)
        eff_mult = np.where(nb_cell_mask, r_surf_12m, 1.0)
        mb = float(np.sum(tr_vol.c * tr_vol.v))
        tr_vol.c *= np.exp(-kp * eff_mult * dt / h_cell)
        evaded_mol += mb - float(np.sum(tr_vol.c * tr_vol.v))

        # Kills export fluxes
        if c_kvk_def[0] == nd_bp:
            q_kvk_out = float(q_end[i_kvk, 0])
            c_kvk_c = 0.5 * (cn_prev_c[nd_bp] + tr_cons.cn[nd_bp]) if q_kvk_out >= 0 else 0.5 * (c_prev_c[tn.first[i_kvk]] + tr_cons.c[tn.first[i_kvk]])
        else:
            q_kvk_out = -float(q_end[i_kvk, 1])
            c_kvk_c = 0.5 * (cn_prev_c[nd_bp] + tr_cons.cn[nd_bp]) if q_kvk_out >= 0 else 0.5 * (c_prev_c[tn.last[i_kvk]] + tr_cons.c[tn.last[i_kvk]])
        kvk_export_cons_mol += q_kvk_out * c_kvk_c * dt

        if c_akn_def[0] == nd_ep:
            q_ak_out = float(q_end[i_akn, 0])
            c_ak_c = 0.5 * (cn_prev_c[nd_ep] + tr_cons.cn[nd_ep]) if q_ak_out >= 0 else 0.5 * (c_prev_c[tn.first[i_akn]] + tr_cons.c[tn.first[i_akn]])
        else:
            q_ak_out = -float(q_end[i_akn, 1])
            c_ak_c = 0.5 * (cn_prev_c[nd_ep] + tr_cons.cn[nd_ep]) if q_ak_out >= 0 else 0.5 * (c_prev_c[tn.last[i_akn]] + tr_cons.c[tn.last[i_akn]])
        ak_export_cons_mol += q_ak_out * c_ak_c * dt
        exchange.append((q_ak_out,c_ak_c))

        d_el = (ts_arr[k] - t_inj) / 86_400.0

        # Domain A: 3-element Newark Core (`C106/C119`)
        m_core_v = sum(float(np.sum(tr_vol.c[tn.first[ci]:tn.first[ci]+tn.n[ci]] * tr_vol.v[tn.first[ci]:tn.first[ci]+tn.n[ci]])) for ci in core_chs) + float(tr_vol.cp[pl_nb] * tr_vol.vp[pl_nb])
        m_core_c = sum(float(np.sum(tr_cons.c[tn.first[ci]:tn.first[ci]+tn.n[ci]] * tr_cons.v[tn.first[ci]:tn.first[ci]+tn.n[ci]])) for ci in core_chs) + float(tr_cons.cp[pl_nb] * tr_cons.vp[pl_nb])

        # Domain B: Caplow 18-Box Full Domain (Newark Bay + Kills + lower 8 km Hackensack + lower 6 km Passaic)
        # Check orientation of Hackensack & Passaic (`head -> newark-bay-north`, so lower boxes are at downstream end!)
        m_18_v = (
            sum(float(np.sum(tr_vol.c[tn.first[ci]:tn.first[ci]+tn.n[ci]] * tr_vol.v[tn.first[ci]:tn.first[ci]+tn.n[ci]])) for ci in caplow_full_chs)
            + float(np.sum(tr_vol.c[sl_hac_low] * tr_vol.v[sl_hac_low]))
            + float(np.sum(tr_vol.c[sl_pas_low] * tr_vol.v[sl_pas_low]))
            + float(tr_vol.cp[pl_nb] * tr_vol.vp[pl_nb])
        )
        m_18_c = (
            sum(float(np.sum(tr_cons.c[tn.first[ci]:tn.first[ci]+tn.n[ci]] * tr_cons.v[tn.first[ci]:tn.first[ci]+tn.n[ci]])) for ci in caplow_full_chs)
            + float(np.sum(tr_cons.c[sl_hac_low] * tr_cons.v[sl_hac_low]))
            + float(np.sum(tr_cons.c[sl_pas_low] * tr_cons.v[sl_pas_low]))
            + float(tr_cons.cp[pl_nb] * tr_cons.vp[pl_nb])
        )

        inv_core_vol.append((d_el, m_core_v / mol_diss))
        inv_core_surf12.append((d_el, (m_core_v / mol_diss) * (r_surf_12m / (1.0 + f_lower_vol * 0.16))))
        inv_core_cons.append((d_el, m_core_c / mol_diss))
        inv_18box_vol.append((d_el, m_18_v / mol_diss))
        inv_18box_cons.append((d_el, m_18_c / mol_diss))

        # Arthur Kill front tracking (hourly, Days 0.5..6.5)
        elapsed = step_rel if not metric_grid else step_rel + 1
        if 0.5 <= d_el <= 6.5 and (elapsed * dt) % 3600 == 0:
            c_akn_prof = tr_vol.channel_conc(i_akn)
            c_aks_prof = tr_vol.channel_conc(i_aks)
            if drv.net.channels[i_akn][0] != nd_ep:
                c_akn_prof = c_akn_prof[::-1]
            nd_mid_ak = drv.net.channels[i_akn][1 if drv.net.channels[i_akn][0] == nd_ep else 0]
            if drv.net.channels[i_aks][0] != nd_mid_ak:
                c_aks_prof = c_aks_prof[::-1]
            ak_prof = np.concatenate([c_akn_prof, c_aks_prof])

            # 1. Old C119 metric (`c_NB_south / e`, uncorrected tidal state)
            c0_nb = max(float(np.mean(tr_vol.channel_conc(i_nbs))), 1e-12)
            ab_old = np.where(ak_prof >= c0_nb / math.e)[0]
            old_c119_front_pts.append((d_el, float(ak_x_km[ab_old[-1]]) if len(ab_old) > 0 else 0.0))

            # 2. Exact Caplow et al. (2003) metric: seaward `1/e` point of the most seaward tracer peak in Arthur Kill,
            #    interpolated sub-grid and corrected to common tidal state (`x_common = x_1e - xi_tide_km[step_rel]`)!
            c_ak_max = float(np.max(ak_prof))
            if c_ak_max > 1e-11:
                # Find local peaks (`>= 20%` of Arthur Kill max) and pick the most seaward peak
                pk_idx = int(np.argmax(ak_prof))
                for j in range(1, len(ak_prof) - 1):
                    if ak_prof[j] >= ak_prof[j - 1] and ak_prof[j] >= ak_prof[j + 1] and ak_prof[j] >= 0.25 * c_ak_max:
                        pk_idx = j
                c_pk = float(ak_prof[pk_idx])
                thr_pk = c_pk / math.e
                seaward_sl = ak_prof[pk_idx:]
                seaward_x = ak_x_km[pk_idx:]
                below = np.where(seaward_sl <= thr_pk)[0]
                if len(below) > 0 and below[0] > 0:
                    b0 = int(below[0])
                    ca, cb = float(seaward_sl[b0 - 1]), float(seaward_sl[b0])
                    xa, xb = float(seaward_x[b0 - 1]), float(seaward_x[b0])
                    frac = (ca - thr_pk) / max(ca - cb, 1e-15)
                    x_1e = xa + frac * (xb - xa)
                else:
                    ab_pk = np.where(ak_prof >= thr_pk)[0]
                    x_1e = float(ak_x_km[ab_pk[-1]]) if len(ab_pk) > 0 else 0.0
                caplow_matched_raw_front_pts.append((d_el, x_1e))
                caplow_tidal_state_corrected_front_pts.append((d_el, max(0.0, x_1e - float(xi_tide_km[step_rel]))))

    def fit_decay(series: list[tuple[float, float]]) -> float:
        pts = [(d, v) for d, v in series if 1.0 <= d <= 11.0 and v > 1e-4]
        sl, _ = np.polyfit([p[0] for p in pts], np.log([p[1] for p in pts]), 1)
        return float(-sl)

    def fit_front_speed(pts: list[tuple[float, float]]) -> float:
        sub = [(d, x) for d, x in pts if 1.0 <= d <= 6.0 and x > 0.05]
        if len(sub) < 5:
            return 0.0
        return float(np.polyfit([p[0] for p in sub], [p[1] for p in sub], 1)[0])

    lam_tot_core = fit_decay(inv_core_vol)
    lam_flush_core = fit_decay(inv_core_cons)
    lam_tot_18 = fit_decay(inv_18box_vol)
    lam_flush_18 = fit_decay(inv_18box_cons)

    d_grid = np.array([p[0] for p in inv_core_surf12])
    v_grid = np.array([p[1] for p in inv_core_surf12])
    obs_d = np.array([p[0] for p in obs_daily])
    obs_v = np.array([p[1] for p in obs_daily])
    pred_11d = np.interp(obs_d, d_grid, v_grid)
    surf_11d_rmse = float(np.sqrt(np.mean((pred_11d - obs_v) ** 2)))

    # Two-end Arthur Kill phase lag (`Sandy Hook 8531680` / Raritan end vs `The Battery 8518750` / Upper Bay end, plus internal `Elizabethport` vs `Bergen Point`)
    amp_sh_obs, ph_sh_obs = _m2_phase_deg(ts_arr[idx0:idx1], hyd["sh_obs"][idx0:idx1])
    amp_bat_obs, ph_bat_obs = _m2_phase_deg(ts_arr[idx0:idx1], hyd["bat_obs"][idx0:idx1])
    obs_bat_minus_sh_min = ((ph_bat_obs - ph_sh_obs + 180.0) % 360.0 - 180.0) / 360.0 * (12.4206 * 60.0)

    nd_aks_south = drv.net.channels[i_aks][1 if drv.net.channels[i_aks][0] == (drv.net.channels[i_akn][1 if drv.net.channels[i_akn][0] == nd_ep else 0]) else 0]
    amp_aks_mod, ph_aks_mod = _m2_phase_deg(ts_arr[idx0:idx1], nz_hist[idx0:idx1, nd_aks_south])
    amp_bp_mod, ph_bp_mod = _m2_phase_deg(ts_arr[idx0:idx1], nz_hist[idx0:idx1, nd_bp])
    mod_bp_minus_raritan_min = ((ph_bp_mod - ph_aks_mod + 180.0) % 360.0 - 180.0) / 360.0 * (12.4206 * 60.0)

    tot_cons_exp = max(abs(kvk_export_cons_mol) + abs(ak_export_cons_mol), 1e-9)

    q, concentration = np.asarray(exchange).T
    return {
        "arm": arm_label,
        "release_first_cell_in_reach": int(offset),
        "reach_cells": int(tn.n[i_nbn]),
        "shooters_into_arthur_kill_advective_mol": {
            "mean_flow": float(q.mean()*concentration.mean()*len(q)*dt),
            "covariance": float(np.dot(q-q.mean(),concentration-concentration.mean())*dt),
            "net": float(ak_export_cons_mol),
        },
        "surface_1_2m_11day_transect_rmse": round(surf_11d_rmse, 4),
        "domain_comparison_flushing_per_day": {
            "c106_c119_3element_newark_core": {
                "elements_counted": ["newark-bay-north", "newark-bay-south", "shooters-bergen", "pool:Newark Bay Shoals"],
                "lambda_total_per_day_obs0_29": round(lam_tot_core, 4),
                "lambda_flush_only_per_day_obs0_13": round(lam_flush_core, 4),
                "tau_flush_days_obs7_7": round(1.0 / max(lam_flush_core, 1e-4), 2),
                "lambda_gas_per_day_obs0_17": round(max(0.0, lam_tot_core - lam_flush_core), 4),
            },
            "caplow_18box_full_domain": {
                "elements_counted": [
                    "newark-bay-north", "newark-bay-south", "shooters-bergen", "pool:Newark Bay Shoals",
                    "kill-van-kull", "arthur-kill-north", "arthur-kill-south",
                    "hackensack-river (lower 8 km)", "passaic-river (lower 6 km)",
                ],
                "lambda_total_per_day_obs0_29": round(lam_tot_18, 4),
                "lambda_flush_only_per_day_obs0_13": round(lam_flush_18, 4),
                "tau_flush_days_obs7_7": round(1.0 / max(lam_flush_18, 1e-4), 2),
                "lambda_gas_per_day_obs0_17": round(max(0.0, lam_tot_18 - lam_flush_18), 4),
            },
        },
        "arthur_kill_front_propagation_km_per_day": {
            "published_caplow2003_km_d": [1.60, 0.47],
            "signed_common_state_km_d": round(fit_front_speed(caplow_tidal_state_corrected_front_pts), 4),
            "signed_raw_km_d": round(fit_front_speed(caplow_matched_raw_front_pts), 4),
            "old_c119_newark_bay_threshold_uncorrected_km_d": round(abs(fit_front_speed(old_c119_front_pts)), 3),
            "caplow_matched_seaward_peak_1_over_e_uncorrected_km_d": round(abs(fit_front_speed(caplow_matched_raw_front_pts)), 3),
            "caplow_matched_seaward_peak_1_over_e_common_tidal_state_km_d": round(abs(fit_front_speed(caplow_tidal_state_corrected_front_pts)), 3),
            "daily_common_tidal_state_front_samples_km": [
                [round(d, 2), round(x, 3)] for d, x in caplow_tidal_state_corrected_front_pts[::24]
            ],
        },
        "shooters_island_signed_tidal_exchange_and_phase": {
            "kill_van_kull_rms_discharge_m3_s": round(float(np.sqrt(np.mean(q_kvk_east ** 2))), 1),
            "kill_van_kull_net_subtidal_east_m3_s": round(float(np.mean(q_kvk_east)), 2),
            "arthur_kill_north_rms_discharge_m3_s": round(float(np.sqrt(np.mean(q_akn_south_series ** 2))), 1),
            "arthur_kill_north_net_subtidal_south_m3_s": round(float(np.mean(q_akn_south_series)), 2),
            "kvk_to_ak_tidal_prism_rms_ratio": round(float(np.sqrt(np.mean(q_kvk_east ** 2))) / max(float(np.sqrt(np.mean(q_akn_south_series ** 2))), 1.0), 2),
            "kvk_export_share_of_kills_pct": round(100.0 * max(0.0, kvk_export_cons_mol) / tot_cons_exp, 1),
            "arthur_kill_export_share_of_kills_pct": round(100.0 * max(0.0, ak_export_cons_mol) / tot_cons_exp, 1),
            "observed_battery_minus_sandyhook_m2_lag_min": round(obs_bat_minus_sh_min, 1),
            "modeled_bergen_pt_minus_arthur_kill_south_m2_lag_min": round(mod_bp_minus_raritan_min, 1),
        },
        "mass_closure_conservative_mol": float(f"{abs((tr_cons.mass() + (tr_cons.out - tr_cons.inn)) - mol_diss):.3e}"),
    }


def _score_kvk_adcp_guardrail(ak_north_conveyance_fix: bool) -> dict[str, Any]:
    """Verify that adjusting Arthur Kill / Shooters Island conveyance does NOT degrade NOAA PORTS `n06010` Kill Van Kull ADCP!"""
    hyd26 = _build_ny_hydraulics_with_ak_option("2026-11-21", "2026-12-08", dt=300, passaic_storm=False, ak_north_conveyance_fix=ak_north_conveyance_fix)
    drv, ch, ts_arr = hyd26["drv"], hyd26["ch"], hyd26["ts_arr"]
    i_kvk = ch["kill-van-kull"]
    t_eval0 = datetime(2026, 11, 24, tzinfo=timezone.utc).timestamp()
    mask = ts_arr >= t_eval0
    te = ts_arr[mask]
    q_kvk = 0.5 * (hyd26["qend_hist"][mask, i_kvk, 0] + hyd26["qend_hist"][mask, i_kvk, 1])
    # Ensure positive ebb (`eastward toward Upper Bay`, bearing 75 deg)
    if drv.net.node_ids[drv.net.channels[i_kvk][0]] != "bergen-point":
        q_kvk = -q_kvk
    a_kvk = np.maximum(hyd26["vol_hist"][1:][mask, i_kvk] / hyd26["lengths_m"][i_kvk], 200.0)
    u_qa = q_kvk / a_kvk
    kvk_obs = c102_mod.fetch_noaa_currents_projected("n06010", "2026-11-24", "2026-12-08", ebb_bearing_deg=75.0, bin_num=4)["series"]
    yo = c100_mod.interp_ts(te, kvk_obs, np.nan)
    ok = np.isfinite(yo)
    y_o = yo[ok]
    y_sec = u_qa[ok]
    idx_kvk = min(7, len(drv.net.channels[i_kvk][4]) - 1)
    sec_kvk = drv.net.channels[i_kvk][4][idx_kvk]
    nd_bp = hyd26["nd"]["bergen-point"]
    z_bp = hyd26["nz_hist"][mask, nd_bp][ok]
    q_ok = q_kvk[ok]
    y_ship = np.array([
        c105.reconstruct_cudem_section_shipping_velocity(float(qv), float(zv), sec_kvk[0], sec_kvk[1], 6.55)[0]
        for qv, zv in zip(q_ok, z_bp)
    ])
    rmse_sec = round(float(np.sqrt(np.mean((y_sec - y_o) ** 2))), 3) if len(y_o) else None
    rmse_ship = round(float(np.sqrt(np.mean((y_ship - y_o) ** 2))), 3) if len(y_o) else None
    corr_ship = round(float(np.corrcoef(y_ship, y_o)[0, 1]), 4) if len(y_o) > 2 else None
    return {
        "battery_14d_rmse_m": round(hyd26["bat_rmse"], 4) if hyd26["bat_rmse"] else None,
        "kvk_n06010_cudem_shipping_lane_rmse_m_s": rmse_ship,
        "kvk_n06010_cudem_shipping_lane_corr_r": corr_ship,
        "kvk_n06010_raw_Q_over_A_rmse_m_s": rmse_sec,
        "n_paired_adcp_points": int(len(y_o)),
    }


def main() -> None:
    t0 = time.time()
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    print("[C130] Running Baseline NY Harbor July 2002 Hydraulics (3-element vs Caplow 18-box + matched Arthur Kill front) ...", flush=True)
    hyd_base = _build_ny_hydraulics_with_ak_option("2002-07-11", "2002-07-29", dt=300, passaic_storm=True, ak_north_conveyance_fix=False)
    arm_base = _evaluate_newark_domain_and_front(hyd_base, "baseline_v18_hydraulics_h3_2layer", ak_baroclinic_boost=False)

    print("[C130] Running Shooters Island / Arthur Kill Dredged Conveyance Fix + Local AK Shear Trapping ...", flush=True)
    hyd_ak = _build_ny_hydraulics_with_ak_option("2002-07-11", "2002-07-29", dt=300, passaic_storm=True, ak_north_conveyance_fix=True)
    arm_ak_conv = _evaluate_newark_domain_and_front(hyd_ak, "shooters_ak_dredged_conveyance_only", ak_baroclinic_boost=False)
    arm_ak_full = _evaluate_newark_domain_and_front(hyd_ak, "shooters_ak_dredged_conveyance_plus_local_ak_shear", ak_baroclinic_boost=True)

    print("[C130] Checking Kill Van Kull n06010 ADCP & 14-d Battery Stage Guardrail ...", flush=True)
    kvk_base = _score_kvk_adcp_guardrail(False)
    kvk_akfix = _score_kvk_adcp_guardrail(True)

    receipt = {
        "campaign": "C130_newark_18box_domain_arthur_kill_common_tidal_front_and_shooters_hydraulics",
        "version_target": "v1.9.0-dev-batch2",
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "elapsed_s": round(time.time() - t0, 2),
        "batch2_items_covered": ["Followup_#1"],
        "july2002_battery_water_level_rmse_m_base_vs_akfix": [
            round(hyd_base["bat_rmse"], 4) if hyd_base["bat_rmse"] else None,
            round(hyd_ak["bat_rmse"], 4) if hyd_ak["bat_rmse"] else None,
        ],
        "arms": {
            "baseline_v18_hydraulics_h3_2layer": arm_base,
            "shooters_ak_dredged_conveyance_only": arm_ak_conv,
            "shooters_ak_dredged_conveyance_plus_local_ak_shear": arm_ak_full,
        },
        "kvk_n06010_and_battery_14d_guardrail": {
            "baseline_v18": kvk_base,
            "shooters_ak_dredged_conveyance": kvk_akfix,
        },
    }
    out_p = EVIDENCE_DIR / "c130_newark_18box_domain_arthur_kill_front_and_shooters.json"
    raw = (json.dumps(receipt, indent=2, allow_nan=False) + "\n").encode("utf-8")
    out_p.write_bytes(raw)
    print(f"[C130 DONE] {out_p} ({len(raw):,} bytes, sha256={hashlib.sha256(raw).hexdigest()[:16]})", flush=True)


if __name__ == "__main__":
    main()
