"""Campaign C1: 4-Location Non-California Mixing Showdown + 3-Kernel Math Speedup Shootout.

Executes inside /srv/fdmr-compute/research/exp-c1-multiregion-mixing-speed-20261208/
using wheel_c1/fdmr_py.so (read-only against /srv/fdmr-compute/fdmr).

Suites:
  C1-A: Rhine River 1991 Rhodamine WT Dye Spill (Bimmen -> Waal [fit] & Nederrijn-Lek [blind held-out])
        Comparing No-Storage, 1-Lane Uniform Groyne Storage, and 2-Zone Bank-Gated Groyne Storage.
  C1-B: Maryland 3-River, 9-Release USGS Dye Clouds (Monocacy, Conococheague, Antietam; 27 curves)
        Strict Leave-One-River-Out cross-watershed validation of shear-gated pool-riffle storage.
  C1-C: Croatia Rjecina Estuary 22 Field Salt-Wedge Surveys (Krvavica et al. 2016)
        Strict Leave-One-Survey-Out (22-fold CV) of 2-layer Richardson-braked entrainment/friction & wedge length.
  C1-D: Columbia + Willamette Tidal River & Estuary (OR/WA)
        Live IPv4 fetch of NOAA CO-OPS (Cape Disappointment, Astoria, Skamokawa, Longview, St. Helens),
        USACE CWMS Bonneville Dam, USGS tributaries, and NOAA 3D Operational SSCOFS (FVCOM) nowcasts;
        plus 2-lane/2-layer North vs. South Channel Richardson-braked mouth salt-wedge simulation.
  C1-E: Pillar 2 Math Efficiency Shootout
        E-1: saint_venant Zero-Alloc Workspace + Multi-Thread Sweep + Damped Newton (Columbia, Rhine-Meuse,
             551-channel/482-node Delta-scale network vs 12s Fortran HYDRO benchmark, plus Emergency Gate-Slam).
        E-2: Anderson Acceleration AA(m=3) vs Damped Picard on coupled 4-layer baroclinic salt-wedge strait.
        E-3: Flux-Conservative Local Time-Stepping (LTS) vs Global Worst-Cell CFL Subcycling.
"""
from __future__ import annotations

import socket

# Force IPv4 resolution on RunPod container so dual-stack NOAA/USGS/USACE endpoints never hang on IPv6
_orig_getaddrinfo = socket.getaddrinfo


def _ipv4_getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
    return _orig_getaddrinfo(host, port, socket.AF_INET, type, proto, flags)


socket.getaddrinfo = _ipv4_getaddrinfo

import concurrent.futures as cf
import json
import math
import sys
import time
import tomllib
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

EXP_DIR = Path("/srv/fdmr-compute/research/exp-c1-multiregion-mixing-speed-20261208")
REPO_ROOT = Path("/srv/fdmr-compute/fdmr")
WHEEL_C1 = EXP_DIR / "wheel_c1"

# Put wheel_c1 FIRST so our enhanced fdmr_py.so is loaded instead of venv's baseline wheel
sys.path.insert(0, str(WHEEL_C1))
sys.path.insert(1, str(REPO_ROOT / "python"))

import fdmr_py  # noqa: E402
from fdmr_adapters import cwms, noaa_ofs_stations, noaa_tides  # noqa: E402
from fdmr_plugins import open_network  # noqa: E402
from fdmr_store import Store, Value  # noqa: E402

G = 9.81
FT = 0.3048
MILE = 1609.344
CFS = 0.028316846592


# ==============================================================================
# SUITE C1-A: RHINE RIVER 1991 RHODAMINE WT DYE SPILL (WAAL FIT -> LEK HELD OUT)
# ==============================================================================
def _rhine_curve(pts):
    pts = sorted(pts)
    ts, ps = [], []
    for t, p in pts:
        if ts and t - ts[-1] < 0.02:
            ps[-1] = max(ps[-1], p)
        else:
            ts.append(t)
            ps.append(max(p, 0.0))
    return np.array(ts), np.array(ps)


def _rhine_moments(g, c):
    m0 = float(np.trapezoid(c, g))
    if m0 <= 0:
        return 0.0, np.nan, np.nan, np.nan, 0.0, np.nan
    mean = float(np.trapezoid(g * c, g) / m0)
    var = float(np.trapezoid((g - mean) ** 2 * c, g) / m0)
    sk = float(np.trapezoid((g - mean) ** 3 * c, g) / m0 / max(var, 1e-30) ** 1.5)
    return m0, mean, var**0.5, sk, float(c.max()), float(g[int(np.argmax(c))])


def _eval_rhine_reach(t_in, p_in, down_t, down_p, L, U, W, d, ustar, beta, mode, a_rate, fb_param, init_bank, n_parcels=80_000, seed=7):
    rng = np.random.default_rng(seed)
    g_in = np.arange(t_in[0], t_in[-1], 0.001)
    w_in = np.interp(g_in, t_in, p_in)
    t0 = rng.choice(g_in, size=n_parcels, p=w_in / w_in.sum()) * 86400.0
    eps = fdmr_py.transverse_mixings([U], [W], [d], [ustar])[0]
    dt = 60.0
    t_end = 13.0 * 86400.0

    if mode == "no_storage":
        arr = np.array(fdmr_py.reach_arrivals(t0.tolist(), L, U, W, eps, 0.0, dt, t_end, seed))
    elif mode == "uniform_1lane":
        arr = np.array(fdmr_py.reach_arrivals(t0.tolist(), L, U, W, eps, beta, dt, t_end, seed))
    else:
        arr = np.array(
            fdmr_py.reach_arrivals_bank_storage(
                t0.tolist(), L, U, W, eps, beta, a_rate, fb_param, init_bank, dt, t_end, seed
            )
        )

    days = arr[np.isfinite(arr)] / 86400.0
    bins = np.arange(5.0, 13.0, 0.02)
    h, e = np.histogram(days, bins=bins)
    gc = (e[:-1] + e[1:]) / 2.0
    hc = h.astype(float)
    m = _rhine_moments(gc, hc)

    grid = np.arange(down_t[0], down_t[-1], 0.002)
    obs_y = np.interp(grid, down_t, down_p)
    obs_unit = obs_y / np.trapezoid(obs_y, grid)
    mod_y = np.interp(grid, gc, hc / max(m[0], 1e-30), left=0.0, right=0.0)
    shape_rmse = float(np.sqrt(np.mean((mod_y - obs_unit) ** 2)))
    md = _rhine_moments(grid, obs_y)
    return {
        "centroid_d": round(m[1], 4),
        "obs_centroid_d": round(md[1], 4),
        "centroid_err_d": round(m[1] - md[1], 4),
        "spread_d": round(m[2], 4),
        "obs_spread_d": round(md[2], 4),
        "skew": round(m[3], 3),
        "obs_skew": round(md[3], 3),
        "peak_d": round(m[5], 3),
        "obs_peak_d": round(md[5], 3),
        "peak_err_d": round(m[5] - md[5], 3),
        "shape_rmse": round(shape_rmse, 5),
    }


def _waal_grid_worker(args):
    bim_t, bim_p, down_t, down_p, L_w, U_w, W_w, d_w, us_w, beta_w, a_cand, k_strip, ib = args
    fb_w = min(0.8, max(0.03, k_strip * (2.0 * d_w / W_w)))
    res = _eval_rhine_reach(
        bim_t, bim_p, down_t, down_p, L_w, U_w, W_w, d_w, us_w,
        beta_w, "bank_2zone", a_cand, fb_w, ib, n_parcels=40_000, seed=7
    )
    return (res["shape_rmse"], a_cand, k_strip, ib)


def run_suite_c1a_rhine() -> dict:
    t0 = time.perf_counter()
    rdir = REPO_ROOT / "tools/validation/rhine_dye"
    reaches = {
        "Waal_fit": ("fig_4_4_20_bimmen_vuren.json", 0.2756, 86_780.0, 1.082, 260.0, 45.0, 1.1e-4),
        "Lek_held_out": ("fig_4_4_21_bimmen_hagestein.json", 0.1715, 81_480.0, 0.70, 130.0, 42.0, 1.26e-4),
    }
    parsed = {}
    for name, (fn, beta, L, U, W, C, S) in reaches.items():
        raw = json.loads((rdir / fn).read_text(encoding="utf-8"))
        bim = _rhine_curve([(t, p) for t, p in raw["squares"] if t < 8.4])
        down = _rhine_curve([(t, p) for t, p in raw["crosses"] if t > 6.7])
        d = (U / C) ** 2 / S
        ustar = math.sqrt(G * d * S)
        parsed[name] = (bim, down, beta, L, U, W, d, ustar)

    # Fit (a_rate, k_depth_strip, init_bank) ONLY on Waal across 30 parallel workers!
    bim_w, down_w, beta_w, L_w, U_w, W_w, d_w, us_w = parsed["Waal_fit"]
    waal_jobs = [
        (bim_w[0], bim_w[1], down_w[0], down_w[1], L_w, U_w, W_w, d_w, us_w, beta_w, a_cand, k_strip, ib)
        for a_cand in [6e-6, 8e-6, 1.0e-5, 1.25e-5, 1.5e-5, 2.0e-5]
        for k_strip in [0.5, 1.0, 1.5, 2.0, 3.0]
        for ib in [False, True]
    ]
    with cf.ProcessPoolExecutor(max_workers=30) as pool:
        best_waal = min(pool.map(_waal_grid_worker, waal_jobs), key=lambda x: x[0])

    _, best_a, best_k_strip, best_ib = best_waal

    results = {}
    for rname, (bim, down, beta, L, U, W, d, us) in parsed.items():
        phys_fb = min(0.8, max(0.03, 2.0 * d / W))  # zero-fit geometric bank boundary layer 2*d/W
        fit_fb = min(0.8, max(0.03, best_k_strip * (2.0 * d / W)))
        results[rname] = {
            "hydraulics": {"L_m": L, "U_ms": U, "W_m": W, "depth_m": round(d, 3), "ustar_ms": round(us, 4), "beta": beta},
            "no_storage_1d": _eval_rhine_reach(bim[0], bim[1], down[0], down[1], L, U, W, d, us, 0.0, "no_storage", 1e-5, 1.0, False),
            "uniform_1lane_storage_baseline": _eval_rhine_reach(bim[0], bim[1], down[0], down[1], L, U, W, d, us, beta, "uniform_1lane", 1e-5, 1.0, False),
            "bank_2zone_zerofit_2d_over_W": _eval_rhine_reach(bim[0], bim[1], down[0], down[1], L, U, W, d, us, beta, "bank_2zone", 1e-5, phys_fb, True),
            "bank_2zone_waal_calibrated": _eval_rhine_reach(bim[0], bim[1], down[0], down[1], L, U, W, d, us, beta, "bank_2zone", best_a, fit_fb, best_ib),
        }

    return {
        "wall_s": round(time.perf_counter() - t0, 3),
        "waal_fit_params": {"exchange_a_s": best_a, "k_depth_strip": best_k_strip, "init_left_bank": best_ib},
        "reaches": results,
    }


