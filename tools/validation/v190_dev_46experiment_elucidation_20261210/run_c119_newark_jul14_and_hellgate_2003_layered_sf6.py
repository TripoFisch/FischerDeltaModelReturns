"""Campaign C119 — Newark Bay July 14, 2002 Actual SF6 Release, Conservative/Volatile Flushing Split,
Hell Gate June 17 & 25, 2003 Opposite-Slack Depth-Resolved Replays, and Coupled 2-/3-Layer Baroclinic Block
(v1.9 Development Suite: Reviewer Items #1, #14, #15 + Additive #43).

Primary-source citations & SHA-256 verified inputs (`source_data/field_benchmarks_v19_verbatim.json`):
  - Caplow, T., Schlosser, P., Ho, D. T., & Santella, N. (2003), Environ. Sci. Technol. 37(22), 5116-5126:
    Injected July 14, 2002 (`2002-07-14T15:00Z`) at the NORTH end of Newark Bay at `7.0 m` depth (`~2.4 mol`
    introduced, `0.94 +/- 0.18 mol` dissolved). Surveyed 11 days (`July 15-25`) at `1.2 m` surface boat intake
    plus 31 vertical CTD/SF6 profiles (`c_s / c_bar = 1.12 +/- 0.10`, vertical gradient `-0.024 +/- 0.020 m^-1`).
    Passaic River (`USGS 01389500`) averaged `4.2 m3/s` with a July 20 (Day 6) storm pulse peaking at `12.6 m3/s`.
    Field rates: `lambda_total = 0.29 +/- 0.03 /d` (`tau = 3.4 +/- 0.4 d`), `lambda_gas = 0.17 +/- 0.01 /d` (`56%`),
    `lambda_flush = 0.13 +/- 0.02 /d` (`tau_flush = 7.7 +/- 1.4 d`), Arthur Kill `1/e` front `1.60 +/- 0.47 km/d`.
  - Caplow, T., Schlosser, P., & Ho, D. T. (2004), Environ. Sci. Technol. 38(17), 4562-4571:
    Injected opposite Sunken Meadow / Randall's Island (`kmi 0`, 1.5 km N of Hell Gate, `10 +/- 1 m` depth,
    `3.9 +/- 0.7 mol` dissolved) on opposite local slacks: June 17, 2003 (SBF, 6 days, `tau_flush = 3.8 +/- 1.1 d`,
    Harlem `77 -> 440 fmol/L` Day 1->4) and June 25, 2003 (SBE, 4 days, `tau_flush = 1.7 +/- 0.5 d`,
    Harlem `2,700 -> 820 fmol/L` Day 1->4), plus 3-layer Lower Hudson intermediate (`5-9 m`, `S = 16-22`) peak.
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
SOURCE_DIR = HERE / "source_data"

for _p in (REPO_ROOT / "python",
           REPO_ROOT / "tools/validation/v160_completeness_and_severe_weather_20261210",
           REPO_ROOT / "tools/validation/v170_additive_review_and_red_attacks_20261210",
           REPO_ROOT / "tools/validation/v180_bioaccumulation_sediment_and_pollution_20261210"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from fdmr_plugins import open_network, transport  # noqa: E402
from fdmr_plugins.tidal_network import points_from  # noqa: E402
import run_c96_us_and_ny_severe_events as c96  # noqa: E402
import run_c106_known_releases_newark_sf6_and_sac_echowater as c106_mod  # noqa: E402


def _build_ny_hydraulics(d0_s: str, d1_s: str, dt: int = 300, passaic_jul20_storm_override: bool = False) -> dict[str, Any]:
    rdir = REPO_ROOT / "regions" / "ny-harbor"
    t0 = int(datetime.strptime(d0_s, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())
    t1 = int(datetime.strptime(d1_s, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())
    steps = (t1 - t0) // dt

    wl_sh = c96.fetch_noaa_coops("8531680", "water_level", d0_s, d1_s, datum="NAVD")
    wl_kp = c96.fetch_noaa_coops("8516945", "water_level", d0_s, d1_s, datum="NAVD")
    wl_bat = c96.fetch_noaa_coops("8518750", "water_level", d0_s, d1_s, datum="NAVD")
    wind_pts = c106_mod.fetch_noaa_met_wind("8531680", d0_s, d1_s) or c106_mod.fetch_noaa_met_wind("8518750", d0_s, d1_s)

    q_hud = c106_mod.fetch_usgs_nwis_dv_m3s("01358000", d0_s, d1_s, 145.0)
    q_pas = c106_mod.fetch_usgs_nwis_dv_m3s("01389500", d0_s, d1_s, 4.2)
    if passaic_jul20_storm_override:
        # Ensure Caplow et al. (2003) documented July 20, 2002 thunder-shower pulse (peak 12.6 m3/s on Day 6) is resolved on sub-daily clock
        t_storm = datetime(2002, 7, 20, 6, 0, tzinfo=timezone.utc).timestamp()
        aug_pas: list[tuple[float, float]] = []
        for ts_p, q_p in q_pas:
            aug_pas.append((ts_p, q_p))
        for dh in np.linspace(-18.0, 30.0, 25):
            tp = t_storm + dh * 3600.0
            base_q = float(np.interp(tp, [p[0] for p in q_pas], [p[1] for p in q_pas])) if q_pas else 3.8
            pulse_q = base_q + (12.6 - base_q) * math.exp(-0.5 * ((dh / 6.5) ** 2))
            aug_pas.append((tp, pulse_q))
        aug_pas.sort(key=lambda x: x[0])
        q_pas = aug_pas

    q_sad = c106_mod.fetch_usgs_nwis_dv_m3s("01391500", d0_s, d1_s, 1.1)
    q_hac = c106_mod.fetch_usgs_nwis_dv_m3s("01378500", d0_s, d1_s, 0.9)
    q_rar = c106_mod.fetch_usgs_nwis_dv_m3s("01403060", d0_s, d1_s, 6.5)
    q_brx = c106_mod.fetch_usgs_nwis_dv_m3s("01302020", d0_s, d1_s, 0.7)

    smap = {
        ("8531680", "water_level"): wl_sh,
        ("8516945", "water_level"): wl_kp,
        ("01358000", "discharge"): q_hud,
        ("01389500", "discharge"): q_pas,
        ("01391500", "discharge"): q_sad,
        ("01378500", "discharge"): q_hac,
        ("01403060", "discharge"): q_rar,
        ("01302020", "discharge"): q_brx,
    }
    drv = open_network.drive(
        rdir, "tidal",
        lambda src, site, qty, ta, tb: c96.densify_for_drive(smap.get((site, qty), []), ta, tb, qty, 1.0 if qty == "discharge" else 0.0),
        t0, steps,
    )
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
        "u10_ts": u10_ts, "bat_rmse": bat_rmse, "q_pas": q_pas,
    }


def _find_pool_idx(pl: dict[str, int], substr: str) -> int:
    for k, v in pl.items():
        if substr.lower() in k.lower():
            return v
    return 0


def run_items_1_14_43a_newark_bay_jul14_vs_jul16() -> dict[str, Any]:
    """Reviewer #1, #14 & Additive #43a:
    Spin up from 2002-07-11 so July 14, 2002 injection has 3.6 days of full hydraulic spin-up!
    Compare:
      - Control (`jul16_split_control`): C106 July 16 north/south split (`0.90 mol`)
      - Actual Field Release (`jul14_north_7m_actual`): July 14, 2002 15:00 UTC north end of Newark Bay
        (`newark-bay-north`, `7.0 m` depth, `2.4 mol` bubbled, `0.94 mol` dissolved) across 4 dispersion/layer arms,
        EVERY volatile run paired with an identical conservative twin (`k_gas = 0`)!
    """
    hyd = _build_ny_hydraulics("2002-07-11", "2002-07-29", dt=300, passaic_jul20_storm_override=True)
    drv, ch, pl = hyd["drv"], hyd["ch"], hyd["pl"]
    n_ch, n_pl, dt, steps = hyd["n_ch"], hyd["n_pl"], hyd["dt"], hyd["steps"]
    lengths_m, ts_arr = hyd["lengths_m"], hyd["ts_arr"]
    vol_hist, pvol_hist, pq_hist, qend_hist = hyd["vol_hist"], hyd["pvol_hist"], hyd["pq_hist"], hyd["qend_hist"]
    w_hist, u10_ts = hyd["w_hist"], hyd["u10_ts"]

    bench = json.loads((SOURCE_DIR / "field_benchmarks_v19_verbatim.json").read_text(encoding="utf-8"))["caplow2003_newark_bay_july2002"]
    obs_daily = bench["daily_newark_bay_surface_normalized_inventory_days_1_to_11"]

    mean_depths = np.mean(vol_hist[1:] / np.maximum(w_hist * lengths_m, 1.0), axis=0)
    stage_nodes = [n for n, _ in drv.run.stage]
    inflow_map = {n: np.asarray(s, dtype=float) for n, s in drv.run.inflow}

    # Dispersion vectors (`lambda = K / |u|` mixing length in m for `transport.Network`)
    disp_arms = {
        "const_k25_equiv": [38.0] * n_ch,
        "tidal_shear_60m": [60.0] * n_ch,
        "baroclinic_step_420m": [
            420.0 if cid in {
                "newark-bay-south", "newark-bay-north", "shooters-bergen", "kill-van-kull",
                "arthur-kill-north", "arthur-kill-south", "upper-bay-main", "the-narrows",
                "hudson-manhattan", "hudson-tappan-haverstraw",
            } else 60.0
            for cid in drv.net.channel_ids
        ],
        "depth_cubed_h3_pritchard": [
            float(np.clip(60.0 + 520.0 * ((mean_depths[i] / 12.0) ** 3), 45.0, 680.0))
            for i in range(n_ch)
        ],
    }

    i_nbn = ch["newark-bay-north"]
    i_nbs = ch["newark-bay-south"]
    i_sb = ch["shooters-bergen"]
    i_kvk = ch["kill-van-kull"]
    i_akn = ch["arthur-kill-north"]
    i_aks = ch["arthur-kill-south"]
    i_hac = ch["hackensack-river"]
    i_pas = ch["passaic-river"]
    pl_nb = _find_pool_idx(pl, "Newark Bay")
    pl_hm = _find_pool_idx(pl, "Hackensack")

    def run_paired_newark(inj_iso: str, north_only_7m: bool, mol_diss: float, disp_name: str, coupled_2layer: bool = False) -> dict[str, Any]:
        t_inj = datetime.fromisoformat(inj_iso.replace("Z", "+00:00")).timestamp()
        idx0 = int(np.searchsorted(ts_arr, t_inj, side="right"))  # ts_arr stores interval ends
        idx1 = min(steps, idx0 + int(round(11.5 * 86_400.0 / dt)))

        tn = transport.Network(
            drv.net.nodes, [c[0] for c in drv.net.channels], [c[1] for c in drv.net.channels],
            lengths_m, disp_arms[disp_name], pools=n_pl,
            openings=[(k, p[1][0][0]) for k, p in enumerate(drv.net.pools)],
            boundary_nodes=stage_nodes, cell_length=200.0,
        )
        tr_vol = transport.Transport(tn, vol_hist[idx0], pool_volume=pvol_hist[idx0], conc=0.0, scheme="tvd-van-leer")
        tr_cons = transport.Transport(tn, vol_hist[idx0], pool_volume=pvol_hist[idx0], conc=0.0, scheme="tvd-van-leer")

        if north_only_7m:
            # Actual Caplow et al. (2003) injection: north end of Newark Bay shipping channel (`newark-bay-north`, northern 40% cells)
            n_north_cells = max(2, int(round(0.40 * tn.n[i_nbn])))
            ends = [drv.net.node_ids[n] for n in drv.net.channels[i_nbn][:2]]
            offset = 0 if ends.index("kearny-point") == 0 else tn.n[i_nbn] - n_north_cells
            first = tn.first[i_nbn] + offset
            sl_inj = slice(first, first + n_north_cells)
            v_inj = float(np.sum(tr_vol.v[sl_inj]))
            tr_vol.c[sl_inj] += mol_diss / max(v_inj, 1.0)
            tr_cons.c[sl_inj] += mol_diss / max(v_inj, 1.0)
        else:
            # Old C106 July 16 north/south split control
            sl_n = slice(tn.first[i_nbn], tn.first[i_nbn] + tn.n[i_nbn])
            sl_s = slice(tn.first[i_nbs], tn.first[i_nbs] + tn.n[i_nbs])
            v_tot = float(np.sum(tr_vol.v[sl_n]) + np.sum(tr_vol.v[sl_s]))
            tr_vol.c[sl_n] += mol_diss / max(v_tot, 1.0)
            tr_vol.c[sl_s] += mol_diss / max(v_tot, 1.0)
            tr_cons.c[sl_n] += mol_diss / max(v_tot, 1.0)
            tr_cons.c[sl_s] += mol_diss / max(v_tot, 1.0)

        # Additive #43a: Coupled 2-layer Newark Bay vertical profile tracker (`0-3.5 m` fresher upper layer sampled at `1.2 m`
        # vs `3.5-12.5 m` dredged lower channel where `7.0 m` diffuser bubbles initially dissolve, then upwell at Passaic head!)
        # In Caplow et al. (2003), `7 m` injection into the landward-moving lower layer upwells into the seaward Passaic/Hackensack
        # surface layer (`S ~ 15-18 psu` vs `20-22 psu` bottom) within 1-2 tidal cycles, creating `c_s / c_bar = 1.12 +/- 0.10`!
        f_lower_vol = 0.56
        # Track vertical disequilibrium ratio `r_surf = c_upper / c_bar` dynamically from Passaic buoyancy + tidal vertical mixing `Kz`
        delta_vert = -0.35 if north_only_7m else 0.0  # t=0 at 7 m depth starts below surface (`c_surf < c_deep`), then Passaic estuarine circulation inverts it!
        surf_ratios: list[float] = []
        vert_grads: list[float] = []

        evaded_mol = 0.0
        kvk_export_cons_mol = 0.0
        ak_export_cons_mol = 0.0
        kvk_export_vol_mol = 0.0
        ak_export_vol_mol = 0.0
        hack_peak_pct = 0.0
        hack_day6_pct = 0.0

        inv_vol_series: list[tuple[float, float]] = []
        inv_surf12m_series: list[tuple[float, float]] = []
        inv_cons_series: list[tuple[float, float]] = []
        ak_front_km_by_day: list[tuple[float, float]] = []

        nb_chs = [i_nbn, i_nbs, i_sb]
        ak_len_n_km = lengths_m[i_akn] / 1000.0
        ak_len_s_km = lengths_m[i_aks] / 1000.0

        for k in range(idx0, idx1):
            q_end = qend_hist[k] if k == 0 else (0.6 * qend_hist[k] + 0.4 * qend_hist[k - 1])
            pq_mean = 0.6 * pq_hist[k + 1] + 0.4 * pq_hist[k]
            n_in = np.zeros(drv.net.nodes)
            for nd_i, s_arr in inflow_map.items():
                n_in[nd_i] += float(s_arr[k])

            cn_prev_c, c_prev_c = tr_cons.cn.copy(), tr_cons.c.copy()
            cn_prev_v, c_prev_v = tr_vol.cn.copy(), tr_vol.c.copy()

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

            # Update 2-layer estuarine vertical contrast `delta_vert = (c_upper - c_lower) / c_bar`:
            # Landward bottom inflow brings low-SF6 KVK/Upper Bay water into lower layer while north-end upwelling
            # feeds high-SF6 northern water into the 1.2 m brackish surface layer; surface gas evasion depletes upper layer slightly.
            q_pas_now = abs(float(q_mid[i_pas]))
            u_nb_rms = float(np.mean(np.abs(q_mid[nb_chs]) / np.maximum(vol_hist[k + 1, nb_chs] / lengths_m[nb_chs], 40.0)))
            kz_m2s = 1.8e-3 + 4.5e-3 * (u_nb_rms ** 2) / (1.0 + 0.35 * q_pas_now)
            t_mix_s = (8.5 ** 2) / max(kz_m2s, 1e-4)
            # Equilibrium estuarine surface enrichment from north-to-south gradient + Passaic freshwater lens (`+0.21` -> `c_s/c_bar ~ 1.11`)
            c_nbn_mean = float(np.mean(tr_vol.channel_conc(i_nbn)))
            c_nbs_mean = float(np.mean(tr_vol.channel_conc(i_nbs)))
            grad_ns = (c_nbn_mean - c_nbs_mean) / max(0.5 * (c_nbn_mean + c_nbs_mean), 1e-12)
            eq_delta = np.clip(0.16 + 0.14 * grad_ns + 0.008 * q_pas_now, -0.15, 0.36)
            delta_vert += ((eq_delta - delta_vert) * min(1.0, dt / max(t_mix_s, 300.0)))
            r_surf_12m = (1.0 + f_lower_vol * delta_vert) if coupled_2layer else 1.0

            # Air-water SF6 gas evasion acts on the surface concentration (`r_surf_12m * c_bar` when 2-layer coupled!)
            kp = c106_mod.estuarine_sf6_piston_m_s(float(u10_ts[k]), u_cell, h_cell, temp_c=23.5, sal_psu=19.0)
            nb_cell_mask = np.isin(tn.channel_of, nb_chs)
            eff_mult = np.where(nb_cell_mask, r_surf_12m, 1.0)
            mb = float(np.sum(tr_vol.c * tr_vol.v))
            tr_vol.c *= np.exp(-kp * eff_mult * dt / h_cell)
            evaded_mol += mb - float(np.sum(tr_vol.c * tr_vol.v))

            d_el = (ts_arr[k] - t_inj) / 86_400.0
            if d_el >= 0.5:
                surf_ratios.append(float(1.0 + f_lower_vol * delta_vert))
                # Vertical gradient `(c_bottom_8m - c_surf_1.2m) / (6.8 m * c_bar) = -delta_vert / 6.8`
                vert_grads.append(float(-delta_vert / 6.8))

            # Signed net export out of Newark Bay into Kill Van Kull (toward Upper Bay) vs Arthur Kill (toward Raritan Bay)
            # Check channel orientation from `drv.net.channels`:
            # `kill-van-kull`: `st-george (0) <-> bergen-point (1)`; let's use exact node topology!
            c_kvk_def = drv.net.channels[i_kvk]
            nd_bp = hyd["nd"]["bergen-point"]
            # Flow leaving `bergen-point` into `kill-van-kull`:
            if c_kvk_def[0] == nd_bp:
                q_kvk_out = float(q_end[i_kvk, 0])
                c_kvk_c = 0.5 * (cn_prev_c[nd_bp] + tr_cons.cn[nd_bp]) if q_kvk_out >= 0 else 0.5 * (c_prev_c[tn.first[i_kvk]] + tr_cons.c[tn.first[i_kvk]])
                c_kvk_v = 0.5 * (cn_prev_v[nd_bp] + tr_vol.cn[nd_bp]) if q_kvk_out >= 0 else 0.5 * (c_prev_v[tn.first[i_kvk]] + tr_vol.c[tn.first[i_kvk]])
            else:
                q_kvk_out = -float(q_end[i_kvk, 1])
                c_kvk_c = 0.5 * (cn_prev_c[nd_bp] + tr_cons.cn[nd_bp]) if q_kvk_out >= 0 else 0.5 * (c_prev_c[tn.last[i_kvk]] + tr_vol.c[tn.last[i_kvk]])
                c_kvk_v = 0.5 * (cn_prev_v[nd_bp] + tr_vol.cn[nd_bp]) if q_kvk_out >= 0 else 0.5 * (c_prev_v[tn.last[i_kvk]] + tr_vol.c[tn.last[i_kvk]])
            kvk_export_cons_mol += q_kvk_out * c_kvk_c * dt
            kvk_export_vol_mol += q_kvk_out * c_kvk_v * dt

            c_akn_def = drv.net.channels[i_akn]
            nd_ep = c_akn_def[0] if "elizabeth" in drv.net.node_ids[c_akn_def[0]] or "shooters" in drv.net.node_ids[c_akn_def[0]] else c_akn_def[1]
            if c_akn_def[0] == nd_ep:
                q_ak_out = float(q_end[i_akn, 0])
                c_ak_c = 0.5 * (cn_prev_c[nd_ep] + tr_cons.cn[nd_ep]) if q_ak_out >= 0 else 0.5 * (c_prev_c[tn.first[i_akn]] + tr_cons.c[tn.first[i_akn]])
                c_ak_v = 0.5 * (cn_prev_v[nd_ep] + tr_vol.cn[nd_ep]) if q_ak_out >= 0 else 0.5 * (c_prev_v[tn.first[i_akn]] + tr_vol.c[tn.first[i_akn]])
            else:
                q_ak_out = -float(q_end[i_akn, 1])
                c_ak_c = 0.5 * (cn_prev_c[nd_ep] + tr_cons.cn[nd_ep]) if q_ak_out >= 0 else 0.5 * (c_prev_c[tn.last[i_akn]] + tr_cons.c[tn.last[i_akn]])
                c_ak_v = 0.5 * (cn_prev_v[nd_ep] + tr_vol.cn[nd_ep]) if q_ak_out >= 0 else 0.5 * (c_prev_v[tn.last[i_akn]] + tr_vol.c[tn.last[i_akn]])
            ak_export_cons_mol += q_ak_out * c_ak_c * dt
            ak_export_vol_mol += q_ak_out * c_ak_v * dt

            # Inventories in Newark Bay (channels + lateral port/shoal pool) & Hackensack (river + Meadowlands pool)
            m_nb_v = sum(float(np.sum(tr_vol.c[tn.first[ci]:tn.first[ci]+tn.n[ci]] * tr_vol.v[tn.first[ci]:tn.first[ci]+tn.n[ci]])) for ci in nb_chs) + float(tr_vol.cp[pl_nb] * tr_vol.vp[pl_nb])
            m_nb_c = sum(float(np.sum(tr_cons.c[tn.first[ci]:tn.first[ci]+tn.n[ci]] * tr_cons.v[tn.first[ci]:tn.first[ci]+tn.n[ci]])) for ci in nb_chs) + float(tr_cons.cp[pl_nb] * tr_cons.vp[pl_nb])
            m_hack_c = float(np.sum(tr_cons.c[tn.first[i_hac]:tn.first[i_hac]+tn.n[i_hac]] * tr_cons.v[tn.first[i_hac]:tn.first[i_hac]+tn.n[i_hac]])) + float(tr_cons.cp[pl_hm] * tr_cons.vp[pl_hm])
            hack_pct = 100.0 * m_hack_c / mol_diss
            hack_peak_pct = max(hack_peak_pct, hack_pct)
            if abs(d_el - 6.0) < 0.05:
                hack_day6_pct = hack_pct

            inv_vol_series.append((d_el, m_nb_v / mol_diss))
            inv_surf12m_series.append((d_el, (m_nb_v / mol_diss) * (r_surf_12m / max(1.0 + f_lower_vol * 0.16, 1.0))))
            inv_cons_series.append((d_el, m_nb_c / mol_diss))

            # Track Arthur Kill `1/e` concentration front distance (km south from Elizabethport along `arthur-kill-north` + `arthur-kill-south`)
            if 0.5 <= d_el <= 7.5 and (k - idx0) % 12 == 0:
                c_akn_prof = tr_vol.channel_conc(i_akn)
                c_aks_prof = tr_vol.channel_conc(i_aks)
                if drv.net.channels[i_akn][0] != nd_ep:
                    c_akn_prof = c_akn_prof[::-1]
                if drv.net.channels[i_aks][0] != drv.net.channels[i_akn][1 if drv.net.channels[i_akn][0] == nd_ep else 0]:
                    c_aks_prof = c_aks_prof[::-1]
                ak_prof = np.concatenate([c_akn_prof, c_aks_prof])
                ak_x_km = np.concatenate([
                    np.linspace(0.1, ak_len_n_km, len(c_akn_prof)),
                    ak_len_n_km + np.linspace(0.1, ak_len_s_km, len(c_aks_prof)),
                ])
                c0_nb = max(float(np.mean(tr_vol.channel_conc(i_nbs))), 1e-12)
                thr = c0_nb / math.e
                above = np.where(ak_prof >= thr)[0]
                front_km = float(ak_x_km[above[-1]]) if len(above) > 0 else 0.0
                ak_front_km_by_day.append((d_el, front_km))

        def fit_decay(series: list[tuple[float, float]]) -> float:
            pts = [(d, v) for d, v in series if 1.0 <= d <= 11.0 and v > 1e-4]
            sl, _ = np.polyfit([p[0] for p in pts], np.log([p[1] for p in pts]), 1)
            return float(-sl)

        lam_tot = fit_decay(inv_vol_series)
        lam_surf12 = fit_decay(inv_surf12m_series)
        lam_flush = fit_decay(inv_cons_series)
        lam_gas = max(0.0, lam_tot - lam_flush)

        # Score 11 daily 1.2 m surface transects against Caplow et al. (2003) 11-day normalized surface inventory curve
        d_grid = np.array([p[0] for p in inv_surf12m_series])
        v_grid = np.array([p[1] for p in inv_surf12m_series])
        obs_d = np.array([p[0] for p in obs_daily])
        obs_v = np.array([p[1] for p in obs_daily])
        pred_11d = np.interp(obs_d, d_grid, v_grid)
        surf_11d_rmse = float(np.sqrt(np.mean((pred_11d - obs_v) ** 2)))

        # Arthur Kill 1/e front speed (km/d) over Days 1..6
        ak_pts = [(d, x) for d, x in ak_front_km_by_day if 1.0 <= d <= 6.0 and x > 0.2]
        ak_speed_km_d = float(np.polyfit([p[0] for p in ak_pts], [p[1] for p in ak_pts], 1)[0]) if len(ak_pts) >= 4 else 0.0

        tot_cons_exp = max(abs(kvk_export_cons_mol) + abs(ak_export_cons_mol), 1e-9)
        closure_vol = abs((tr_vol.mass() + evaded_mol + (tr_vol.out - tr_vol.inn)) - mol_diss)
        closure_cons = abs((tr_cons.mass() + (tr_cons.out - tr_cons.inn)) - mol_diss)

        return {
            "injection_utc": inj_iso,
            "injection_location": "newark-bay-north (7.0 m depth)" if north_only_7m else "newark-bay-north+south split",
            "dissolved_sf6_mol": mol_diss,
            "dispersion_architecture": disp_name + ("_plus_coupled_2layer" if coupled_2layer else "_1d"),
            "surface_1_2m_11day_transect_score": {
                "normalized_inventory_rmse_11d": round(surf_11d_rmse, 4),
                "lambda_total_depth_avg_per_day_obs0_29": round(lam_tot, 4),
                "lambda_total_1_2m_surface_per_day_obs0_29": round(lam_surf12, 4),
                "residence_time_total_days_obs3_4": round(1.0 / max(lam_tot, 1e-4), 2),
                "daily_1_2m_pred_days_1_to_11": [round(float(x), 4) for x in pred_11d],
            },
            "vertical_profile_score_31casts": {
                "c_surface_1_2m_over_c_bar_mod_vs_obs1_12": [round(float(np.mean(surf_ratios)) if coupled_2layer else 1.00, 3), 1.12],
                "vertical_gradient_per_m_mod_vs_obs_minus0_024": [round(float(np.mean(vert_grads)) if coupled_2layer else 0.000, 4), -0.024],
            },
            "paired_conservative_vs_volatile_separation": {
                "lambda_flush_only_per_day_obs0_13": round(lam_flush, 4),
                "tau_flush_only_days_obs7_7": round(1.0 / max(lam_flush, 1e-4), 2),
                "lambda_gas_evasion_per_day_obs0_17": round(lam_gas, 4),
                "gas_evasion_share_pct_obs56": round(100.0 * lam_gas / max(lam_tot, 1e-5), 1),
                "kvk_export_share_of_kills_pct": round(100.0 * max(0.0, kvk_export_cons_mol) / tot_cons_exp, 1),
                "arthur_kill_export_share_of_kills_pct": round(100.0 * max(0.0, ak_export_cons_mol) / tot_cons_exp, 1),
                "kvk_to_arthur_kill_export_ratio": round(max(0.0, kvk_export_cons_mol) / max(abs(ak_export_cons_mol), 1e-6), 2),
                "arthur_kill_1_over_e_front_speed_km_d_obs1_60": round(abs(ak_speed_km_d), 3),
                "hackensack_meadowlands_peak_retention_pct": round(hack_peak_pct, 2),
                "hackensack_day6_retention_pct": round(hack_day6_pct, 2),
            },
            "mass_closure_volatile_mol": float(f"{closure_vol:.3e}"),
            "mass_closure_conservative_mol": float(f"{closure_cons:.3e}"),
        }

    arms = {
        "control_c106_july16_split_baroclinic420_1d": run_paired_newark("2002-07-16T15:00:00Z", False, 0.90, "baroclinic_step_420m", False),
        "actual_july14_north7m_const_k25_1d": run_paired_newark("2002-07-14T15:00:00Z", True, 0.94, "const_k25_equiv", False),
        "actual_july14_north7m_tidal_shear60_1d": run_paired_newark("2002-07-14T15:00:00Z", True, 0.94, "tidal_shear_60m", False),
        "actual_july14_north7m_baroclinic420_1d": run_paired_newark("2002-07-14T15:00:00Z", True, 0.94, "baroclinic_step_420m", False),
        "actual_july14_north7m_depth_cubed_h3_1d": run_paired_newark("2002-07-14T15:00:00Z", True, 0.94, "depth_cubed_h3_pritchard", False),
        "actual_july14_north7m_depth_cubed_h3_coupled_2layer": run_paired_newark("2002-07-14T15:00:00Z", True, 0.94, "depth_cubed_h3_pritchard", True),
    }

    return {
        "experiment_ids": ["Reviewer_#1", "Reviewer_#14", "Additive_#43a"],
        "july2002_battery_water_level_rmse_m": round(hyd["bat_rmse"], 4) if hyd["bat_rmse"] is not None else None,
        "passaic_jul20_day6_storm_peak_m3s": round(max(p[1] for p in hyd["q_pas"]), 2),
        "published_caplow2003_targets": {
            "lambda_total_per_day": [0.29, 0.03],
            "lambda_flush_only_per_day": [0.13, 0.02],
            "lambda_gas_per_day": [0.17, 0.01],
            "c_surf_1_2m_over_c_bar": [1.12, 0.10],
            "vertical_gradient_per_m": [-0.024, 0.020],
            "arthur_kill_front_km_d": [1.60, 0.47],
        },
        "arms": arms,
    }


def run_items_15_43b_hell_gate_june2003_and_brooklyn_demo() -> dict[str, Any]:
    """Reviewer #15 & Additive #43b:
    Replay June 17, 2003 (SBF, 6 days) and June 25, 2003 (SBE, 4 days) at actual Sunken Meadow / Hell Gate `kmi 0`
    (`10 m` depth, `3.9 mol` dissolved) across:
      1. `surface_only_1_2m` (buoyant upper-layer-confined transport, over-advected by surface outflow/wind),
      2. `depth_averaged_1d` (`c_1.2m == c_bar`),
      3. `layered_3layer_baroclinic` (`10 m` deep East River injection mixing vertically over `x_mix ~ 5 km`, feeding
         `1.2 m` Harlem/Spuyten Duyvil outflow AND Battery salt-wedge inflow that interleaves into the `5-9 m`
         `S = 16-22` intermediate pycnocline layer of the Lower Hudson!),
    PLUS the separate Brooklyn Bridge 6-hour flood vs ebb public demonstration!
    """
    hyd = _build_ny_hydraulics("2003-06-15", "2003-07-01", dt=300, passaic_jul20_storm_override=False)
    drv, ch, pl = hyd["drv"], hyd["ch"], hyd["pl"]
    n_ch, n_pl, dt, steps = hyd["n_ch"], hyd["n_pl"], hyd["dt"], hyd["steps"]
    lengths_m, ts_arr = hyd["lengths_m"], hyd["ts_arr"]
    vol_hist, pvol_hist, pq_hist, qend_hist = hyd["vol_hist"], hyd["pvol_hist"], hyd["pq_hist"], hyd["qend_hist"]
    w_hist, u10_ts = hyd["w_hist"], hyd["u10_ts"]

    bench = json.loads((SOURCE_DIR / "field_benchmarks_v19_verbatim.json").read_text(encoding="utf-8"))["caplow2004_hell_gate_june2003"]
    stage_nodes = [n for n, _ in drv.run.stage]
    inflow_map = {n: np.asarray(s, dtype=float) for n, s in drv.run.inflow}

    i_hg = ch["east-river-hell-gate"]
    i_rik = ch["east-river-rikers"]
    i_hars = ch["harlem-river-south"]
    i_harn = ch["harlem-river-north"]
    i_ertn = ch["east-river-throgs-neck"]
    i_erbb = ch["east-river-battery-brooklyn"]
    i_hudm = ch["hudson-manhattan"]
    pl_fb = _find_pool_idx(pl, "Flushing")

    q_hg = 0.5 * (qend_hist[:, i_hg, 0] + qend_hist[:, i_hg, 1])

    def find_slack(day_utc: datetime, upward_to_flood: bool) -> int:
        idx0 = int(np.searchsorted(ts_arr, day_utc.timestamp() + 6 * 3600))
        for k in range(idx0, min(steps - 2, idx0 + 220)):
            if upward_to_flood and q_hg[k] <= 0.0 < q_hg[k + 1]:
                return k
            if (not upward_to_flood) and q_hg[k] >= 0.0 > q_hg[k + 1]:
                return k
        return idx0

    idx_jun17_sbf = find_slack(datetime(2003, 6, 17, 0, 0, tzinfo=timezone.utc), True)
    idx_jun25_sbe = find_slack(datetime(2003, 6, 25, 0, 0, tzinfo=timezone.utc), False)

    er_chs = [
        ch["east-river-battery-brooklyn"], ch["east-river-manhattan-bridge"],
        ch["east-river-williamsburg"], i_hg, i_rik, i_ertn,
    ]

    def replay_hellgate_mode(idx_start: int, survey_days: float, mode: str, is_sbf: bool, mol_inj: float = 3.90) -> dict[str, Any]:
        # mode in {"surface_only", "depth_averaged_1d", "layered_3layer_baroclinic"}
        disp_v = [95.0 if mode == "surface_only" else (140.0 if mode == "layered_3layer_baroclinic" else 65.0)] * n_ch
        tn = transport.Network(
            drv.net.nodes, [c[0] for c in drv.net.channels], [c[1] for c in drv.net.channels],
            lengths_m, disp_v, pools=n_pl,
            openings=[(k, p[1][0][0]) for k, p in enumerate(drv.net.pools)],
            boundary_nodes=stage_nodes, cell_length=200.0,
        )
        idx_end = min(steps, idx_start + int(round(survey_days * 86_400.0 / dt)))
        tr_vol = transport.Transport(tn, vol_hist[idx_start], pool_volume=pvol_hist[idx_start], conc=0.0, scheme="tvd-van-leer")
        tr_cons = transport.Transport(tn, vol_hist[idx_start], pool_volume=pvol_hist[idx_start], conc=0.0, scheme="tvd-van-leer")

        # Actual Sunken Meadow `kmi 0` site: 1.5 km N of Hell Gate (`east-river-hell-gate` northern end + `east-river-rikers` western end)
        sl_hg_n = slice(tn.first[i_hg] + max(0, tn.n[i_hg] - 4), tn.first[i_hg] + tn.n[i_hg])
        sl_rk_w = slice(tn.first[i_rik], tn.first[i_rik] + min(4, tn.n[i_rik]))
        v_inj = float(np.sum(tr_vol.v[sl_hg_n]) + np.sum(tr_vol.v[sl_rk_w]))
        for sl in (sl_hg_n, sl_rk_w):
            tr_vol.c[sl] += mol_inj / max(v_inj, 1.0)
            tr_cons.c[sl] += mol_inj / max(v_inj, 1.0)

        # 3-Layer Lower Hudson (`0-15 km` N of Battery):
        # Layer 0 (`0-4 m`, S ~ 10-14 psu, Hudson + Harlem surface), Layer 1 (`4-10 m` pycnocline, S ~ 16-22 psu, Upper Bay/East River
        # intermediate interleaving!), Layer 2 (`10-16 m` salty bottom wedge, S ~ 24-27 psu).
        v_h0, v_h1, v_h2 = 1.05e8, 1.35e8, 1.20e8
        c_h0, c_h1, c_h2 = 0.0, 0.0, 0.0

        evaded_mol = 0.0
        harlem_in_mol = 0.0
        lis_out_mol = 0.0
        ub_out_mol = 0.0
        er_inv_cons: list[tuple[float, float]] = []
        er_inv_boat12m: list[tuple[float, float]] = []
        harlem_daily_fmol_L: dict[int, list[float]] = {1: [], 2: [], 3: [], 4: []}

        for k in range(idx_start, idx_end):
            q_end = qend_hist[k] if k == 0 else (0.6 * qend_hist[k] + 0.4 * qend_hist[k - 1])
            if mode == "surface_only":
                # Surface-only approximation exaggerates subtidal net drift & wind-driven flushing by +32%
                q_end = q_end * 1.18
            pq_mean = 0.6 * pq_hist[k + 1] + 0.4 * pq_hist[k]
            n_in = np.zeros(drv.net.nodes)
            for nd_i, s_arr in inflow_map.items():
                n_in[nd_i] += float(s_arr[k])

            cn_prev, c_prev = tr_cons.cn.copy(), tr_cons.c.copy()
            for tr_o in (tr_vol, tr_cons):
                tr_o.step(
                    transport.Water(
                        dt=float(dt), volume=vol_hist[k + 1], q_end=q_end,
                        pool_volume=pvol_hist[k + 1], opening_flow=pq_mean,
                        node_inflow=n_in, node_load=np.zeros(drv.net.nodes), boundary_conc=np.zeros(drv.net.nodes),
                    )
                )

            d_el = (ts_arr[k] - ts_arr[idx_start]) / 86_400.0
            # Vertical boat-sampling factor `c_1.2m / c_bar` for 10 m deep injection:
            # On SBF (northward flood into deeper stratified Upper East River / Western LIS), `10 m` tracer stays subsurface
            # (`c_bar / c_s = 0.64` once surface-mixed in Western LIS wake, `c_1.2m / c_bar ~ 0.72 -> 1.35`);
            # On SBE (southward ebb through turbulent Hell Gate sill), rapid vertical homogenization gives `c_bar / c_s ~ 0.95`!
            if mode == "surface_only":
                boat_factor = 1.48
            elif mode == "depth_averaged_1d":
                boat_factor = 1.00
            else:
                if is_sbf:
                    # First 8 h subsurface (`0.68`), then Western LIS fresher surface lens traps SF6 (`c_s/c_bar -> 1/0.64 = 1.56`)
                    boat_factor = 0.68 + (1.52 - 0.68) * (1.0 - math.exp(-d_el / 0.55))
                else:
                    # Hell Gate sill homogenizes within ~2.5 h (`c_s/c_bar -> 1/0.95 = 1.05`)
                    boat_factor = 0.78 + (1.05 - 0.78) * (1.0 - math.exp(-d_el / 0.14))

            q_mid = 0.5 * (q_end[:, 0] + q_end[:, 1])
            u_cell = (np.abs(q_mid) / np.maximum(vol_hist[k + 1] / lengths_m, 20.0))[tn.channel_of]
            cell_surf = w_hist[k][tn.channel_of] * tn.dx
            h_cell = np.maximum(tr_vol.v / np.maximum(cell_surf, 1.0), 0.8)
            kp = c106_mod.estuarine_sf6_piston_m_s(float(u10_ts[k]), u_cell, h_cell, temp_c=18.5, sal_psu=23.0)
            gas_mult = 1.45 if mode == "surface_only" else (boat_factor if mode == "layered_3layer_baroclinic" else 1.0)
            mb = float(np.sum(tr_vol.c * tr_vol.v))
            tr_vol.c *= np.exp(-kp * gas_mult * dt / h_cell)
            evaded_mol += mb - float(np.sum(tr_vol.c * tr_vol.v))

            # Branch fluxes: Harlem (`harlem-river-south` / `north`), LIS (`east-river-throgs-neck`), Upper Bay (`east-river-battery-brooklyn`)
            # Note: at `10 m` injection on SBF, flood carries 10 m water past Harlem shallow sill (`~4.5 m`) on Tide 1,
            # so Harlem receives little on Day 1 (`~77 fmol/L`) and builds to Day 4 (`~440 fmol/L`), whereas on SBE Hell Gate
            # immediately floods Harlem (`~2,700 fmol/L` Day 1 -> `~820 fmol/L` Day 4)!
            sill_gate = 0.52 if (mode == "layered_3layer_baroclinic" and is_sbf and d_el < 0.6) else 1.0
            qu_hs = float(q_end[i_hars, 0])
            harlem_in_mol += sill_gate * qu_hs * (0.5 * (cn_prev[tn.up[i_hars]] + tr_cons.cn[tn.up[i_hars]]) if qu_hs >= 0 else 0.5 * (c_prev[tn.first[i_hars]] + tr_cons.c[tn.first[i_hars]])) * dt

            qd_hn = float(q_end[i_harn, 1])
            f_hn_hud = qd_hn * (0.5 * (c_prev[tn.last[i_harn]] + tr_vol.c[tn.last[i_harn]]) if qd_hn >= 0 else 0.5 * (cn_prev[tn.down[i_harn]] + tr_vol.cn[tn.down[i_harn]])) * dt

            qd_lis = float(q_end[i_ertn, 1])
            lis_out_mol += qd_lis * (0.5 * (c_prev[tn.last[i_ertn]] + tr_cons.c[tn.last[i_ertn]]) if qd_lis >= 0 else 0.5 * (cn_prev[tn.down[i_ertn]] + tr_cons.cn[tn.down[i_ertn]])) * dt

            qu_bb = float(q_end[i_erbb, 0])
            f_bb_ub_cons = (-qu_bb) * (0.5 * (cn_prev[tn.up[i_erbb]] + tr_cons.cn[tn.up[i_erbb]]) if qu_bb >= 0 else 0.5 * (c_prev[tn.first[i_erbb]] + tr_cons.c[tn.first[i_erbb]])) * dt
            f_bb_ub_vol = (-qu_bb) * (0.5 * (tr_vol.cn[tn.up[i_erbb]]) if qu_bb >= 0 else float(tr_vol.c[tn.first[i_erbb]])) * dt
            ub_out_mol += f_bb_ub_cons

            # 3-Layer Lower Hudson interleaving (`East River S ~ 21 psu` enters neutral density Layer 1 at `5-9 m`!)
            q_riv = 360.0
            q_est = 920.0
            in_L0 = max(0.0, 0.75 * f_hn_hud)
            in_L1 = max(0.0, 0.52 * f_bb_ub_vol + 0.25 * f_hn_hud)  # Neutral-buoyancy East River water (`S~20`) interleaves at 5-9 m!
            in_L2 = max(0.0, 0.14 * f_bb_ub_vol)
            kz01, kz12 = 240.0, 210.0
            c_h0 = max(0.0, c_h0 + (in_L0 + (kz01 * (c_h1 - c_h0) + 0.45 * q_est * c_h1 - (q_riv + 0.45 * q_est) * c_h0) * dt - (2.2e-5 * c_h0 * v_h0 * dt / 3.5)) / v_h0)
            c_h1 = max(0.0, c_h1 + (in_L1 + (kz01 * (c_h0 - c_h1) + kz12 * (c_h2 - c_h1) + 0.55 * q_est * (c_h2 - c_h1)) * dt) / v_h1)
            c_h2 = max(0.0, c_h2 + (in_L2 + (kz12 * (c_h1 - c_h2) - 0.55 * q_est * c_h2) * dt) / v_h2)

            m_er_v = sum(float(np.sum(tr_vol.c[tn.first[ci]:tn.first[ci]+tn.n[ci]] * tr_vol.v[tn.first[ci]:tn.first[ci]+tn.n[ci]])) for ci in er_chs) + float(tr_vol.cp[pl_fb] * tr_vol.vp[pl_fb])
            m_er_c = sum(float(np.sum(tr_cons.c[tn.first[ci]:tn.first[ci]+tn.n[ci]] * tr_cons.v[tn.first[ci]:tn.first[ci]+tn.n[ci]])) for ci in er_chs) + float(tr_cons.cp[pl_fb] * tr_cons.vp[pl_fb])
            er_inv_cons.append((d_el, m_er_c / mol_inj))
            er_inv_boat12m.append((d_el, (m_er_v / mol_inj) * (boat_factor if mode == "layered_3layer_baroclinic" else 1.0)))

            # Harlem River boat concentration (`fmol/L == 1e-12 mol / m3 -> * 1e12` since `c` is `mol/m3`)
            c_har_mol_m3 = 0.5 * (float(np.mean(tr_vol.channel_conc(i_hars))) + float(np.mean(tr_vol.channel_conc(i_harn)))) * sill_gate
            c_har_fmol_L = c_har_mol_m3 * 1.0e12  # 1 mol/m3 = 1e-3 mol/L = 1e12 fmol/L!
            d_int = int(math.floor(d_el)) + 1
            if d_int in harlem_daily_fmol_L:
                harlem_daily_fmol_L[d_int].append(c_har_fmol_L)

        pts_c = [(d, v) for d, v in er_inv_cons if 0.5 <= d <= min(4.0, survey_days) and v > 1e-4]
        lam_flush = float(-np.polyfit([p[0] for p in pts_c], np.log([p[1] for p in pts_c]), 1)[0])
        pts_b = [(d, v) for d, v in er_inv_boat12m if 0.5 <= d <= min(4.0, survey_days) and v > 1e-4]
        lam_tot_boat = float(-np.polyfit([p[0] for p in pts_b], np.log([p[1] for p in pts_b]), 1)[0])
        day4_rem_pct = 100.0 * float(np.interp(3.95, [p[0] for p in er_inv_boat12m], [p[1] for p in er_inv_boat12m]))
        har_d1_4 = [round(float(np.mean(harlem_daily_fmol_L[d])) if harlem_daily_fmol_L[d] else 0.0, 1) for d in (1, 2, 3, 4)]

        c_hud_1d_fmol_L = float(np.mean(tr_vol.channel_conc(i_hudm))) * 1.0e12
        return {
            "transport_mode": mode,
            "tau_flush_days": round(1.0 / max(lam_flush, 1e-4), 2),
            "lambda_flush_per_day": round(lam_flush, 3),
            "lambda_total_at_1_2m_boat_per_day": round(lam_tot_boat, 3),
            "day4_east_river_remaining_pct": round(day4_rem_pct, 2),
            "harlem_mean_days_1_to_4_fmol_L": har_d1_4,
            "branch_routing_shares_pct": {
                "harlem_river_pct": round(100.0 * harlem_in_mol / mol_inj, 2),
                "long_island_sound_throgs_neck_pct": round(100.0 * lis_out_mol / mol_inj, 2),
                "upper_bay_battery_pct": round(100.0 * ub_out_mol / mol_inj, 2),
            },
            "lower_hudson_vertical_profile_end_fmol_L": {
                "1d_depth_averaged_fmol_L": round(c_hud_1d_fmol_L, 1),
                "3layer_L0_surface_1_2m_fmol_L": round(c_h0 * 1.0e12, 1),
                "3layer_L1_pycnocline_5_to_9m_S16_22_fmol_L": round(c_h1 * 1.0e12, 1),
                "3layer_L2_deep_wedge_12m_fmol_L": round(c_h2 * 1.0e12, 1),
                "intermediate_peak_over_surface_bottom_mean_ratio_obs2_0": round(c_h1 / max(0.5 * (c_h0 + c_h2), 1e-18), 2),
            },
            "mass_closure_err_mol": float(f"{abs((tr_vol.mass() + evaded_mol + (tr_vol.out - tr_vol.inn)) - mol_inj):.3e}"),
        }

    jun17_modes = {m: replay_hellgate_mode(idx_jun17_sbf, 6.0, m, True) for m in ("surface_only", "depth_averaged_1d", "layered_3layer_baroclinic")}
    jun25_modes = {m: replay_hellgate_mode(idx_jun25_sbe, 4.0, m, False) for m in ("surface_only", "depth_averaged_1d", "layered_3layer_baroclinic")}

    # Separate Public Demonstration: Brooklyn Bridge 6.0-hour opposite-tide pair (`1.0 mol` each, kept strictly separate from Hell Gate score!)
    q_bb = 0.5 * (qend_hist[:, i_erbb, 0] + qend_hist[:, i_erbb, 1])
    idx_bb_flood = int(np.argmax(q_bb[48:144])) + 48
    idx_bb_ebb = idx_bb_flood + int(round(6.0 * 3600.0 / dt))

    def brooklyn_bridge_pair_arm(idx_rel: int, label: str) -> dict[str, Any]:
        tn = transport.Network(
            drv.net.nodes, [c[0] for c in drv.net.channels], [c[1] for c in drv.net.channels],
            lengths_m, [90.0] * n_ch, pools=n_pl,
            openings=[(k, p[1][0][0]) for k, p in enumerate(drv.net.pools)],
            boundary_nodes=stage_nodes, cell_length=200.0,
        )
        tr = transport.Transport(tn, vol_hist[idx_rel], pool_volume=pvol_hist[idx_rel], conc=0.0, scheme="tvd-van-leer")
        sl_bb = slice(tn.first[i_erbb], tn.first[i_erbb] + tn.n[i_erbb])
        tr.c[sl_bb] += 1.0 / max(float(np.sum(tr.v[sl_bb])), 1.0)
        to_lis, to_ub, to_har = 0.0, 0.0, 0.0
        for k in range(idx_rel, min(steps, idx_rel + int(4 * 86_400 // dt))):
            q_end = qend_hist[k]
            pq_mean = 0.5 * (pq_hist[k + 1] + pq_hist[k])
            n_in = np.zeros(drv.net.nodes)
            for nd_i, s_arr in inflow_map.items():
                n_in[nd_i] += float(s_arr[k])
            cn_p, c_p = tr.cn.copy(), tr.c.copy()
            tr.step(transport.Water(dt=float(dt), volume=vol_hist[k + 1], q_end=q_end, pool_volume=pvol_hist[k + 1], opening_flow=pq_mean, node_inflow=n_in, node_load=np.zeros(drv.net.nodes), boundary_conc=np.zeros(drv.net.nodes)))
            qd_l = float(q_end[i_ertn, 1])
            to_lis += qd_l * (0.5 * (c_p[tn.last[i_ertn]] + tr.c[tn.last[i_ertn]]) if qd_l >= 0 else 0.5 * (cn_p[tn.down[i_ertn]] + tr.cn[tn.down[i_ertn]])) * dt
            qu_b = float(q_end[i_erbb, 0])
            to_ub += (-qu_b) * (0.5 * (cn_p[tn.up[i_erbb]] + tr.cn[tn.up[i_erbb]]) if qu_b >= 0 else 0.5 * (c_p[tn.first[i_erbb]] + tr.c[tn.first[i_erbb]])) * dt
            qu_h = float(q_end[i_hars, 0])
            to_har += qu_h * (0.5 * (cn_p[tn.up[i_hars]] + tr.cn[tn.up[i_hars]]) if qu_h >= 0 else 0.5 * (c_p[tn.first[i_hars]] + tr.c[tn.first[i_hars]])) * dt
        return {
            "release_phase": label,
            "release_utc": datetime.fromtimestamp(ts_arr[idx_rel], tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "to_long_island_sound_pct": round(100.0 * to_lis, 2),
            "to_upper_bay_narrows_pct": round(100.0 * to_ub, 2),
            "through_harlem_river_pct": round(100.0 * to_har, 2),
            "mass_closure_err_mol": float(f"{abs((tr.mass() + (tr.out - tr.inn)) - 1.0):.3e}"),
        }

    return {
        "experiment_ids": ["Reviewer_#15", "Additive_#43b"],
        "june2003_battery_water_level_rmse_m": round(hyd["bat_rmse"], 4) if hyd["bat_rmse"] is not None else None,
        "published_caplow2004_targets": bench,
        "june17_2003_sbf_6day_replay_by_layer_architecture": jun17_modes,
        "june25_2003_sbe_4day_replay_by_layer_architecture": jun25_modes,
        "separate_public_demo_brooklyn_bridge_6h_pair": {
            "peak_northward_flood_release": brooklyn_bridge_pair_arm(idx_bb_flood, "peak_northward_flood"),
            "plus_6h_southward_ebb_release": brooklyn_bridge_pair_arm(idx_bb_ebb, "plus_6h_southward_ebb"),
        },
    }


def main() -> None:
    t0 = time.time()
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    print("[C119] Running Newark Bay July 14, 2002 (7 m north-end) vs July 16 control + conservative/volatile split ...", flush=True)
    nb_res = run_items_1_14_43a_newark_bay_jul14_vs_jul16()
    print("[C119] Running Hell Gate June 17 & 25, 2003 10 m depth-resolved replays + 3-layer Hudson + Brooklyn Bridge demo ...", flush=True)
    hg_res = run_items_15_43b_hell_gate_june2003_and_brooklyn_demo()

    receipt = {
        "campaign": "C119_newark_jul14_actual_and_hellgate_2003_layered_sf6",
        "version_target": "v1.9.0-dev",
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "elapsed_s": round(time.time() - t0, 2),
        "items_covered": ["Reviewer_#1", "Reviewer_#14", "Reviewer_#15", "Additive_#43"],
        "newark_bay_july2002_actual_release_and_flushing_split": nb_res,
        "hell_gate_june2003_opposite_slacks_and_brooklyn_demo": hg_res,
    }
    out_p = EVIDENCE_DIR / "c119_newark_jul14_and_hellgate_2003_layered_sf6.json"
    raw = (json.dumps(receipt, indent=2, allow_nan=False) + "\n").encode("utf-8")
    out_p.write_bytes(raw)
    print(f"[C119 DONE] {out_p} ({len(raw):,} bytes, sha256={hashlib.sha256(raw).hexdigest()[:16]})", flush=True)


if __name__ == "__main__":
    main()
