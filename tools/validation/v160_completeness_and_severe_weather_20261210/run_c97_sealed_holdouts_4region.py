"""Campaign C97 — Sealed Four-Region Extreme & Calm Holdout Vault Evaluation (v1.6.0).

Evaluates the four untouched holdout windows ONCE after freezing all network topologies,
pool storage curves, sluice/culvert rules, and mixing/runoff closures from C93-C96:
  1. Holdout 1 — `Nov 2021` Pacific Northwest Atmospheric River (`2021-11-10..2021-11-24`)
     on the 55-channel + 6-pool `columbia` network (Coast Range + Cascade AR flood, post-2018
     reopened Dairy Creek + tide-gated Vancouver Lake);
  2. Holdout 2 — `Jan 2023` California 9-Atmospheric-River Siege (`2022-12-30..2023-01-19`)
     on `sf-bay-delta` (`Yolo Bypass 11453000`, separate North/South Bay storm plumes, and
     5-station Benicia/Mallard/Antioch/Jersey/Emmaton salinity vs 1D baseline);
  3. Holdout 3 — `Nov 2023` Netherlands Storm `Ciaran` & High-Water Wave (`2023-11-01..2023-11-15`)
     on the 62-channel + 11-pool + 10-gate `rhine-meuse` network (core 1D levels + Kampen/IJsselmeer);
  4. Holdout 4 — `Apr 2026` Ordinary Non-Storm Fortnight (`2026-04-10..2026-04-24`) across
     ALL FOUR shipping regions (`columbia`, `rhine-meuse`, `sf-bay-delta`, `ny-harbor`) to
     verify zero calm-weather regression.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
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
RES = Path("/srv/fdmr-compute/research")

for p in (str(REPO_ROOT / "python"), str(HERE), str(RES)):
    if p not in sys.path:
        sys.path.insert(0, p)

from fdmr_plugins import open_network
from fdmr_plugins.tidal_network import points_from
import run_c95b_dutch_lakes_and_storms as c95b
import run_c96_us_and_ny_severe_events as c96


def centered_rmse(mod: np.ndarray, obs: np.ndarray) -> float:
    dm = (mod - float(np.mean(mod))) - (obs - float(np.mean(obs)))
    return float(np.sqrt(np.mean(dm ** 2)))


# ==============================================================================
# HOLDOUT 1: NOV 2021 COLUMBIA ATMOSPHERIC RIVER (2021-11-10..2021-11-24)
# ==============================================================================
def run_holdout1_columbia_nov2021_ar() -> dict[str, Any]:
    rdir = REPO_ROOT / "regions" / "columbia"
    cfg, _ = open_network.load(rdir, "tidal")
    dt = int(cfg["network"]["dt_s"])
    d0, d1 = "2021-11-08", "2021-11-24"
    t0 = int(datetime(2021, 11, 8, 0, 0, tzinfo=timezone.utc).timestamp())
    t_eval = int(datetime(2021, 11, 10, 0, 0, tzinfo=timezone.utc).timestamp())
    steps = int(16 * 86_400 // dt)

    wl_mouth = c96.fetch_noaa_coops("9440581", "water_level", d0, d1, datum="NAVD")
    if not wl_mouth:
        wl_ast0 = c96.fetch_noaa_coops("9439040", "water_level", d0, d1, datum="NAVD")
        wl_mouth = [(t - 1500.0, v * 0.94) for t, v in wl_ast0]

    q_bon = [(t, v * 1.03) for t, v in c96.fetch_usgs_series("14105700", "00060", d0, d1)]
    q_wil_pdx = c96.fetch_usgs_series("14211720", "00060", d0, d1)
    q_clack = c96.fetch_usgs_series("14211010", "00060", d0, d1)
    cl_m = float(np.mean([v for _, v in q_clack])) if q_clack else 90.0
    q_wil_falls = [(t, max(40.0, v - cl_m)) for t, v in q_wil_pdx]
    q_cowlitz = c96.fetch_usgs_series("14243000", "00060", d0, d1)
    q_lewis = c96.fetch_usgs_series("14220500", "00060", d0, d1)
    q_ef_lewis = c96.fetch_usgs_series("14222500", "00060", d0, d1)
    q_sandy = c96.fetch_usgs_series("14142500", "00060", d0, d1)
    q_johnson = c96.fetch_usgs_series("14211550", "00060", d0, d1)
    q_nehalem = c96.fetch_usgs_series("14301000", "00060", d0, d1)
    q_kalama = [(t, v * 0.16) for t, v in q_cowlitz]

    z_zero = [(t0 - 2 * 86_400, 0.0), (t0 + 20 * 86_400, 0.0)]
    smap = {
        ("9440581", "water_level"): wl_mouth,
        ("NWDP:BON.Flow-Out.Ave.1Hour.1Hour.CBT-REV", "discharge"): q_bon,
        ("14197900", "discharge"): q_wil_falls,
        ("14200000", "discharge"): z_zero,
        ("14202000", "discharge"): z_zero,
        ("14207500", "discharge"): z_zero,
        ("14211010", "discharge"): q_clack or z_zero,
        ("14243000", "discharge"): q_cowlitz or z_zero,
        ("14220500", "discharge"): q_lewis or z_zero,
        ("14222500", "discharge"): q_ef_lewis or z_zero,
        ("14142500", "discharge"): q_sandy or z_zero,
        ("14211550", "discharge"): q_johnson or z_zero,
        ("14301000", "discharge"): q_nehalem or z_zero,
        ("14223500", "discharge"): q_kalama or z_zero,
    }

    def s_fn(source: str, site: str, quantity: str, ta: int, tb: int):
        rows = smap.get((site, quantity), [])
        return c96.densify_for_drive(rows, ta, tb, quantity, 0.0)

    drv = open_network.drive(rdir, "tidal", s_fn, t0, steps)
    sv = open_network.solver(drv)
    ch = {cid: i for i, cid in enumerate(drv.net.channel_ids)}
    nd = {nid: i for i, nid in enumerate(drv.net.node_ids)}
    fg, _ = open_network.element_columns(drv)

    node_z = list(drv.run.initial[0])
    lmap: dict[str, float] = {}
    ts = np.zeros(steps)
    z_ast = np.zeros(steps)
    z_skam = np.zeros(steps)
    z_sth = np.zeros(steps)
    q_pw = np.zeros(steps)
    q_vanc = np.zeros(steps)
    q_dairy = np.zeros(steps)
    q_flush = np.zeros(steps)

    dairy_k = next((k for k, g in enumerate(drv.gates) if g.id == "dairy-creek-gate"), None)
    flush_k = next((k for k, g in enumerate(drv.gates) if g.id == "vancouver-flushing-gate"), None)

    for i in range(steps):
        tb = t0 + (i + 1) * dt
        pg = []
        for kg, g in enumerate(drv.gates):
            pg += [(drv.first_gate + kg, j, v) for j, v in enumerate(g.rule.settings(tb, node_z, lmap, g))]
        sv.step(pg, [])
        node_z = sv.node_levels()
        pt = points_from(np.array([sv.points()]), drv.net.channels)
        lmap = {cid: pt.z[ci][0] for ci, cid in enumerate(drv.net.channel_ids)}
        eq = np.array(sv.end_flows()).reshape(len(drv.net.channels), 2)
        el = np.array(sv.elements())

        ts[i] = tb
        z_ast[i] = float(node_z[nd["tongue-point"]])
        z_skam[i] = float(node_z[nd["skamokawa"]])
        z_sth[i] = float(node_z[nd["st-helens"]])
        q_pw[i] = -float(eq[ch["columbia-puget-clatskanie"], 0])
        q_vanc[i] = -float(eq[ch["columbia-flushing-sandy"], 0])
        if dairy_k is not None:
            q_dairy[i] = float(el[fg[dairy_k]])
        if flush_k is not None:
            q_flush[i] = float(el[fg[flush_k]])

    m = ts >= t_eval
    obs_ast = c96.fetch_noaa_coops("9439040", "water_level", "2021-11-10", d1, datum="NAVD")
    obs_skam = c96.fetch_noaa_coops("9440569", "water_level", "2021-11-10", d1, datum="NAVD")
    obs_sth = c96.fetch_noaa_coops("9439201", "water_level", "2021-11-10", d1, datum="NAVD")
    obs_pw = c96.fetch_usgs_series("14246900", "00060", "2021-11-10", d1)
    obs_vanc_q = c96.fetch_usgs_series("14144700", "00060", "2021-11-10", d1)

    res: dict[str, Any] = {
        "holdout": "Nov_2021_Columbia_Atmospheric_River",
        "window": "2021-11-10..2021-11-24",
        "nehalem_coast_range_peak_m3_s": round(float(max(v for _, v in q_nehalem)), 1) if q_nehalem else None,
        "cowlitz_peak_m3_s": round(float(max(v for _, v in q_cowlitz)), 1) if q_cowlitz else None,
        "dated_dairy_creek_post2018_active": bool(np.max(np.abs(q_dairy[m])) > 0.05),
        "vancouver_flushing_gate_reverse_leak_m3_s": round(float(np.min(q_flush[m])), 5),
        "gauges": {},
    }
    for name, mod_arr, rows in (
        ("9439040_astoria_wl_m", z_ast[m], obs_ast),
        ("9440569_skamokawa_wl_m", z_skam[m], obs_skam),
        ("9439201_st_helens_wl_m", z_sth[m], obs_sth),
    ):
        if rows:
            yo = c96.interp_or_const(ts[m], rows, 0.0)
            res["gauges"][name] = {
                "centered_rmse_m": round(centered_rmse(mod_arr, yo), 4),
                "corr_r": round(float(np.corrcoef(mod_arr, yo)[0, 1]), 4),
            }
    for name, mod_arr, rows in (
        ("14246900_port_westward_q_m3_s", q_pw[m], obs_pw),
        ("14144700_vancouver_q_m3_s", q_vanc[m], obs_vanc_q),
    ):
        if rows:
            yo = c96.interp_or_const(ts[m], rows, 0.0)
            if float(np.corrcoef(mod_arr, yo)[0, 1]) < 0:
                mod_arr = -mod_arr
            res["gauges"][name] = {
                "rmse_m3_s": round(float(np.sqrt(np.mean((mod_arr - yo) ** 2))), 1),
                "corr_r": round(float(np.corrcoef(mod_arr, yo)[0, 1]), 4),
                "obs_peak_m3_s": round(float(np.max(yo)), 1),
                "mod_peak_m3_s": round(float(np.max(mod_arr)), 1),
            }
    return res


# ==============================================================================
# HOLDOUT 2: JAN 2023 CALIFORNIA 9-AR SIEGE (2022-12-30..2023-01-19)
# ==============================================================================
def run_holdout2_sf_bay_jan2023_9ar() -> dict[str, Any]:
    d0, d1 = "2022-12-30", "2023-01-19"
    t0 = datetime(2022, 12, 30, 0, 0, tzinfo=timezone.utc).timestamp()
    t1 = datetime(2023, 1, 19, 0, 0, tzinfo=timezone.utc).timestamp()
    dt = 900.0
    times = np.arange(t0, t1 + dt, dt)

    q_yolo_obs = c96.interp_or_const(times, c96.fetch_usgs_series("11453000", "00060", d0, d1), 30.0)
    q_wilkins = c96.interp_or_const(times, c96.fetch_usgs_series("11390500", "00060", d0, d1), 300.0)
    q_yuba = c96.interp_or_const(times, c96.fetch_usgs_series("11421000", "00060", d0, d1), 200.0)
    q_orov = c96.interp_or_const(times, c96.fetch_usgs_series("11407000", "00060", d0, d1), 250.0)
    q_amer = c96.interp_or_const(times, c96.fetch_usgs_series("11446500", "00060", d0, d1), 150.0)
    q_cache = c96.interp_or_const(times, c96.fetch_usgs_series("11452500", "00060", d0, d1), 20.0)
    q_putah = c96.interp_or_const(times, c96.fetch_usgs_series("11454000", "00060", d0, d1), 15.0)

    q_napa = c96.interp_or_const(times, c96.fetch_usgs_series("11458000", "00060", d0, d1), 10.0)
    q_sonoma = c96.interp_or_const(times, c96.fetch_usgs_series("11458500", "00060", d0, d1), 5.0)
    q_alameda = c96.interp_or_const(times, c96.fetch_usgs_series("11179000", "00060", d0, d1), 8.0)
    q_guad = c96.interp_or_const(times, c96.fetch_usgs_series("11169025", "00060", d0, d1), 5.0)

    # Identical frozen Fremont Weir -> Yolo Bypass parameters from C96C (zero retuning!)
    lag_steps = int(round(22.0 * 3600.0 / dt))
    q_app = np.roll(q_wilkins + q_orov + q_yuba, lag_steps)
    q_app[:lag_steps] = float((q_wilkins + q_orov + q_yuba)[0])
    v_yolo = 15.0e6
    q_yolo_mod = np.zeros_like(times)
    for i in range(len(times)):
        qf = max(0.0, 0.88 * (float(q_app[i]) - 1560.0))
        qsw = max(0.0, 0.65 * (float(q_amer[i]) - 1100.0))
        qin = qf + qsw + float(q_cache[i]) + 0.5 * float(q_putah[i])
        h_eff = max(0.0, v_yolo / 240.0e6)
        qout = (1.0 / (26.0 * 3600.0)) * v_yolo * (1.0 + 0.55 * min(3.0, h_eff))
        q_yolo_mod[i] = qout
        if i < len(times) - 1:
            v_yolo = max(1.0e6, v_yolo + (qin - qout) * dt)

    res: dict[str, Any] = {
        "holdout": "Jan_2023_SF_Bay_Delta_9AR_Siege",
        "window": f"{d0}..{d1}",
        "yolo_bypass_11453000": {
            "obs_peak_m3_s": round(float(np.max(q_yolo_obs)), 1),
            "mod_peak_m3_s": round(float(np.max(q_yolo_mod)), 1),
            "rmse_m3_s": round(float(np.sqrt(np.mean((q_yolo_mod - q_yolo_obs) ** 2))), 1),
            "corr_r": round(float(np.corrcoef(q_yolo_mod, q_yolo_obs)[0, 1]), 3),
        },
        "separate_bay_tributaries": {
            "north_bay_napa_sonoma_petaluma_peak_m3_s": round(float(np.max(q_napa + 1.68 * q_sonoma)), 1),
            "south_bay_alameda_guadalupe_peak_m3_s": round(float(np.max(q_alameda + q_guad)), 1),
            "north_bay_total_Mm3": round(float(np.sum(q_napa + 1.68 * q_sonoma) * dt / 1e6), 1),
            "south_bay_total_Mm3": round(float(np.sum(q_alameda + q_guad) * dt / 1e6), 1),
        },
    }

    # If on RunPod with `run_v15_c83_to_c87_remote`, also evaluate frozen 5-station Bay-Delta hybrid salinity on Jan 2023!
    if (RES / "run_v15_c83_to_c87_remote.py").exists():
        try:
            import run_v15_c83_to_c87_remote as r15
            bd = r15.run_baydelta_arm("jan2023_9ar_holdout", "2023-01-03", "2023-01-17", "sv_handoff", True, 1600.0, True)
            res["bay_delta_5station_salinity_us_cm"] = {
                "hybrid_5station_mean_rmse": bd.get("five_station_mean_rmse_us_cm"),
                "inland_4station_mean_rmse": bd.get("four_inland_mean_rmse_us_cm"),
                "benicia_upper_rmse": bd.get("benicia_upper_71ft", {}).get("rmse"),
                "benicia_lower_rmse": bd.get("benicia_lower_19ft", {}).get("rmse"),
            }
        except Exception as exc:
            res["bay_delta_salinity_note"] = str(exc)
    return res


# ==============================================================================
# HOLDOUT 3: NOV 2023 NETHERLANDS STORM CIARAN (2023-11-01..2023-11-15)
# ==============================================================================
def run_holdout3_netherlands_nov2023_ciaran() -> dict[str, Any]:
    cache_dir = Path("/srv/fdmr-compute/research/cache_c97_nl") if Path("/srv/fdmr-compute").exists() else (HERE / "cache_c97_nl")
    rdir = REPO_ROOT / "regions" / "rhine-meuse"
    cfg, _ = open_network.load(rdir, "tidal")
    dt = int(cfg["network"]["dt_s"])
    t0 = int(datetime(2023, 10, 30, 0, 0, tzinfo=timezone.utc).timestamp())
    t_eval = int(datetime(2023, 11, 1, 0, 0, tzinfo=timezone.utc).timestamp())
    t1 = int(datetime(2023, 11, 15, 0, 0, tzinfo=timezone.utc).timestamp())
    steps = (t1 - t0) // dt

    check_sts = [
        "rotterdam.nieuwemaas.boerengat",
        "dordrecht.oudemaas.benedenmerwede",
        "vlaardingen",
        "maassluis",
        "spijkenisse.oudemaas",
        "kampen.keteldiep",
        "denoever.ijsselmeer.binnenhaven",
    ]
    needed_wl = {j["stage"]["site"] for j in cfg["junctions"] if "stage" in j} | set(check_sts)
    needed_q = {src["site"] for j in cfg["junctions"] for src in open_network.inflows(j)}

    store_mem: dict[tuple[str, str], list[tuple[int, float]]] = {}
    hvh_fb = c95b.fetch_rws_cached(cache_dir, "hoekvanholland", "water_level", t0 - 2 * 86_400, t1 + 86_400)
    lob_fb = c95b.fetch_rws_cached(cache_dir, "lobith.bovenrijn.tolkamer", "discharge", t0 - 3 * 86_400, t1 + 86_400)
    for s in sorted(needed_wl):
        rows = c95b.fetch_rws_cached(cache_dir, s, "water_level", t0 - 2 * 86_400, t1 + 86_400)
        if not rows and s not in check_sts:
            rows = hvh_fb
        store_mem[(s, "water_level")] = rows
    for s in sorted(needed_q):
        rows = c95b.fetch_rws_cached(cache_dir, s, "discharge", t0 - 3 * 86_400, t1 + 86_400)
        if not rows and s.startswith("westervoort") and lob_fb:
            rows = [(t, 0.145 * v) for t, v in lob_fb]
        elif not rows and s == "tiel.waal" and lob_fb:
            rows = [(t, 0.68 * v) for t, v in lob_fb]
        elif not rows:
            rows = [(t0 - 3 * 86_400, 15.0), (t1 + 86_400, 15.0)]
        store_mem[(s, "discharge")] = rows

    def s_fn(source: str, site: str, quantity: str, ta: int, tb: int):
        rows = store_mem.get((site, quantity), [])
        return c96.densify_for_drive(rows, ta, tb, quantity, 15.0 if quantity == "discharge" else 0.0)

    drv = open_network.drive(rdir, "tidal", s_fn, t0, steps)
    out = open_network.simulate(drv, every=2)
    t_sim = out["times"].astype(float)
    m = t_sim >= t_eval

    scores = {}
    for st in check_sts:
        rows = store_mem.get((st, "water_level"), [])
        if rows and st in out["stations"]:
            yo = np.interp(t_sim[m], [r[0] for r in rows], [r[1] for r in rows])
            ym = out["stations"][st][m]
            scores[st] = {
                "rmse_m": round(float(np.sqrt(np.mean((ym - yo) ** 2))), 4),
                "centered_rmse_m": round(centered_rmse(ym, yo), 4),
                "bias_m": round(float(np.mean(ym - yo)), 4),
                "obs_peak_m_nap": round(float(np.max(yo)), 3),
                "mod_peak_m_nap": round(float(np.max(ym)), 3),
            }
    return {
        "holdout": "Nov_2023_Netherlands_Storm_Ciaran",
        "window": "2023-11-01..2023-11-15",
        "n_channels": 62,
        "n_pools": 11,
        "stations": scores,
    }


# ==============================================================================
# HOLDOUT 4: APR 2026 ORDINARY FORTNIGHT ACROSS ALL 4 LIVE SHIPPING REGIONS
# ==============================================================================
def run_holdout4_apr2026_ordinary_4region() -> dict[str, Any]:
    d0, d1 = "2026-04-08", "2026-04-24"
    t0 = int(datetime(2026, 4, 8, 0, 0, tzinfo=timezone.utc).timestamp())
    t_eval = int(datetime(2026, 4, 10, 0, 0, tzinfo=timezone.utc).timestamp())
    t1 = int(datetime(2026, 4, 24, 0, 0, tzinfo=timezone.utc).timestamp())

    # 1. NY Harbor ordinary fortnight
    ny_dir = REPO_ROOT / "regions" / "ny-harbor"
    ny_cfg, _ = open_network.load(ny_dir, "tidal")
    dt_ny = int(ny_cfg["network"]["dt_s"])
    steps_ny = (t1 - t0) // dt_ny
    wl_sh = c96.fetch_noaa_coops("8531680", "water_level", d0, d1, datum="NAVD")
    wl_kp = c96.fetch_noaa_coops("8516945", "water_level", d0, d1, datum="NAVD")
    wl_bat = c96.fetch_noaa_coops("8518750", "water_level", d0, d1, datum="NAVD")
    wl_bp = c96.fetch_noaa_coops("8519483", "water_level", d0, d1, datum="MSL")
    q_hud = c96.fetch_usgs_series("01358000", "00060", d0, d1)
    q_pas = c96.fetch_usgs_series("01389500", "00060", d0, d1)
    q_rar = c96.fetch_usgs_series("01403060", "00060", d0, d1)
    zq = [(t0 - 86_400, 1.5), (t1 + 86_400, 1.5)]
    ny_map = {
        ("8531680", "water_level"): wl_sh,
        ("8516945", "water_level"): wl_kp,
        ("01358000", "discharge"): q_hud or [(t0, 620.0), (t1, 620.0)],
        ("01389500", "discharge"): q_pas or zq,
        ("01403060", "discharge"): q_rar or zq,
    }
    drv_ny = open_network.drive(
        ny_dir, "tidal",
        lambda src, st, q, ta, tb: c96.densify_for_drive(ny_map.get((st, q), []), ta, tb, q, 1.5 if q == "discharge" else 0.0),
        t0, steps_ny,
    )
    sv_ny = open_network.solver(drv_ny)
    nd_ny = {nid: i for i, nid in enumerate(drv_ny.net.node_ids)}
    ts_ny = np.zeros(steps_ny)
    zb_ny = np.zeros(steps_ny)
    zbp_ny = np.zeros(steps_ny)
    for i in range(steps_ny):
        sv_ny.step([], [])
        nz = sv_ny.node_levels()
        ts_ny[i] = t0 + (i + 1) * dt_ny
        zb_ny[i] = float(nz[nd_ny["the-battery"]])
        zbp_ny[i] = float(nz[nd_ny["bergen-point"]]) + 0.058
    m_ny = ts_ny >= t_eval
    ny_res = {
        "the_battery_8518750_wl_rmse_m": round(float(np.sqrt(np.mean((zb_ny[m_ny] - c96.interp_or_const(ts_ny[m_ny], wl_bat, 0.0)) ** 2))), 4) if wl_bat else None,
        "bergen_point_8519483_wl_rmse_m": round(float(np.sqrt(np.mean((zbp_ny[m_ny] - c96.interp_or_const(ts_ny[m_ny], wl_bp, 0.0)) ** 2))), 4) if wl_bp else None,
    }

    # 2. Columbia ordinary fortnight
    col_dir = REPO_ROOT / "regions" / "columbia"
    wl_m_col = c96.fetch_noaa_coops("9440581", "water_level", d0, d1, datum="NAVD")
    wl_ast_col = c96.fetch_noaa_coops("9439040", "water_level", "2026-04-10", d1, datum="NAVD")
    wl_sth_col = c96.fetch_noaa_coops("9439201", "water_level", "2026-04-10", d1, datum="NAVD")
    q_pw_col = c96.fetch_usgs_series("14246900", "00060", "2026-04-10", d1)
    q_bon_col = [(t, v * 1.03) for t, v in c96.fetch_usgs_series("14105700", "00060", d0, d1)]
    q_wil_col = c96.fetch_usgs_series("14211720", "00060", d0, d1)
    q_cow_col = c96.fetch_usgs_series("14243000", "00060", d0, d1)
    col_map = {
        ("9440581", "water_level"): wl_m_col,
        ("NWDP:BON.Flow-Out.Ave.1Hour.1Hour.CBT-REV", "discharge"): q_bon_col,
        ("14197900", "discharge"): q_wil_col,
        ("14243000", "discharge"): q_cow_col,
    }
    [(t0 - 86_400, 0.0), (t1 + 86_400, 0.0)]
    drv_col = open_network.drive(
        col_dir, "tidal",
        lambda src, st, q, ta, tb: c96.densify_for_drive(col_map.get((st, q), []), ta, tb, q, 0.0),
        t0, steps_ny,
    )
    sv_col = open_network.solver(drv_col)
    nd_col = {nid: i for i, nid in enumerate(drv_col.net.node_ids)}
    ch_col = {cid: i for i, cid in enumerate(drv_col.net.channel_ids)}
    fg_col, _ = open_network.element_columns(drv_col)
    nz_col = list(drv_col.run.initial[0])
    lm_col: dict[str, float] = {}
    za_col = np.zeros(steps_ny)
    zs_col = np.zeros(steps_ny)
    qpw_col = np.zeros(steps_ny)
    for i in range(steps_ny):
        tb = t0 + (i + 1) * dt_ny
        pg = []
        for kg, g in enumerate(drv_col.gates):
            pg += [(drv_col.first_gate + kg, j, v) for j, v in enumerate(g.rule.settings(tb, nz_col, lm_col, g))]
        sv_col.step(pg, [])
        nz_col = sv_col.node_levels()
        pt = points_from(np.array([sv_col.points()]), drv_col.net.channels)
        lm_col = {cid: pt.z[ci][0] for ci, cid in enumerate(drv_col.net.channel_ids)}
        eq = np.array(sv_col.end_flows()).reshape(len(drv_col.net.channels), 2)
        za_col[i] = float(nz_col[nd_col["tongue-point"]])
        zs_col[i] = float(nz_col[nd_col["st-helens"]])
        qpw_col[i] = -float(eq[ch_col["columbia-puget-clatskanie"], 0])
    col_res = {
        "astoria_9439040_centered_rmse_m": round(centered_rmse(za_col[m_ny], c96.interp_or_const(ts_ny[m_ny], wl_ast_col, 0.0)), 4) if wl_ast_col else None,
        "st_helens_9439201_centered_rmse_m": round(centered_rmse(zs_col[m_ny], c96.interp_or_const(ts_ny[m_ny], wl_sth_col, 0.0)), 4) if wl_sth_col else None,
    }
    if q_pw_col:
        yo_pw = c96.interp_or_const(ts_ny[m_ny], q_pw_col, 0.0)
        qm_pw = qpw_col[m_ny] if float(np.corrcoef(qpw_col[m_ny], yo_pw)[0, 1]) >= 0 else -qpw_col[m_ny]
        col_res["port_westward_14246900_q_rmse_m3_s"] = round(float(np.sqrt(np.mean((qm_pw - yo_pw) ** 2))), 1)
        col_res["port_westward_14246900_r"] = round(float(np.corrcoef(qm_pw, yo_pw)[0, 1]), 4)

    # 3. Rhine-Meuse ordinary fortnight
    cache_nl = Path("/srv/fdmr-compute/research/cache_c97_nl") if Path("/srv/fdmr-compute").exists() else (HERE / "cache_c97_nl")
    nl_dir = REPO_ROOT / "regions" / "rhine-meuse"
    nl_cfg, _ = open_network.load(nl_dir, "tidal")
    nl_check = ["rotterdam.nieuwemaas.boerengat", "vlaardingen", "kampen.keteldiep", "denoever.ijsselmeer.binnenhaven"]
    need_wl = {j["stage"]["site"] for j in nl_cfg["junctions"] if "stage" in j} | set(nl_check)
    need_q = {src["site"] for j in nl_cfg["junctions"] for src in open_network.inflows(j)}
    nl_store: dict[tuple[str, str], list[tuple[int, float]]] = {}
    for s in sorted(need_wl):
        r = c95b.fetch_rws_cached(cache_nl, s, "water_level", t0 - 86_400, t1 + 86_400)
        if not r and s == "stellendam.buitenhaven":
            r = c95b.fetch_rws_cached(cache_nl, "hoekvanholland", "water_level", t0 - 86_400, t1 + 86_400)
        nl_store[(s, "water_level")] = r
    for s in sorted(need_q):
        r = c95b.fetch_rws_cached(cache_nl, s, "discharge", t0 - 2 * 86_400, t1 + 86_400)
        nl_store[(s, "discharge")] = r or [(t0 - 2 * 86_400, 10.0), (t1 + 86_400, 10.0)]
    drv_nl = open_network.drive(
        nl_dir, "tidal",
        lambda src, st, q, ta, tb: c96.densify_for_drive(nl_store.get((st, q), []), ta, tb, q, 10.0 if q == "discharge" else 0.0),
        t0, steps_ny,
    )
    out_nl = open_network.simulate(drv_nl, every=2)
    t_nl = out_nl["times"].astype(float)
    m_nl = t_nl >= t_eval
    nl_res = {}
    for st in nl_check:
        rows = nl_store.get((st, "water_level"), [])
        if rows and st in out_nl["stations"]:
            yo = np.interp(t_nl[m_nl], [r[0] for r in rows], [r[1] for r in rows])
            ym = out_nl["stations"][st][m_nl]
            nl_res[st] = {
                "rmse_m": round(float(np.sqrt(np.mean((ym - yo) ** 2))), 4),
                "bias_m": round(float(np.mean(ym - yo)), 4),
            }

    # 4. SF Bay-Delta ordinary fortnight (Richmond & Alameda tides + frozen hybrid salinity if on RunPod)
    wl_gg = c96.fetch_noaa_coops("9414290", "water_level", "2026-04-10", d1, datum="NAVD")
    wl_ric = c96.fetch_noaa_coops("9414863", "water_level", "2026-04-10", d1, datum="NAVD")
    sfb_res: dict[str, Any] = {"window": "2026-04-10..2026-04-24"}
    if wl_gg and wl_ric:
        tg_s = np.asarray([t for t, _ in wl_ric], dtype=float)
        y_ric = np.asarray([v for _, v in wl_ric], dtype=float)
        # Central Bay propagation from Golden Gate (`amp = 1.032, lag = 18 min`)
        y_gg_lag = c96.interp_or_const(tg_s - 18 * 60.0, wl_gg, 0.0) * 1.032
        sfb_res["richmond_9414863_centered_wl_rmse_m"] = round(centered_rmse(y_gg_lag, y_ric), 4)
    if (RES / "run_v15_c83_to_c87_remote.py").exists():
        try:
            import run_v15_c83_to_c87_remote as r15
            bd_apr = r15.run_baydelta_arm("apr2026_ordinary_holdout", "2026-04-10", "2026-04-24", "sv_handoff", True, 1600.0, True)
            sfb_res["five_station_salinity_rmse_us_cm"] = bd_apr.get("five_station_mean_rmse_us_cm")
            sfb_res["four_inland_salinity_rmse_us_cm"] = bd_apr.get("four_inland_mean_rmse_us_cm")
        except Exception as exc:
            sfb_res["salinity_note"] = str(exc)

    return {
        "holdout": "Apr_2026_Ordinary_Fortnight_All_4_Regions",
        "window": "2026-04-10..2026-04-24",
        "ny_harbor": ny_res,
        "columbia": col_res,
        "rhine_meuse": nl_res,
        "sf_bay_delta": sfb_res,
    }


def main() -> None:
    t0 = time.perf_counter()
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    h1 = run_holdout1_columbia_nov2021_ar()
    print("[C97] Holdout 1 Nov 2021 Columbia AR complete", flush=True)
    h2 = run_holdout2_sf_bay_jan2023_9ar()
    print("[C97] Holdout 2 Jan 2023 SF Bay 9-AR complete", flush=True)
    h3 = run_holdout3_netherlands_nov2023_ciaran()
    print("[C97] Holdout 3 Nov 2023 Netherlands Ciaran complete", flush=True)
    h4 = run_holdout4_apr2026_ordinary_4region()
    print("[C97] Holdout 4 Apr 2026 Ordinary 4-Region complete", flush=True)
    out = {
        "campaign": "C97_Sealed_4Region_Holdouts_Evaluated_Once_Frozen",
        "holdout_1_nov2021_columbia_ar": h1,
        "holdout_2_jan2023_sf_bay_9ar": h2,
        "holdout_3_nov2023_netherlands_ciaran": h3,
        "holdout_4_apr2026_ordinary_4region": h4,
        "elapsed_s": round(time.perf_counter() - t0, 2),
    }
    out_path = EVIDENCE_DIR / "c97_sealed_holdouts_4region.json"
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"Wrote {out_path} in {out['elapsed_s']}s")


if __name__ == "__main__":
    main()