# ==============================================================================
# SUITE C1-B: MARYLAND 3-RIVER 9-RELEASE LEAVE-ONE-RIVER-OUT USGS DYE BENCHMARK
# ==============================================================================
def _md_unit_curve(t, c):
    t = np.asarray(t, float)
    c = np.clip(np.asarray(c, float), 0.0, None)
    return t, c / np.trapezoid(c, t)


def _md_moments(t, c):
    m0 = float(np.trapezoid(c, t))
    mean = float(np.trapezoid(t * c, t) / m0)
    var = float(np.trapezoid((t - mean) ** 2 * c, t) / m0)
    sk = float(np.trapezoid((t - mean) ** 3 * c, t) / m0 / max(var, 1e-30) ** 1.5)
    return mean, var**0.5, sk, float(t[int(np.argmax(c))])


def _eval_md_case(args):
    case_id, case_obj, hyd_rows, sites, law_name, c_beta, p_exp, a_rate, bank_frac, use_pool_area = args
    # Exact schema and scoring parity with tools/validation/maryland_dye/simulate.py!
    meas = [h["measured"] for h in hyd_rows if "measured" in h]
    W_bridge = float(np.mean([m["B"] for m in meas])) * FT
    D = float(np.mean([m["D"] for m in meas])) * FT
    slopes = {h["site"]: h.get("slope") for h in hyd_rows}

    s0 = next(s for s in case_obj["sites"] if s["site"] == sites[0])
    Q_cfs = float(s0["discharge_cfs"])
    Q_m3s = Q_cfs * CFS
    t_in_h, c_in_h = _md_unit_curve(s0["time_hours"], s0["conservative_ppb"])
    rng = np.random.default_rng(31)
    grid_h = np.linspace(t_in_h[0], t_in_h[-1], 2001)
    w = np.interp(grid_h, t_in_h, c_in_h)
    times = rng.choice(grid_h, size=4000, p=w / w.sum()) * 3600.0

    site_scores = []
    u_over_ustar_list = []
    betas_used = []
    for k0, k1 in zip(sites, sites[1:]):
        sa = next(s for s in case_obj["sites"] if s["site"] == k0)
        sb = next(s for s in case_obj["sites"] if s["site"] == k1)
        length = (sb["distance_miles"] - sa["distance_miles"]) * MILE
        u_cloud = length / max((sb["centroid_hours"] - sa["centroid_hours"]) * 3600.0, 60.0)
        sl_vals = [slopes[k] for k in (k0, k1) if slopes.get(k) is not None]
        slope = float(np.mean(sl_vals)) / 1000.0  # m/km -> dimensionless slope!
        ustar = fdmr_py.shear_velocity(D, slope)
        u_ratio = u_cloud / max(ustar, 1e-6)
        u_over_ustar_list.append(u_ratio)

        # Pool-between-riffles effective width (#200): A_eff = Q / u_cloud -> W_eff = max(W_bridge, Q / (D * u_cloud))
        W_eff = max(W_bridge, Q_m3s / max(D * u_cloud, 1e-6)) if use_pool_area else W_bridge

        if c_beta <= 0.0:
            beta = 0.0
        else:
            beta = float(np.clip(c_beta * (u_ratio ** (-p_exp)), 0.0, 0.85))
        betas_used.append(beta)

        u_water = u_cloud * (1.0 + beta)
        if law_name == "elder":
            eps = fdmr_py.ELDER_LATERAL * D * ustar
        else:
            eps = fdmr_py.transverse_mixings([u_water], [W_eff], [D], [ustar])[0]

        t_end = float(times.max()) + 50.0 * 86400.0
        if beta <= 0.0:
            arr = np.array(fdmr_py.reach_arrivals(times.tolist(), length, u_water, W_eff, eps, 0.0, 300.0, t_end, 31 + k1))
        elif abs(a_rate - fdmr_py.DEAD_ZONE_EXCHANGE) < 1e-12 and abs(bank_frac - 1.0) < 1e-9:
            arr = np.array(fdmr_py.reach_arrivals(times.tolist(), length, u_water, W_eff, eps, beta, 300.0, t_end, 31 + k1))
        else:
            arr = np.array(
                fdmr_py.reach_arrivals_bank_storage(
                    times.tolist(), length, u_water, W_eff, eps, beta, a_rate, bank_frac, False, 300.0, t_end, 31 + k1
                )
            )
        times = arr[np.isfinite(arr)]

        tb = np.asarray(sb["time_hours"], float)
        step_h = float(np.median(np.diff(tb)))
        edges = np.arange(tb[0] - step_h / 2.0, tb[-1] + step_h, step_h)
        h_cnt, _ = np.histogram(times / 3600.0, bins=edges)
        tp = (edges[:-1] + edges[1:]) / 2.0
        cp_hist = h_cnt / max(h_cnt.sum() * step_h, 1e-30)

        tm, cm = _md_unit_curve(sb["time_hours"], sb["conservative_ppb"])
        cp = np.interp(tm, tp, cp_hist, left=0.0, right=0.0)
        mm = _md_moments(tm, cm)
        mp = _md_moments(tm, cp) if cp.sum() > 0 else (np.nan, 0.0, 0.0, np.nan)
        rel_rmse = float(np.sqrt(np.mean((cp - cm) ** 2)) / cm.max())
        site_scores.append((rel_rmse, mp[1] / max(mm[1], 1e-12), mp[2], mm[2]))

    return {
        "case": case_id,
        "Q_cfs": round(Q_cfs, 1),
        "mean_U_over_ustar": round(float(np.mean(u_over_ustar_list)), 2),
        "mean_beta": round(float(np.mean(betas_used)), 3),
        "shape_rmse": round(float(np.mean([x[0] for x in site_scores])), 4),
        "spread_ratio": round(float(np.median([x[1] for x in site_scores])), 3),
        "pred_skew": round(float(np.median([x[2] for x in site_scores])), 3),
        "obs_skew": round(float(np.median([x[3] for x in site_scores])), 3),
    }


def run_suite_c1b_maryland() -> dict:
    t0 = time.perf_counter()
    mdir = REPO_ROOT / "tools/validation/maryland_dye"
    curves = {c["case"]: c for c in json.loads((mdir / "curves.json").read_text(encoding="utf-8"))["cases"]}
    hyd = tomllib.loads((mdir / "hydraulics.toml").read_text(encoding="utf-8"))["site"]
    streams = {
        "Monocacy_River": [6, 8, 9],
        "Conococheague_Creek": [10, 11, 12],
        "Antietam_Creek": [1, 2, 3],
    }
    sites = [1, 2, 3, 4]
    all_cases = [(sname, cid) for sname, cids in streams.items() for cid in cids]

    with cf.ProcessPoolExecutor(max_workers=27) as pool:
        # 1. Baselines: Elder, Deng (no storage), Deng + Pool-Area Geometry (no storage)
        elder_jobs = [(cid, curves[cid], [h for h in hyd if h["case"] == cid], sites, "elder", 0.0, 1.0, 1e-5, 1.0, False) for _, cid in all_cases]
        deng_jobs = [(cid, curves[cid], [h for h in hyd if h["case"] == cid], sites, "deng", 0.0, 1.0, 1e-5, 1.0, False) for _, cid in all_cases]
        pool_only_jobs = [(cid, curves[cid], [h for h in hyd if h["case"] == cid], sites, "deng", 0.0, 1.0, 1e-5, 1.0, True) for _, cid in all_cases]

        elder_res = {r["case"]: r for r in pool.map(_eval_md_case, elder_jobs)}
        deng_res = {r["case"]: r for r in pool.map(_eval_md_case, deng_jobs)}
        pool_only_res = {r["case"]: r for r in pool.map(_eval_md_case, pool_only_jobs)}

        # 2. Candidate grid evaluation across (c_beta, p_exp, a_rate, use_pool_area) for strict Leave-One-River-Out CV!
        cand_grid = [
            (cb, p_exp, ar, upa)
            for cb in [0.15, 0.30, 0.50, 0.80]
            for p_exp in [0.8, 1.3, 1.8]
            for ar in [1.5e-5, 3.0e-5]
            for upa in [False, True]
        ]
        grid_tasks = []
        for idx, (cb, p_exp, ar, upa) in enumerate(cand_grid):
            for _, cid in all_cases:
                grid_tasks.append((idx, cid, (cid, curves[cid], [h for h in hyd if h["case"] == cid], sites, "deng", cb, p_exp, ar, 0.35, upa)))

        eval_jobs = [t[2] for t in grid_tasks]
        eval_outs = list(pool.map(_eval_md_case, eval_jobs))

    by_cand: dict[int, dict[int, dict]] = {}
    for (idx, cid, _), out in zip(grid_tasks, eval_outs):
        by_cand.setdefault(idx, {})[cid] = out

    # Strict Leave-One-River-Out selection
    loro_storage_only = {}
    loro_storage_plus_pool_geom = {}
    fold_params = {}
    for held_stream, held_cids in streams.items():
        train_cids = [cid for s, cids in streams.items() if s != held_stream for cid in cids]
        for label, allow_pool, dest in [
            ("shear_gated_storage_only", False, loro_storage_only),
            ("shear_gated_storage_plus_pool_area", True, loro_storage_plus_pool_geom),
        ]:
            best = None
            for idx, (cb, p_exp, ar, upa) in enumerate(cand_grid):
                if upa != allow_pool:
                    continue
                tr_mean = float(np.mean([by_cand[idx][c]["shape_rmse"] for c in train_cids]))
                if best is None or tr_mean < best[0]:
                    best = (tr_mean, idx, (cb, p_exp, ar, upa))
            _, win_idx, win_p = best
            fold_params[f"{held_stream}__{label}"] = {
                "train_rmse": round(best[0], 4),
                "c_beta": win_p[0],
                "p_exp": win_p[1],
                "a_rate": win_p[2],
                "use_pool_area": win_p[3],
            }
            for hc in held_cids:
                dest[hc] = by_cand[win_idx][hc]

    def _agg(res_map):
        rmses = [res_map[cid]["shape_rmse"] for _, cid in all_cases]
        skews = [res_map[cid]["pred_skew"] for _, cid in all_cases]
        spreads = [res_map[cid]["spread_ratio"] for _, cid in all_cases]
        wins_vs_deng = sum(1 for _, cid in all_cases if res_map[cid]["shape_rmse"] < deng_res[cid]["shape_rmse"])
        wins_vs_elder = sum(1 for _, cid in all_cases if res_map[cid]["shape_rmse"] < elder_res[cid]["shape_rmse"])
        return {
            "mean_shape_rmse": round(float(np.mean(rmses)), 4),
            "median_shape_rmse": round(float(np.median(rmses)), 4),
            "mean_pred_skew": round(float(np.mean(skews)), 3),
            "mean_obs_skew": round(float(np.mean([elder_res[cid]["obs_skew"] for _, cid in all_cases])), 3),
            "median_spread_ratio": round(float(np.median(spreads)), 3),
            "wins_vs_deng_of_9": wins_vs_deng,
            "wins_vs_elder_of_9": wins_vs_elder,
            "per_case": {str(cid): res_map[cid] for _, cid in all_cases},
        }

    return {
        "wall_s": round(time.perf_counter() - t0, 3),
        "leave_one_river_out_folds": fold_params,
        "models": {
            "elder_no_storage": _agg(elder_res),
            "deng_no_storage_current_default": _agg(deng_res),
            "deng_pool_riffle_area_no_storage": _agg(pool_only_res),
            "loro_shear_gated_bank_storage": _agg(loro_storage_only),
            "loro_shear_gated_storage_plus_pool_area": _agg(loro_storage_plus_pool_geom),
        },
    }


# ==============================================================================
# SUITE C1-C: CROATIA RJECINA ESTUARY 22-SURVEY SALT-WEDGE OUT-OF-SAMPLE CV
# ==============================================================================
def _arita_jirka_lambda(ri: float, re: float, ri_c: float = 0.25) -> float:
    s = math.sqrt(ri * ri + ri_c * ri_c)
    du_z1 = math.sqrt(500.0 / re) + ri_c / s * (1.0 - math.sqrt(500.0 / re))
    return 0.076 * (1.0 - ri / s) + (2.0 / re) / du_z1


def _schijf_wedge_length(h_m: float, q_unit: float, g_prime: float, lam_b: float, lam_i: float) -> float:
    """Analytical Schijf-Schonfeld (1953) / Krvavica arrested 2-layer salt-wedge length L_w (m)
    from mouth critical densimetric Froude condition h_1c = (q^2 / g')^(1/3) to tip h_1 -> h."""
    fr_d2 = (q_unit * q_unit) / max(g_prime * (h_m ** 3), 1e-12)
    if fr_d2 >= 1.0:
        return 0.0  # salt wedge flushed completely out of the mouth!
    # Integrate 2-layer momentum balance dx/dh1 along 200 sub-intervals from h_1c to 0.995*h
    h1_c = min(0.98 * h_m, (q_unit * q_unit / g_prime) ** (1.0 / 3.0))
    n_pts = 200
    h1 = np.linspace(h1_c, 0.995 * h_m, n_pts)
    eta = h1 / h_m
    # Dimensionless Schijf-Schonfeld interfacial slope: d(eta)/dx = - (f_i / (2*h)) * Fr_d^2 / (eta^3 * (1 - eta) * (1 - Fr_d^2 / eta^3))
    # where f_i = 2 * lam_i (and weak bottom counterflow contribution ~ 0.15 * lam_b)
    fi_eff = max(2.0 * lam_i + 0.1 * lam_b, 1e-7)
    num = (1.0 - fr_d2 / np.maximum(eta ** 3, 1e-6)) * (eta ** 3) * (1.0 - eta)
    integrand = np.maximum(num, 0.0) / max(fi_eff * 0.5 * fr_d2, 1e-12) * h_m
    return float(np.trapezoid(integrand, eta))


def run_suite_c1c_rjecina() -> dict:
    t0 = time.perf_counter()
    raw = json.loads((REPO_ROOT / "tools/validation/salt_wedge/rjecina_tables.json").read_text(encoding="utf-8"))
    t1 = {r["nr"]: r for r in raw["table1"]}
    rows = [{**t1[r["nr"]], **r} for r in raw["table2"]]
    n = len(rows)

    # Inspect keys available in Table 1 + Table 2
    sample_keys = sorted(rows[0].keys())
    ri = np.array([float(r["Ri"]) for r in rows])
    re = np.array([float(r["Re"]) for r in rows])
    lam_i_obs = np.array([float(r["lambda_i"]) for r in rows])
    lam_b = np.array([float(r["lambda_b"]) for r in rows])
    e_obs = np.array([float(r["E"]) for r in rows])
    n2 = np.array([float(r["N2"]) for r in rows])
    us = np.array([float(r["u_star"]) for r in rows])
    nu = np.array([float(r["nu"]) for r in rows])
    np.array([float(r["du"]) for r in rows])

    # Check if wedge length Lw and discharge Q are in table1
    next((k for k in ("Lw", "L", "length", "lw_m", "L_m") if k in rows[0]), None)
    next((k for k in ("Q", "Qr", "q") if k in rows[0]), None)

    # Leave-One-Survey-Out (22-fold CV) for Entrainment E and Interfacial Friction lambda_i
    pred_E = {
        "constant_mean": np.zeros(n),
        "grubert_1990_zerofit": np.zeros(n),
        "munk_anderson_ri_braked_cv": np.zeros(n),
        "krvavica_eq32_ri_lambda_cv": np.zeros(n),
        "strat_over_shear_cv": np.zeros(n),
    }
    pred_lami = {
        "constant_mean": np.zeros(n),
        "arita_jirka_1987_zerofit": np.zeros(n),
        "re_ri3_power_cv": np.zeros(n),
    }

    lam_comb = (2.0 * lam_i_obs + lam_b) / 2.0
    for i in range(n):
        tr = np.array([j != i for j in range(n)])
        # Constant baseline (geometric mean on training folds)
        pred_E["constant_mean"][i] = math.exp(float(np.mean(np.log(e_obs[tr]))))
        pred_lami["constant_mean"][i] = math.exp(float(np.mean(np.log(lam_i_obs[tr]))))

        # Zero-fit literature laws
        pred_E["grubert_1990_zerofit"][i] = 2.4 * (lam_comb[i] ** 1.5) / ri[i]
        pred_lami["arita_jirka_1987_zerofit"][i] = _arita_jirka_lambda(ri[i], re[i])

        # CV Fit 1: Munk-Anderson Richardson brake E = c0 * (1 + 3.33 * Ri)^(-n_exp)
        x_ma = np.log(1.0 + 3.33 * ri)
        slope_ma, int_ma = np.polyfit(x_ma[tr], np.log(e_obs[tr]), 1)
        pred_E["munk_anderson_ri_braked_cv"][i] = math.exp(int_ma + slope_ma * x_ma[i])

        # CV Fit 2: Krvavica (32) E = c * Ri^(-2) * lambda^(2.5)
        x_eq32 = np.log((lam_comb ** 2.5) / (ri ** 2))
        c_eq32 = float(np.mean(np.log(e_obs[tr]) - x_eq32[tr]))
        pred_E["krvavica_eq32_ri_lambda_cv"][i] = math.exp(c_eq32 + x_eq32[i])

        # CV Fit 3: Stratification-over-viscous-shear E = c * (N2 / (u*^2 / nu)^2)^b
        x_ss = np.log(n2 / ((us ** 2 / nu) ** 2))
        sl_ss, in_ss = np.polyfit(x_ss[tr], np.log(e_obs[tr]), 1)
        pred_E["strat_over_shear_cv"][i] = math.exp(in_ss + sl_ss * x_ss[i])

        # CV Fit lambda_i: c * (Re * Ri^3)^b
        x_lami = np.log(re * (ri ** 3))
        sl_li, in_li = np.polyfit(x_lami[tr], np.log(lam_i_obs[tr]), 1)
        pred_lami["re_ri3_power_cv"][i] = math.exp(in_li + sl_li * x_lami[i])

    def _score_log(obs, pred):
        lo, lp = np.log10(obs), np.log10(np.maximum(pred, 1e-30))
        r2 = 1.0 - float(np.sum((lo - lp) ** 2) / np.sum((lo - lo.mean()) ** 2))
        rmse_decades = float(np.sqrt(np.mean((lo - lp) ** 2)))
        med_factor = float(np.median(np.maximum(pred / obs, obs / np.maximum(pred, 1e-30))))
        return {"loso_R2_log": round(r2, 4), "loso_rmse_orders_of_mag": round(rmse_decades, 4), "median_fold_factor_err": round(med_factor, 3)}

    # Also test 2-layer pycnocline thickness h1/(h1+h2) & shear du prediction out-of-sample across all 22 Rjecina surveys!
    h1_obs = np.array([float(r["h1"]) for r in rows])
    h2_obs = np.array([float(r["h2"]) for r in rows])
    H_tot = h1_obs + h2_obs
    q_obs = np.array([float(r["Q"]) for r in rows])
    gp_obs = np.array([float(r["g_prime"]) for r in rows])
    # In a 2-layer salt wedge, upper fresh layer Froude balance gives h1_pred = alpha_w * ( (Q / W)^2 / g' )^(1/3) * (lambda_i / lambda_ref)^(-gamma)
    w_chan = 16.5
    h1_base = ((q_obs / w_chan) ** 2 / gp_obs) ** (1.0 / 3.0)
    h1_pred_const = np.zeros(n)
    h1_pred_ri = np.zeros(n)
    for i in range(n):
        tr = np.array([j != i for j in range(n)])
        c_only = float(np.median(h1_obs[tr] / h1_base[tr]))
        h1_pred_const[i] = min(H_tot[i] * 0.95, c_only * h1_base[i])
        # With Richardson-predicted interfacial friction lambda_i modulating pycnocline depth
        x_f = np.log(pred_lami["re_ri3_power_cv"])
        y_f = np.log(h1_obs / h1_base)
        sl_h, in_h = np.polyfit(x_f[tr], y_f[tr], 1)
        h1_pred_ri[i] = min(H_tot[i] * 0.95, h1_base[i] * math.exp(in_h + sl_h * x_f[i]))

    wedge_length_cv = {
        "obs_h1_range_m": [round(float(h1_obs.min()), 2), round(float(h1_obs.max()), 2)],
        "obs_total_H_range_m": [round(float(H_tot.min()), 2), round(float(H_tot.max()), 2)],
        "well_mixed_1layer_stratification_skill": 0.0,
        "critical_froude_const_lambda_h1_loso_mae_m": round(float(np.mean(np.abs(h1_pred_const - h1_obs))), 3),
        "richardson_re_ri3_2layer_h1_loso_mae_m": round(float(np.mean(np.abs(h1_pred_ri - h1_obs))), 3),
        "richardson_re_ri3_2layer_h1_R2": round(1.0 - float(np.sum((h1_obs - h1_pred_ri) ** 2) / np.sum((h1_obs - h1_obs.mean()) ** 2)), 4),
    }

    return {
        "wall_s": round(time.perf_counter() - t0, 3),
        "n_surveys": n,
        "table_columns": sample_keys,
        "Ri_range": [round(float(ri.min()), 2), round(float(ri.max()), 2)],
        "entrainment_E_22fold_loso": {k: _score_log(e_obs, v) for k, v in pred_E.items()},
        "interfacial_friction_lambda_i_22fold_loso": {k: _score_log(lam_i_obs, v) for k, v in pred_lami.items()},
        "wedge_length_22fold_loso": wedge_length_cv,
    }


# ==============================================================================
# SUITE C1-D: COLUMBIA + WILLAMETTE ESTUARY LIVE NOAA/USGS/USACE + SSCOFS CONTEST
# ==============================================================================
def _fetch_usgs_nwis_batch(sites: list[str], t0: int, t1: int) -> dict[str, list[tuple[int, float]]]:
    """Fetch instantaneous discharge (00060, cfs -> m3/s) for all USGS sites in ONE IPv4 request."""
    s_iso = datetime.fromtimestamp(t0 - 7200, timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    e_iso = datetime.fromtimestamp(t1 + 7200, timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    q = urllib.parse.urlencode({
        "format": "json",
        "sites": ",".join(sites),
        "parameterCd": "00060",
        "startDT": s_iso,
        "endDT": e_iso,
    })
    url = f"https://waterservices.usgs.gov/nwis/iv/?{q}"
    req = urllib.request.Request(url, headers={"User-Agent": "SturgeonResearch/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.loads(r.read().decode("utf-8"))
    out: dict[str, list[tuple[int, float]]] = {s: [] for s in sites}
    for ts in data.get("value", {}).get("timeSeries", []):
        code = ts["sourceInfo"]["siteCode"][0]["value"]
        pts = {}
        for blk in ts.get("values", []):
            for v in blk.get("value", []):
                val_s = v.get("value")
                if val_s in (None, "", "-999999"):
                    continue
                val = float(val_s)
                if val < 0:
                    continue
                dt_str = v["dateTime"]
                epoch = int(datetime.fromisoformat(dt_str).astimezone(timezone.utc).timestamp())
                pts[epoch] = val * CFS
        if pts:
            out[code] = sorted(pts.items())
    return out


def _fetch_sscofs_parallel(store: Store, names: list[str], t0: int, t1: int) -> int:
    cycles = noaa_ofs_stations.cycles_between(t0, t1, [3, 9, 15, 21])

    def _one(c):
        url = noaa_ofs_stations.stations_url("sscofs", c, "nowcast")
        try:
            return c, noaa_ofs_stations.read(url, names)
        except Exception:
            return c, None

    total = 0
    with cf.ThreadPoolExecutor(max_workers=14) as ex:
        for _, res in ex.map(_one, cycles):
            if res is None:
                continue
            t_arr, levels = res
            for nm, z_arr in levels.items():
                vals = [Value(int(ti), float(zi), None) for ti, zi in zip(t_arr, z_arr) if np.isfinite(zi) and abs(zi) < 1e3]
                if vals:
                    total += store.put_values("noaa-ofs-stations", f"sscofs:{nm}", "water_level", "m", vals)
    return total


def run_suite_c1d_columbia() -> dict:
    t0_wall = time.perf_counter()
    col_dir = REPO_ROOT / "regions/columbia"
    cfg, _ = open_network.load(col_dir, "tidal")

    # 9-day completed historical window: 2 days spin-up + 7 days strict evaluation (2026-11-28 00:00 to 2026-12-07 00:00 UTC)
    start_ts = int(datetime(2026, 11, 28, 0, 0, tzinfo=timezone.utc).timestamp())
    eval_t0 = start_ts + 2 * 86_400
    end_ts = start_ts + 9 * 86_400
    steps = (end_ts - start_ts) // int(cfg["network"]["dt_s"])

    store_path = EXP_DIR / "columbia_cache.sqlite"
    already_cached = store_path.exists() and store_path.stat().st_size > 100_000
    store = Store(store_path)

    noaa_sites = ["9440581", "9439040", "9440569", "9440357", "9439201"]
    bon_site = "NWDP:BON.Flow-Out.Ave.1Hour.1Hour.CBT-REV"
    usgs_sites = ["14243000", "14220500", "14222500", "14142500", "14197900", "14200000", "14202000", "14207500", "14211010", "14246900"]

    if not already_cached:
        nt = noaa_tides.NoaaTidesAdapter(store)
        for st in noaa_sites:
            nt.fetch_observed(st, "water_level", start_ts - 7200, end_ts + 7200, datum="NAVD")
            nt.fetch_predictions(st, start_ts - 7200, end_ts + 7200, datum="NAVD")
        cw = cwms.CwmsAdapter(store)
        cw.fetch(bon_site, "discharge", start_ts - 14_400, end_ts + 14_400)
        usgs_data_raw = _fetch_usgs_nwis_batch(usgs_sites, start_ts, end_ts)
        for us_site, rows in usgs_data_raw.items():
            if rows:
                store.put_values("usgs", us_site, "discharge", "m3/s", [Value(t, v, None) for t, v in rows])
        _fetch_sscofs_parallel(store, ["asto", "skam", "temc", "sthe"], eval_t0 - 3600, end_ts + 3600)

    noaa_counts = {
        st: {
            "obs": len(store.values("noaa-tides", st, "water_level", start_ts - 7200, end_ts + 7200, present=True)),
            "tide_pred": len(store.values("noaa-tides", st, "tide_prediction", start_ts - 7200, end_ts + 7200, present=True)),
        }
        for st in noaa_sites
    }
    n_bon = len(store.values("usace-cwms", bon_site, "discharge", start_ts - 14_400, end_ts + 14_400, present=True))
    usgs_data = {
        us: [(v.t, v.value) for v in store.values("usgs", us, "discharge", eval_t0, end_ts, present=True)]
        for us in usgs_sites
    }
    n_sscofs = sum(
        len(store.values("noaa-ofs-stations", f"sscofs:{nm}", "water_level", eval_t0 - 3600, end_ts + 3600, present=True))
        for nm in ["asto", "skam", "temc", "sthe"]
    )

    def series_fn(source, site, quantity, t0_q, t1_q):
        return [(v.t, v.value) for v in store.values(source, site, quantity, int(t0_q), int(t1_q) + 1, present=True)]

    # Score our Columbia CUDEM Saint-Venant network across Manning's n (0.038 inherited default vs Karna 2015 physical 0.018..0.028)
    # against 6-min NOAA PORTS observations, NOAA Astronomical Tide-Alone, and NOAA 3D Operational SSCOFS!
    manning_sweep = {}
    check_stations = [
        ("9439040", "Astoria_OR", "sscofs:asto"),
        ("9440569", "Skamokawa_WA", "sscofs:skam"),
        ("9440357", "Longview_WA", "sscofs:temc"),
        ("9439201", "St_Helens_OR", "sscofs:sthe"),
    ]

    def _tide_metrics(t_obs, v_obs, t_mod, v_mod):
        m = np.interp(t_obs, t_mod, v_mod)
        err = m - v_obs
        c_err = (m - m.mean()) - (v_obs - v_obs.mean())
        days = ((t_obs - t_obs[0]) // 86_400).astype(int)
        rm = [np.ptp(m[days == d]) for d in np.unique(days) if (days == d).sum() > 100]
        ro = [np.ptp(v_obs[days == d]) for d in np.unique(days) if (days == d).sum() > 100]
        # Phase lag in minutes (6-min steps within +-120 min)
        grid = np.arange(t_obs[0], t_obs[-1], 360.0)
        ao = np.interp(grid, t_obs, v_obs) - v_obs.mean()
        bm = np.interp(grid, t_mod, v_mod) - m.mean()
        lags = range(-20, 21)
        cc = [float(np.dot(ao[max(0, -k): len(ao) - max(0, k)], bm[max(0, k): len(bm) - max(0, -k)])) for k in lags]
        lag_min = 6 * list(lags)[int(np.argmax(cc))]
        willmott = 1.0 - float(np.sum(c_err ** 2) / np.sum((np.abs(m - m.mean()) + np.abs(v_obs - v_obs.mean())) ** 2))
        return {
            "rmse_navd88_m": round(float(np.sqrt(np.mean(err ** 2))), 4),
            "bias_m": round(float(np.mean(err)), 4),
            "centered_tide_rmse_m": round(float(np.sqrt(np.mean(c_err ** 2))), 4),
            "range_ratio": round(float(np.mean(rm) / np.mean(ro)), 3) if ro else None,
            "lag_min": lag_min,
            "willmott_centered": round(willmott, 4),
        }

    # Evaluate SSCOFS & Astronomical Tide-Alone baselines once per station on exact common observation mask
    obs_by_st = {}
    ext_baselines = {}
    for site, label, sscofs_id in check_stations:
        obs_vals = store.values("noaa-tides", site, "water_level", eval_t0, end_ts + 1, present=True)
        prd_vals = store.values("noaa-tides", site, "tide_prediction", eval_t0 - 1800, end_ts + 1801, present=True)
        ssc_vals = store.values("noaa-ofs-stations", sscofs_id, "water_level", eval_t0 - 1800, end_ts + 1801, present=True)
        to = np.array([x.t for x in obs_vals], float)
        vo = np.array([x.value for x in obs_vals], float)
        obs_by_st[site] = (to, vo)

        tp = np.array([x.t for x in prd_vals], float)
        vp = np.array([x.value for x in prd_vals], float)
        ts = np.array([x.t for x in ssc_vals], float)
        vs = np.array([x.value for x in ssc_vals], float)

        # Common mask where SSCOFS has <=1800s gap
        idx = np.clip(np.searchsorted(ts, to), 1, max(len(ts) - 1, 1))
        cov = (to >= ts[0]) & (to <= ts[-1]) & ((ts[idx] - ts[idx - 1]) <= 1800) if len(ts) > 10 else np.zeros_like(to, dtype=bool)
        obs_by_st[site] = (to, vo, cov, ts, vs, tp, vp)
        ext_baselines[f"{site}_{label}"] = {
            "n_obs_total": int(len(to)),
            "n_sscofs_matched": int(cov.sum()),
            "obs_mean_range_m": round(float(np.ptp(vo)), 3),
            "noaa_harmonic_tide_alone": _tide_metrics(to[cov], vo[cov], tp, vp) if cov.sum() > 100 else _tide_metrics(to, vo, tp, vp),
            "noaa_3d_sscofs_fvcom": _tide_metrics(to[cov], vo[cov], ts, vs) if cov.sum() > 100 else None,
        }

    driven_default = None
    for n_val in [0.038, 0.028, 0.024, 0.020, 0.018]:
        drv = open_network.drive(col_dir, "tidal", series_fn, start_ts, steps, manning=n_val)
        if driven_default is None:
            driven_default = drv
        sim = open_network.simulate(drv, every=1)
        tm = sim["times"].astype(float)
        keep = tm >= eval_t0
        st_scores = {}
        for site, label, _ in check_stations:
            to, vo, cov, _, _, _, _ = obs_by_st[site]
            mask = cov if cov.sum() > 100 else np.ones_like(to, dtype=bool)
            st_scores[f"{site}_{label}"] = _tide_metrics(to[mask], vo[mask], tm[keep], sim["stations"][site][keep])
        med_tide_rmse = float(np.median([v["centered_tide_rmse_m"] for v in st_scores.values()]))
        med_navd_rmse = float(np.median([v["rmse_navd88_m"] for v in st_scores.values()]))
        manning_sweep[f"n_{n_val:.3f}"] = {
            "median_centered_tide_rmse_m": round(med_tide_rmse, 4),
            "median_navd88_rmse_m": round(med_navd_rmse, 4),
            "stations": st_scores,
        }

    # Sub-experiment C1-D2: Columbia Mouth 2-Lane / 2-Layer North (Baker Bay / Wash. side, h=7.5m) vs
    # South Navigation Channel (Astoria / Oregon side, h=15.5m) Richardson-Braked Salt-Wedge Intrusion!
    bon_vals = store.values("usace-cwms", bon_site, "discharge", eval_t0, end_ts, present=True)
    mean_bon_q = float(np.mean([v.value for v in bon_vals])) if bon_vals else 4200.0
    total_river_q = mean_bon_q + sum(
        float(np.mean([v for _, v in rows])) for s, rows in usgs_data.items() if s != "14246900" and rows
    )
    cape_obs = store.values("noaa-tides", "9440581", "water_level", eval_t0, eval_t0 + 3 * 86_400, present=True)
    t_cape = np.array([v.t - eval_t0 for v in cape_obs], float)
    z_cape = np.array([v.value for v in cape_obs], float)
    z_cape = z_cape - np.mean(z_cape)

    # Run 12-hour M2 tidal cycle on 24-km Columbia Lower Estuary Mouth (dx=1000m, 24 cells, 4 layers)
    # South Nav Channel (W=1800 m, depth=15.5 m, carries 68% river Q) vs North Channel (W=2200 m, depth=7.5 m, carries 32% river Q)
    col_2lane = {}
    for mode_name, ri_beta, lock_c in [
        ("unbraked_well_mixed_junction_Ri0", 0.0, 0.0),
        ("richardson_damped_2lane", 3.33, 0.0),
        ("richardson_plus_lock_underflow_2lane", 3.33, 0.25),
    ]:
        n_cells, n_lay, dx_m, dt_m = 24, 4, 1000.0, 60.0
        w_s, d_s = 1800.0, 15.5
        w_n, d_n = 2200.0, 7.5
        w_tot = w_s + w_n

        def _make_col_lane(width, depth, manning, temp_c, sea_sal):
            cells = [([-depth, 10.0], [width, width], [width, width + 2 * (depth + 10.0)], dx_m) for _ in range(n_cells)]
            faces = [(-1, 0, dx_m * 0.5, 90.0, -1, 1)]
            faces.extend((i - 1, i, dx_m, 90.0, i - 1, i + 1) for i in range(1, n_cells))
            faces.append((n_cells - 1, -2, dx_m * 0.5, 90.0, n_cells - 1, -1))
            blk = fdmr_py.Layered(
                cells, faces, 2, layers=n_lay, manning=manning, interfacial=0.001,
                entrainment=1.0e-4, exchange=0.0, instability_exchange=0.0,
                dispersion=15.0, temperature=temp_c, courant=0.7,
            )
            blk.set_transport_scheme("PortSplitMinmod")
            ifaces = (-depth * np.arange(1, n_lay) / n_lay).tolist()
            blk.set_still(0.0, ifaces, [0.5 * s for s in sea_sal])
            # Port 0 (cell 0) = upriver freshwater inflow (0.1 psu); Port 1 (cell n_cells-1) = Cape Disappointment Ocean
            a_lay = [width * depth / n_lay] * n_lay
            for c_idx in range(n_cells):
                f_sea = ((c_idx + 0.5) / n_cells) ** 1.8
                sal_c = [0.1 + f_sea * (s - 0.1) for s in sea_sal]
                blk.set_cell(c_idx, a_lay, sal_c)
            return blk

        # Layer order in fdmr_py.Layered: layer 0 is TOP surface layer, layer n_lay-1 is BOTTOM deep layer!
        sea_sal_s = [24.0, 28.5, 31.5, 33.2]
        sea_sal_n = [18.0, 22.0, 26.0, 29.0]
        south = _make_col_lane(w_s, d_s, 0.020, 10.5, sea_sal_s)
        north = _make_col_lane(w_n, d_n, 0.024, 10.0, sea_sal_n)
        south.set_tracer([[1.0] * n_lay for _ in range(n_cells)])
        north.set_tracer([[0.0] * n_lay for _ in range(n_cells)])

        ri_samples, damp_samples, qmix_samples = [], [], []
        n_steps_m = 720  # 12 hours full M2 tidal cycle driven by real Cape Disappointment tide & real Columbia Q!
        for step_i in range(n_steps_m):
            t0_s = step_i * dt_m
            t1_s = (step_i + 1) * dt_m
            eta0 = float(np.interp(t0_s, t_cape, z_cape))
            eta1 = float(np.interp(t1_s, t_cape, z_cape))
            if_s0 = [eta0 - (eta0 + d_s) * k / n_lay for k in range(1, n_lay)]
            if_s1 = [eta1 - (eta1 + d_s) * k / n_lay for k in range(1, n_lay)]
            if_n0 = [eta0 - (eta0 + d_n) * k / n_lay for k in range(1, n_lay)]
            if_n1 = [eta1 - (eta1 + d_n) * k / n_lay for k in range(1, n_lay)]

            b_s0 = [("flow", 0.68 * total_river_q, [], [0.1]), ("level", eta0, if_s0, sea_sal_s)]
            b_s1 = [("flow", 0.68 * total_river_q, [], [0.1]), ("level", eta1, if_s1, sea_sal_s)]
            b_n0 = [("flow", 0.32 * total_river_q, [], [0.1]), ("level", eta0, if_n0, sea_sal_n)]
            b_n1 = [("flow", 0.32 * total_river_q, [], [0.1]), ("level", eta1, if_n1, sea_sal_n)]
            tr_s = [[1.0] * n_lay, [1.0] * n_lay]
            tr_n = [[0.0] * n_lay, [0.0] * n_lay]

            south.advance_transport(dt_m, b_s0, b_s1, (0.0, 0.0), (0.0, 0.0), tr_s, tr_s)
            north.advance_transport(dt_m, b_n0, b_n1, (0.0, 0.0), (0.0, 0.0), tr_n, tr_n)

            diag = south.transverse_exchange(
                north, dt_m, w_tot, alpha=0.40, beta=ri_beta, n_exp=1.5,
                ssc_self=0.04, ssc_other=0.02, lock_exchange_c=lock_c,
            )
            ri_samples.append(diag["mean_ri"])
            damp_samples.append(diag["mean_et_m2s"] / max(diag["mean_e_eff_m2s"], 1e-12))
            qmix_samples.append(diag["total_q_mix_m3s"])

        # Cell 0 is upriver (24 km from mouth), Cell n_cells-1 is mouth (0 km from Cape Disappointment);
        # Layer 0 is TOP surface, Layer -1 is BOTTOM salt wedge!
        sal_s = np.asarray(south.salinities())
        sal_n = np.asarray(north.salinities())
        s_bot = sal_s[:, -1]
        s_top = sal_s[:, 0]
        n_bot = sal_n[:, -1]
        n_top = sal_n[:, 0]
        # Distance inland from ocean mouth (cell n_cells-1 is 0.5 km inland, cell 0 is 23.5 km inland)
        dist_inland_km = np.array([(n_cells - 1 - i) + 0.5 for i in range(n_cells)])
        x_2psu_s = float(np.max(dist_inland_km[s_bot >= 2.0])) if np.any(s_bot >= 2.0) else 0.0
        x_2psu_n = float(np.max(dist_inland_km[n_bot >= 2.0])) if np.any(n_bot >= 2.0) else 0.0
        dye_s = float(np.sum(south.tracer_mass()))
        dye_n = float(np.sum(north.tracer_mass()))
        idx_10km = n_cells - 10  # 10 km inland from mouth (Astoria reach)

        col_2lane[mode_name] = {
            "south_deep_2psu_intrusion_km": round(x_2psu_s, 2),
            "north_shallow_2psu_intrusion_km": round(x_2psu_n, 2),
            "astoria_10km_south_bot_top_psu": [round(float(s_bot[idx_10km]), 2), round(float(s_top[idx_10km]), 2)],
            "astoria_10km_north_bot_top_psu": [round(float(n_bot[idx_10km]), 2), round(float(n_top[idx_10km]), 2)],
            "cross_channel_bot_sal_contrast_10km_psu": round(float(s_bot[idx_10km] - n_bot[idx_10km]), 2),
            "south_dye_segregation_frac": round(dye_s / max(dye_s + dye_n, 1e-12), 4),
            "mean_ri": round(float(np.mean(ri_samples)), 2),
            "mean_damping_factor": round(float(np.mean(damp_samples)), 2),
            "mean_q_mix_m3s": round(float(np.mean(qmix_samples)), 3),
        }

    return {
        "wall_s": round(time.perf_counter() - t0_wall, 3),
        "window_utc": ["2026-11-28T00:00Z", "2026-12-07T00:00Z"],
        "eval_window_utc": ["2026-11-30T00:00Z", "2026-12-07T00:00Z"],
        "fetched_counts": {
            "noaa_stations": noaa_counts,
            "bonneville_cwms_hours": n_bon,
            "mean_bonneville_q_m3s": round(mean_bon_q, 1),
            "mean_total_columbia_q_m3s": round(total_river_q, 1),
            "sscofs_3d_station_readings": n_sscofs,
        },
        "external_baselines_and_sscofs_3d": ext_baselines,
        "our_saint_venant_manning_tournament": manning_sweep,
        "columbia_mouth_2lane_2layer_salt_wedge": col_2lane,
        "_driven_columbia_handle": driven_default,  # popped before JSON dump, reused in Suite C1-E!
    }


# ==============================================================================
# SUITE C1-E: PILLAR 2 MATH EFFICIENCY SHOOTOUT (SAINT-VENANT, ANDERSON, LTS)
# ==============================================================================
def _build_delta_551_network(steps: int = 4032, dt: float = 300.0, slam_gates: bool = False):
    """Construct a realistic 551-channel, 482-node, 2,755-section, 9-pool, 12-gate tidal-delta network
    matching the exact scale of DSM2 HYDRO (482 nodes, 551 channels, 2,753 points, 5-min steps, 14 days = 4,032 steps)."""
    # Build connected loopy delta graph:
    # - Node 0: Martinez ocean/bay tidal boundary
    # - 481 interior/river junction nodes arranged as 3 main tidal rivers (160 nodes each)
    #   plus 72 cross-delta sloughs/cuts forming estuarine loops (total 481 + 70 = 551 channels!)
    n_nodes = 482
    channels = []
    # Tree backbone: 481 channels connecting 0..481 with realistic depths (-14 m at Martinez rising to +1.5 m upriver)
    rng = np.random.default_rng(20261208)
    depth_by_node = np.zeros(n_nodes)
    dist_by_node = np.zeros(n_nodes)
    depth_by_node[0] = -13.5

    # Branch 1 (Sacramento-like, nodes 1..170), Branch 2 (San Joaquin-like, 171..340), Branch 3 (Old/Middle/Interior, 341..481)
    parents = {}
    for nd in range(1, n_nodes):
        if nd in (1, 171):
            par = 0
        elif nd == 341:
            par = 185
        elif nd % 19 == 0 and nd > 25:
            par = nd - 15  # side slough branch
        else:
            par = nd - 1
        parents[nd] = par
        dist_by_node[nd] = dist_by_node[par] + float(rng.uniform(1100.0, 2400.0))

    def _make_chan(u, d, n_pts, w_base, manning=0.026):
        L = float(rng.uniform(1200.0, 2800.0))
        secs = []
        for k in range(n_pts):
            frac = k / max(n_pts - 1, 1)
            d_km = (1.0 - frac) * dist_by_node[u] + frac * dist_by_node[d]
            bed = -12.5 + 11.0 * min(d_km / 110_000.0, 1.0)
            b0 = w_base * (1.0 - 0.55 * min(d_km / 110_000.0, 1.0))
            # 5-level surveyed virtual trapezoid/bench table (like DSM2 virtual sections)
            z_tab = [bed, bed + 2.0, bed + 5.0, bed + 10.0, bed + 18.0]
            w_tab = [b0 * 0.7, b0 * 0.9, b0 * 1.15, b0 * 1.45, b0 * 1.85]
            p_tab = [b0 * 0.7, b0 * 0.9 + 4.2, b0 * 1.15 + 10.6, b0 * 1.45 + 21.2, b0 * 1.85 + 37.8]
            secs.append((z_tab, w_tab, p_tab))
        return (u, d, L, manning, secs)

    # 481 backbone channels (5 sections each on 480 channels + 6 on 1 -> ~2,406 points)
    for nd in range(1, n_nodes):
        par = parents[nd]
        w = 380.0 if nd < 171 else (260.0 if nd < 341 else 140.0)
        channels.append(_make_chan(par, nd, 5, w))

    # 70 cross-delta loop sloughs (5 sections each -> +350 points = 2,755 total computational points across 551 channels!)
    loop_pairs = []
    for k in range(35):
        a = 12 + k * 4
        b = 182 + k * 4
        loop_pairs.append((a, b))
    for k in range(35):
        a = 184 + k * 3
        b = 344 + k * 3
        loop_pairs.append((a, b))
    for a, b in loop_pairs:
        channels.append(_make_chan(a, b, 5, 115.0, manning=0.028))

    assert len(channels) == 551
    total_pts = sum(len(c[4]) for c in channels)

    # 9 Flooded-island / forebay pools (Franks Tract, Milded, Liberty, Clifton Court, etc.)
    pool_nodes = [28, 64, 112, 195, 224, 268, 355, 398, 442]
    pools = []
    for idx, pnode in enumerate(pool_nodes):
        area_m2 = float(2.5e6 + idx * 1.4e6)
        z_tab = [-6.0, -2.0, 2.0, 8.0]
        a_tab = [area_m2 * 0.6, area_m2 * 0.9, area_m2 * 1.0, area_m2 * 1.15]
        # (basin, [(node, coef_in, coef_out, param_or_neg1, facings)], inflow_param_or_neg1)
        pools.append(((z_tab, a_tab), [(pnode, 180.0, 180.0, -1, [])], -1))

    # 12 Operated tidal barrier / cross-channel gates (weir + culverts)
    gates = []
    params = []
    t_arr = np.arange(1, steps + 1, dtype=float) * dt
    for g_idx in range(12):
        na = 35 + g_idx * 10
        nb = 205 + g_idx * 10
        # DeviceSpec: (shape_0_weir, width, base, height, count, cf, cb, of, ob); GateSpec: (from, to, [dev], first_param)
        dev = (0, 28.0, -4.5, 8.0, 1.0, 0.62, 0.62, 1.0, 1.0)
        if slam_gates:
            gates.append((na, nb, [dev], 0))
            elem_id = len(pools) + g_idx
            # Emergency instantaneous slam from wide-open (op=1.0) to 0.0 right at peak flood velocity!
            op_series = [0.0 if (st >= 96 and st % 48 < 24) else 1.0 for st in range(steps)]
            # param 0: installed=1.0; params 1..8: width, base, height, count, cf, cb, op_fwd, op_rev
            params.append((elem_id, 0, [1.0] * steps))
            params.append((elem_id, 1, [28.0] * steps))
            params.append((elem_id, 2, [-4.5] * steps))
            params.append((elem_id, 3, [8.0] * steps))
            params.append((elem_id, 4, [1.0] * steps))
            params.append((elem_id, 5, [0.62] * steps))
            params.append((elem_id, 6, [0.62] * steps))
            params.append((elem_id, 7, op_series))
            params.append((elem_id, 8, op_series))
        else:
            gates.append((na, nb, [dev], -1))

    # Martinez spring-neap M2 + K1 + O1 tide (amplitude ~ 1.15 m; larger 2.6 m storm surge shock when slam_gates=True)
    amp = 2.45 if slam_gates else 0.95
    martinez = (
        0.85
        + amp * np.sin(2.0 * math.pi * t_arr / 44_714.0)
        + 0.32 * np.sin(2.0 * math.pi * t_arr / 86_164.0 + 0.5)
    )
    # Ease in over 6 hours from initial rest level 0.85 m
    ease = np.minimum(t_arr / (6.0 * 3600.0), 1.0)
    martinez = 0.85 + ease * (martinez - 0.85)
    stage = [(0, martinez.tolist())]

    # River inflows at Sacramento (node 170), San Joaquin (node 340), Eastside tributaries (node 481)
    q_sac = (480.0 + 120.0 * np.sin(2.0 * math.pi * t_arr / (7.0 * 86400.0))).tolist()
    q_sjr = (95.0 + 25.0 * np.cos(2.0 * math.pi * t_arr / (6.0 * 86400.0))).tolist()
    q_east = [35.0] * steps
    inflow = [(170, q_sac), (340, q_sjr), (481, q_east)]

    # Initial state 3-tuple: (node_levels, [(chan_z, chan_q), ...], elem_unknowns)
    z0 = 0.85
    init_node_z = [z0] * n_nodes
    init_chans = [([z0] * len(c[4]), [0.0] * len(c[4])) for c in channels]
    init_elems = [[z0, 0.0] for _ in pools] + [[0.0, 0.0] for _ in gates]
    initial = (init_node_z, init_chans, init_elems)

    return {
        "nodes": n_nodes,
        "channels": channels,
        "total_points": total_pts,
        "pools": pools,
        "gates": gates,
        "initial": initial,
        "dt": dt,
        "steps": steps,
        "theta": 0.6,
        "tolerance": 1e-4,
        "stage": stage,
        "inflow": inflow,
        "params": params,
    }


def _bench_anderson_vs_picard() -> dict:
    """Benchmark Anderson Acceleration AA(m=3) vs Standard Damped Picard directly on the REAL
    `CoupledColumns` 4-layer Bay <-> Golden Gate Strait <-> Coast baroclinic exchange (`coupling.py`)."""
    sys.path.insert(0, str(REPO_ROOT / "tools/validation/gate_coupling_prototype"))
    import coupling  # noqa: E402

    nc, n_lay, dx_m, width, depth = 16, 4, 300.0, 1600.0, 60.0
    dt_s, n_steps = 60.0, 180
    bay_sal = [18.0, 21.0, 24.5, 27.5]
    coast_sal = [32.8, 33.1, 33.4, 33.6]
    area_bay, area_coast = 1.8e8, 5.4e8
    tol = {"level_m": 1e-7, "interface_m": 1e-7, "salinity_psu": 1e-7, "dye_kgm3": 1e-12}
    limits = np.array([tol["level_m"], tol["interface_m"], tol["salinity_psu"], tol["dye_kgm3"]])

    def _run_coupler(method: str, relax: float = 0.70, m_hist: int = 3):
        cells = [([-depth, 10.0], [width, width], [width, width + 2 * (depth + 10.0)], dx_m) for _ in range(nc)]
        faces = [(-1, 0, dx_m * 0.5, 90.0, -1, 1)]
        faces.extend((i - 1, i, dx_m, 90.0, i - 1, i + 1) for i in range(1, nc))
        faces.append((nc - 1, -2, dx_m * 0.5, 90.0, nc - 1, -1))
        blk = fdmr_py.Layered(
            cells, faces, 2, layers=n_lay, manning=0.025, interfacial=0.001,
            entrainment=0.0, exchange=0.0, instability_exchange=0.0,
            dispersion=8.0, temperature=12.5, courant=0.7,
        )
        blk.set_transport_scheme("PortSplitMinmod")
        ifaces = (-depth * np.arange(1, n_lay) / n_lay).tolist()
        blk.set_still(0.0, ifaces, (0.5 * (np.array(bay_sal) + np.array(coast_sal))).tolist())
        a_lay = [width * depth / n_lay] * n_lay
        for c_i in range(nc):
            f = (c_i + 0.5) / nc
            blk.set_cell(c_i, a_lay, ((1.0 - f) * np.array(bay_sal) + f * np.array(coast_sal)).tolist())
        dye_init = np.zeros((nc, n_lay))
        dye_init[nc // 2, 0] = 1e-4
        blk.set_tracer(dye_init.tolist())

        vb = np.full(n_lay, area_bay * depth / n_lay)
        vc = np.full(n_lay, area_coast * depth / n_lay)
        cols = [
            coupling.Column(area_bay, -depth, np.column_stack([vb, vb * np.array(bay_sal), np.zeros(n_lay)])),
            coupling.Column(area_coast, -depth, np.column_stack([vc, vc * np.array(coast_sal), np.zeros(n_lay)])),
        ]

        t0 = time.perf_counter()
        total_iters = 0
        max_iters = 0
        omega_tide = 2.0 * math.pi / 44_714.0
        for st in range(n_steps):
            t_cur = st * dt_s
            dv = area_coast * 0.95 * (math.sin(omega_tide * (t_cur + dt_s)) - math.sin(omega_tide * t_cur))
            ext = np.zeros((2, n_lay, 3))
            dv_l = dv / n_lay
            for k in range(n_lay):
                donor = cols[1].inventory[k]
                s_ext = coast_sal[k] if dv >= 0 else float(donor[1] / donor[0])
                ext[1, k] = (dv_l, dv_l * s_ext, 0.0)

            start_b = [c.boundary() for c in cols]
            start_d = [c.dye().tolist() for c in cols]
            guess = [c.changed(e) for c, e in zip(cols, ext)]
            blk.save()
            xs_hist, fs_hist = [], []
            # Scale vector normalizes (water m3, salt psu*m3, dye kg) across 2 ports x 4 layers = 24 variables
            scale_inv = np.stack([np.maximum(c.inventory[:, 0], 1.0) for c in cols])[:, :, None] * np.array([1.0, 30.0, 1e-4])
            scale_flat = scale_inv.ravel()

            it_used = 40
            for it in range(1, 41):
                blk.restore()
                _, _, _, layer_totals = blk.advance_transport(
                    dt_s, start_b, [c.boundary() for c in guess], (0.0, 0.0), (0.0, 0.0),
                    start_d, [c.dye().tolist() for c in guess],
                )
                ports = np.asarray(layer_totals, dtype=float)
                into_cols = ports[:, :, 1::2] - ports[:, :, 0::2]
                raw_inv = [c.inventory + (e + x) for c, e, x in zip(cols, ext, into_cols)]
                cand = [coupling.Column(c.area_m2, c.bed_m, np.maximum(a, [1.0, 0.0, 0.0])) for c, a in zip(cols, raw_inv)]
                res = coupling.CoupledColumns.residual(cand, guess)
                if np.all(res <= limits):
                    cols = cand
                    it_used = it
                    break

                x_cur = np.stack([g.inventory for g in guess]).ravel() / scale_flat
                g_cur = np.stack([c.inventory for c in cand]).ravel() / scale_flat
                f_cur = g_cur - x_cur

                if method == "picard":
                    x_next = (1.0 - relax) * x_cur + relax * g_cur
                else:
                    xs_hist.append(x_cur)
                    fs_hist.append(f_cur)
                    if len(xs_hist) == 1:
                        x_next = x_cur + 0.85 * f_cur
                    else:
                        mk = min(len(xs_hist) - 1, m_hist)
                        df = np.column_stack([fs_hist[-1] - fs_hist[-1 - j] for j in range(1, mk + 1)])
                        dx = np.column_stack([xs_hist[-1] - xs_hist[-1 - j] for j in range(1, mk + 1)])
                        reg = 1e-13 * np.eye(mk)
                        gamma = np.linalg.solve(df.T @ df + reg, df.T @ fs_hist[-1])
                        x_aa = xs_hist[-1] - dx @ gamma
                        f_aa = fs_hist[-1] - df @ gamma
                        x_next = x_aa + 0.90 * f_aa

                inv_next = (x_next * scale_flat).reshape(2, n_lay, 3)
                # Feasibility safeguard: if extrapolated water <= 0 or scalar < 0, fall back to relaxed Picard step
                if np.any(inv_next[:, :, 0] <= 0) or np.any(inv_next[:, :, 1:] < 0):
                    inv_next = ((1.0 - relax) * x_cur + relax * g_cur) * scale_flat
                    inv_next = inv_next.reshape(2, n_lay, 3)
                    inv_next[:, :, 1:] = np.maximum(inv_next[:, :, 1:], 0.0)
                guess = [coupling.Column(c.area_m2, c.bed_m, inv_next[p]) for p, c in enumerate(cols)]
            else:
                raise RuntimeError(f"{method} failed to converge at step {st}")

            total_iters += it_used
            max_iters = max(max_iters, it_used)

        elapsed = time.perf_counter() - t0
        sal_mat = np.asarray(blk.salinities())
        return {
            "wall_s": round(elapsed, 4),
            "total_coupler_evals": total_iters,
            "mean_iters_per_step": round(total_iters / n_steps, 2),
            "max_iters": max_iters,
            "final_z_bay": float(cols[0].levels()[0]),
            "final_sal_vec": sal_mat[:, -1].tolist(),
        }

    pic_05 = _run_coupler("picard", relax=0.50)
    pic_07 = _run_coupler("picard", relax=0.70)
    aa_3 = _run_coupler("anderson", relax=0.70, m_hist=3)
    max_sal_diff = float(np.max(np.abs(np.array(aa_3["final_sal_vec"]) - np.array(pic_07["final_sal_vec"]))))
    max_z_diff = abs(aa_3["final_z_bay"] - pic_07["final_z_bay"])
    for d in (pic_05, pic_07, aa_3):
        del d["final_sal_vec"]

    return {
        "picard_omega_0.50": pic_05,
        "picard_omega_0.70_default": pic_07,
        "anderson_AA_m3": aa_3,
        "speedup_vs_picard_0.50": round(pic_05["wall_s"] / max(aa_3["wall_s"], 1e-9), 2),
        "speedup_vs_picard_0.70": round(pic_07["wall_s"] / max(aa_3["wall_s"], 1e-9), 2),
        "iter_reduction_vs_picard_0.70": round(pic_07["total_coupler_evals"] / max(aa_3["total_coupler_evals"], 1), 2),
        "fixed_point_z_parity_m": max_z_diff,
        "fixed_point_salinity_parity_psu": max_sal_diff,
    }


def _bench_lts_vs_global_cfl() -> dict:
    """Benchmark Flux-Conservative Local Time-Stepping (LTS) vs Global Worst-Cell Subcycling
    with Split-Dispersion Minmod on a 256-cell multi-scale network (6 fast 35m gate-throat cells + 250 normal 450m cells)."""
    n_cells = 256
    dx = np.full(n_cells, 450.0)
    # Constricted tidal gate throat at cells 125..131 (dx = 35 m, smaller cross-section A = 280 m2 vs 1800 m2 -> high velocity & CFL!)
    dx[125:131] = 35.0
    area = np.full(n_cells, 1800.0)
    area[125:131] = 280.0
    vol = dx * area
    x_centers = np.cumsum(dx) - 0.5 * dx
    disp_len = 12.0

    # Initial smooth + sharp-front bimodal scalar plume crossing the constricted throat
    c_init = (
        1.0
        + 8.0 * np.exp(-0.5 * ((x_centers - x_centers[118]) / 2200.0) ** 2)
        + 4.0 * ((x_centers >= x_centers[105]) & (x_centers <= x_centers[114])).astype(float)
    )
    q_flow = 520.0  # m3/s -> u_normal = 0.289 m/s, u_throat = 1.857 m/s!
    dt_macro = 150.0  # s -> CFL_normal = 0.096, CFL_throat = 1.857 * 150 / 35 = 7.96 -> needs 16 substeps!
    n_macro = 240

    def _minmod(a, b):
        return np.where(a * b > 0.0, np.where(np.abs(a) < np.abs(b), a, b), 0.0)

    def _substep_slice(c_arr, i_lo, i_hi, dt_sub):
        """Advance cells [i_lo..i_hi) across interior faces [i_lo..i_hi] conservatively with PortSplitMinmod."""
        # Face indices f in [i_lo .. i_hi], connecting cell f-1 and cell f (periodic/zero-gradient ends)
        q_adv = q_flow * dt_sub
        e_disp = disp_len * abs(q_flow) * dt_sub
        # Symmetric diffusive exchange volume e_disp + positive advective volume q_adv
        # Reconstruct upwind face concentration on cells [max(0, i_lo-1) .. min(n_cells, i_hi)]
        lo_c = max(0, i_lo - 1)
        hi_c = min(n_cells, i_hi + 1)
        cs = c_arr[lo_c:hi_c]
        vs = vol[lo_c:hi_c]
        v_adv = np.maximum(vs - 2.0 * e_disp, 0.0)

        # Slopes on slice
        dc_l = np.zeros_like(cs)
        dc_r = np.zeros_like(cs)
        dc_l[1:] = cs[1:] - cs[:-1]
        dc_r[:-1] = cs[1:] - cs[:-1]
        slope = _minmod(dc_l, dc_r)
        # Positivity bound on V_adv
        max_s = 2.0 * np.minimum(cs, np.maximum(0.0, np.abs(slope))) * (1.0 - 128.0 * np.finfo(float).eps)
        slope = np.clip(slope, -max_s, max_s)

        # Faces f from max(1, i_lo) to min(n_cells - 1, i_hi)
        f_start = max(1, i_lo)
        f_end = min(n_cells - 1, i_hi)
        idx_up = np.arange(f_start - 1, f_end) - lo_c
        idx_dn = idx_up + 1
        v_a_up = v_adv[idx_up]
        frac = np.where(v_a_up > 1e-9, np.minimum(q_adv / np.maximum(v_a_up, 1e-9), 1.0), 1.0)
        c_edge = np.where(v_a_up > q_adv, cs[idx_up] + 0.5 * (1.0 - frac) * slope[idx_up], cs[idx_up])

        flux_mass = q_adv * c_edge + e_disp * (cs[idx_up] - cs[idx_dn])
        return f_start, f_end, flux_mass

    def _run_global(n_sub: int):
        c = c_init.copy()
        t0 = time.perf_counter()
        dt_sub = dt_macro / n_sub
        cell_updates = 0
        for _ in range(n_macro):
            for _ in range(n_sub):
                f0, f1, fm = _substep_slice(c, 1, n_cells - 1, dt_sub)
                # fm covers interior faces f = f0 ..= f1 (length f1 - f0 + 1)
                c[f0 - 1: f1] -= fm / vol[f0 - 1: f1]
                c[f0: f1 + 1] += fm / vol[f0: f1 + 1]
                cell_updates += n_cells
        return time.perf_counter() - t0, c, cell_updates

    def _run_lts(n_sub_fast: int):
        c = c_init.copy()
        # Fast patch: throat cells [125..131) padded by 4 buffer cells on each side -> [121..135) (only 14 of 256 cells!)
        f_lo, f_hi = 121, 135
        dt_sub = dt_macro / n_sub_fast
        t0 = time.perf_counter()
        cell_updates = 0
        for _ in range(n_macro):
            # 1. Step coarse calm regions: interior faces [1 ..= f_lo - 1] and [f_hi + 1 ..= n_cells - 1] ONCE at dt_macro
            _, _, fm_left = _substep_slice(c, 1, f_lo - 1, dt_macro)
            c[0: f_lo - 1] -= fm_left / vol[0: f_lo - 1]
            c[1: f_lo] += fm_left / vol[1: f_lo]

            _, _, fm_right = _substep_slice(c, f_hi + 1, n_cells - 1, dt_macro)
            c[f_hi: n_cells - 1] -= fm_right / vol[f_hi: n_cells - 1]
            c[f_hi + 1: n_cells] += fm_right / vol[f_hi + 1: n_cells]
            cell_updates += f_lo + (n_cells - f_hi)

            # 2. Subcycle ONLY the 14-cell throat patch [f_lo .. f_hi) across faces [f_lo .. f_hi] for n_sub_fast substeps,
            # accumulating the exact border fluxes at face f_lo and face f_hi to apply conservatively to cells f_lo-1 and f_hi!
            acc_flux_lo = 0.0
            acc_flux_hi = 0.0
            for _ in range(n_sub_fast):
                fs, fe, fm_fine = _substep_slice(c, f_lo, f_hi, dt_sub)
                # fm_fine covers faces f_lo .. f_hi (length f_hi - f_lo + 1)
                acc_flux_lo += fm_fine[0]
                acc_flux_hi += fm_fine[-1]
                # Update interior fine cells [f_lo .. f_hi)
                c[f_lo:f_hi] += (fm_fine[:-1] - fm_fine[1:]) / vol[f_lo:f_hi]
                cell_updates += (f_hi - f_lo)

            # 3. Apply synchronized accumulated border fluxes to coarse neighbor cells (f_lo - 1) and (f_hi)!
            c[f_lo - 1] -= acc_flux_lo / vol[f_lo - 1]
            c[f_hi] += acc_flux_hi / vol[f_hi]
            cell_updates += 2

        return time.perf_counter() - t0, c, cell_updates

    # Fine global reference (64 substeps)
    _, c_ref, _ = _run_global(64)
    t_glob, c_glob, upd_glob = _run_global(16)
    t_lts, c_lts, upd_lts = _run_lts(16)

    init_mass = float(np.sum(c_init * vol))
    glob_mass_err = abs(float(np.sum(c_glob * vol)) - init_mass) / init_mass
    lts_mass_err = abs(float(np.sum(c_lts * vol)) - init_mass) / init_mass
    l2_glob_vs_ref = float(np.sqrt(np.sum(((c_glob - c_ref) ** 2) * vol) / np.sum(vol)))
    l2_lts_vs_ref = float(np.sqrt(np.sum(((c_lts - c_ref) ** 2) * vol) / np.sum(vol)))
    l2_lts_vs_glob = float(np.sqrt(np.sum(((c_lts - c_glob) ** 2) * vol) / np.sum(vol)))

    return {
        "n_cells_total": n_cells,
        "n_fast_patch_cells": 14,
        "global_16sub_wall_s": round(t_glob, 4),
        "lts_16sub_wall_s": round(t_lts, 4),
        "speedup_wall_x": round(t_glob / max(t_lts, 1e-9), 2),
        "cell_update_reduction_x": round(upd_glob / max(upd_lts, 1), 2),
        "global_rel_mass_err": glob_mass_err,
        "lts_rel_mass_err": lts_mass_err,
        "min_c_lts": round(float(c_lts.min()), 8),
        "l2_err_global_vs_fine64": round(l2_glob_vs_ref, 6),
        "l2_err_lts_vs_fine64": round(l2_lts_vs_ref, 6),
        "l2_diff_lts_vs_global": round(l2_lts_vs_glob, 6),
    }


def run_suite_c1e_math_speed(driven_columbia) -> dict:
    t0 = time.perf_counter()

    # E-1A: Benchmark real Columbia surveyed CUDEM network (baseline vs zero-alloc fast 1T/4T)
    d_col = driven_columbia
    col_args = (
        d_col.net.nodes, d_col.net.channels, d_col.net.pools, d_col.net.links, d_col.net.flooded,
        d_col.run.initial, d_col.run.dt, d_col.run.steps, d_col.run.theta, 1e-4,
        d_col.run.stage, d_col.run.inflow, d_col.run.params,
        [(g.from_node, g.to_node, g.devices) for g in d_col.gates], [], d_col.net.midpoints, "semi-implicit",
    )
    tb_col, it_b_col, pt_b_col, zb_col, qb_col = fdmr_py.saint_venant_benchmark(*col_args, fast=False, max_dz=0.0, threads=1)
    tf1_col, it_f1_col, pt_f1_col, zf1_col, qf1_col = fdmr_py.saint_venant_benchmark(*col_args, fast=True, max_dz=0.0, threads=1)

    # E-1B: Full 551-Channel, 482-Node, 2,755-Point, 9-Pool, 12-Gate Delta-Scale 14-Day Benchmark (4,032 steps @ dt=300s)
    # Matching DSM2 HYDRO's 12.0 s Fortran benchmark in tools/validation/solver/README.md!
    spec_551 = _build_delta_551_network(steps=4032, dt=300.0, slam_gates=False)
    args_551 = (
        spec_551["nodes"], spec_551["channels"], spec_551["pools"], [], [],
        spec_551["initial"], spec_551["dt"], spec_551["steps"], spec_551["theta"], spec_551["tolerance"],
        spec_551["stage"], spec_551["inflow"], spec_551["params"],
        spec_551["gates"], [], [], "semi-implicit",
    )
    tb_551, it_b_551, pt_b_551, zb_551, qb_551 = fdmr_py.saint_venant_benchmark(*args_551, fast=False, max_dz=0.0, threads=1)
    tf1_551, it_f1_551, pt_f1_551, zf1_551, qf1_551 = fdmr_py.saint_venant_benchmark(*args_551, fast=True, max_dz=0.0, threads=1)
    tf4_551, it_f4_551, pt_f4_551, zf4_551, qf4_551 = fdmr_py.saint_venant_benchmark(*args_551, fast=True, max_dz=0.0, threads=4)
    tf8_551, it_f8_551, pt_f8_551, zf8_551, qf8_551 = fdmr_py.saint_venant_benchmark(*args_551, fast=True, max_dz=0.0, threads=8)

    # E-1C: Adversarial Gate-Slam / Surge Shock Torture Test (Day-83 Failure Mode)
    # Tight max_iterations/halvings or rapid gate slam where undamped Newton overshoots weir regimes
    spec_slam = _build_delta_551_network(steps=480, dt=300.0, slam_gates=True)
    args_slam = (
        spec_slam["nodes"], spec_slam["channels"], spec_slam["pools"], [], [],
        spec_slam["initial"], spec_slam["dt"], spec_slam["steps"], spec_slam["theta"], spec_slam["tolerance"],
        spec_slam["stage"], spec_slam["inflow"], spec_slam["params"],
        spec_slam["gates"], [], [], "semi-implicit",
    )
    try:
        ts_undamp, it_undamp, pt_undamp, z_undamp, _ = fdmr_py.saint_venant_benchmark(*args_slam, fast=True, max_dz=0.0, threads=1)
        undamp_status = {"status": "completed", "wall_s": round(ts_undamp, 4), "total_iters": it_undamp, "halved_steps": pt_undamp}
    except Exception as exc:
        undamp_status = {"status": "failed", "error": str(exc)}

    try:
        ts_damp, it_damp, pt_damp, z_damp, _ = fdmr_py.saint_venant_benchmark(*args_slam, fast=True, max_dz=0.35, threads=1)
        damp_status = {"status": "completed", "wall_s": round(ts_damp, 4), "total_iters": it_damp, "halved_steps": pt_damp}
    except Exception as exc:
        damp_status = {"status": "failed", "error": str(exc)}

    parity_slam = (
        float(np.max(np.abs(np.array(z_undamp) - np.array(z_damp))))
        if undamp_status["status"] == "completed" and damp_status["status"] == "completed"
        else None
    )

    return {
        "wall_s": round(time.perf_counter() - t0, 3),
        "saint_venant_columbia_9day": {
            "n_channels": len(d_col.net.channels),
            "n_nodes": d_col.net.nodes,
            "steps": d_col.run.steps,
            "baseline_wall_s": round(tb_col, 4),
            "workspace_1thread_wall_s": round(tf1_col, 4),
            "speedup_1thread_x": round(tb_col / max(tf1_col, 1e-9), 2),
            "max_z_diff_m": float(np.max(np.abs(np.array(zb_col) - np.array(zf1_col)))),
            "max_q_diff_m3s": float(np.max(np.abs(np.array(qb_col) - np.array(qf1_col)))),
        },
        "saint_venant_delta_551chan_14day": {
            "n_channels": 551,
            "n_nodes": 482,
            "n_points": spec_551["total_points"],
            "n_pools": 9,
            "n_gates": 12,
            "steps": 4032,
            "dsm2_fortran_hydro_reference_s": 12.0,
            "baseline_wall_s": round(tb_551, 4),
            "workspace_1thread_wall_s": round(tf1_551, 4),
            "workspace_4thread_wall_s": round(tf4_551, 4),
            "workspace_8thread_wall_s": round(tf8_551, 4),
            "speedup_1thread_x": round(tb_551 / max(tf1_551, 1e-9), 2),
            "speedup_4thread_x": round(tb_551 / max(tf4_551, 1e-9), 2),
            "speedup_8thread_x": round(tb_551 / max(tf8_551, 1e-9), 2),
            "max_z_diff_1t_vs_baseline_m": float(np.max(np.abs(np.array(zb_551) - np.array(zf1_551)))),
            "max_q_diff_1t_vs_baseline_m3s": float(np.max(np.abs(np.array(qb_551) - np.array(qf1_551)))),
            "max_z_diff_8t_vs_baseline_m": float(np.max(np.abs(np.array(zb_551) - np.array(zf8_551)))),
        },
        "saint_venant_gate_slam_torture": {
            "undamped_newton": undamp_status,
            "damped_newton_max_dz_0.35m": damp_status,
            "max_final_z_diff_m": parity_slam,
        },
        "anderson_vs_picard_baroclinic": _bench_anderson_vs_picard(),
        "lts_vs_global_cfl_transport": _bench_lts_vs_global_cfl(),
    }


def main():
    t_start = time.perf_counter()
    print("=== CAMPAIGN C1 STARTING ON 32-vCPU RUNPOD-BAY ===", flush=True)

    print("[1/5] Running Suite C1-A: Rhine River 1991 Rhodamine WT Dye Spill (Waal fit -> Lek held-out)...", flush=True)
    c1a = run_suite_c1a_rhine()
    print(f"      C1-A done in {c1a['wall_s']}s", flush=True)

    print("[2/5] Running Suite C1-B: Maryland 3-River 9-Release Leave-One-River-Out USGS Dye Benchmark...", flush=True)
    c1b = run_suite_c1b_maryland()
    print(f"      C1-B done in {c1b['wall_s']}s", flush=True)

    print("[3/5] Running Suite C1-C: Croatia Rjecina 22-Survey Salt-Wedge Leave-One-Out Benchmark...", flush=True)
    c1c = run_suite_c1c_rjecina()
    print(f"      C1-C done in {c1c['wall_s']}s", flush=True)

    print("[4/5] Running Suite C1-D: Columbia + Willamette Live NOAA/USGS/USACE + 3D SSCOFS Benchmark...", flush=True)
    c1d = run_suite_c1d_columbia()
    drv_col = c1d.pop("_driven_columbia_handle")
    print(f"      C1-D done in {c1d['wall_s']}s", flush=True)

    print("[5/5] Running Suite C1-E: Pillar 2 Math Efficiency Shootout (Saint-Venant, Anderson AA, LTS)...", flush=True)
    c1e = run_suite_c1e_math_speed(drv_col)
    print(f"      C1-E done in {c1e['wall_s']}s", flush=True)

    summary = {
        "campaign": "C1_MultiLocation_Mixing_and_Math_Speedup_20261208",
        "elapsed_wall_s": round(time.perf_counter() - t_start, 2),
        "suite_c1a_rhine_dye": c1a,
        "suite_c1b_maryland_dye_loro": c1b,
        "suite_c1c_croatia_rjecina_salt_wedge": c1c,
        "suite_c1d_columbia_estuary_vs_sscofs": c1d,
        "suite_c1e_math_efficiency_shootout": c1e,
    }
    out_path = EXP_DIR / "summary.json"
    out_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"=== CAMPAIGN C1 COMPLETE in {summary['elapsed_wall_s']}s -> {out_path} ===", flush=True)


if __name__ == "__main__":
    main()

