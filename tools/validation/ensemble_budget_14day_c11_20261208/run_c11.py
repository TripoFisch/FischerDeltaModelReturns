"""Campaign C11 (#236): 32-Member Parallel 14-Day Forecast Horizon & Coherent Ensemble Error Budget.

Fans out 32 coherent 14-day (`336-hour`) estuarine forecast members in parallel across 32 vCPUs
(`ProcessPoolExecutor(max_workers=32)`) using compiled Rust `fdmr_py.Layered` (2-layer PortSplitMinmod
+ off-channel shoal capacitor), plus factorial variance-attribution batches isolating the 4 sources
of forecast error across Lead Days 1, 2, 3, 5, 7, 10, and 14:
  1. Initial-state background uncertainty (`sigma_IC`: initial intrusion length & shoal inventory spread)
  2. Upstream river inflow forecast drift (`sigma_Q`: temporally coherent AR(1) log-normal multiplier
     tau_corr = 4.5 days + storm arrival timing jitter +/- 14 h, mimicking NOAA HEFS / NWM spread)
  3. Coastal ocean subtidal surge & boundary salinity drift (`sigma_Ocean`: coherent AR(1) coastal setup
     +/- 0.22 m, tau_corr = 2.8 days, & shelf salinity +/- 1.8 psu)
  4. Structural internal physics error (1D constant-dispersion approximation vs. 2-layer + shoal truth)

Scores Continuous Ranked Probability Score (CRPS), 90% prediction-interval empirical coverage,
spread-skill ratio, and Brier Skill Score for drinking-water intake salinity exceedance (> 2.0 psu).
"""
from __future__ import annotations

import concurrent.futures as cf
import json
import math
import time
from pathlib import Path

import numpy as np

EXP_DIR = Path("/srv/fdmr-compute/research/exp-c11-14day-ensemble-budget-20261208")

import fdmr_py  # noqa: E402


def generate_ar1(rng: np.random.Generator, n: int, dt_s: float, tau_days: float, sigma: float, growth_with_lead: bool = True) -> np.ndarray:
    """Temporally coherent Ornstein-Uhlenbeck / AR(1) trajectory whose spread grows realistically
    from 0 at forecast issue time t=0 toward asymptotic sigma over characteristic timescale tau_days."""
    phi = math.exp(-dt_s / (tau_days * 86400.0))
    innov_sd = sigma * math.sqrt(max(1.0 - phi * phi, 1e-9))
    x = np.zeros(n)
    cur = 0.0 if growth_with_lead else float(rng.normal(0.0, sigma))
    for k in range(n):
        cur = phi * cur + float(rng.normal(0.0, innov_sd))
        x[k] = cur
    return x


def run_single_14day_member(args: tuple) -> dict:
    """Execute one 14-day (336-hour) estuarine trajectory in compiled Rust `fdmr_py.Layered`."""
    (
        member_id,
        layers,
        init_scale_km,
        wl_pert,
        s_sea_pert,
        q_mult_series,
        q_time_shift_h,
    ) = args
    t0 = time.perf_counter()
    nx = 36
    dx = 1000.0
    dt = 600.0  # 10-min step over 14 days = 2,016 steps
    n_steps = int(14 * 86400 // dt)

    widths = [1150.0 - 15.0 * i for i in range(nx)]
    beds = [-12.0 + 0.11 * i for i in range(nx)]
    cells = [([b, b + 1.0, 6.0], [0.0, w * 0.9, w], [0.0, w * 0.9 + 2.0, w + 18.0], dx) for b, w in zip(beds, widths)]
    faces = [(-1, 0, 0.5 * dx, 90.0, -1, 1)]
    for i in range(nx - 1):
        faces.append((i, i + 1, dx, 90.0, len(faces) - 1, len(faces) + 1))
    faces.append((nx - 1, -2, 0.5 * dx, 90.0, len(faces) - 1, -1))

    if layers == 2:
        blk = fdmr_py.Layered(cells, faces, 2, layers=2, manning=0.024, interfacial=4.5e-4, entrainment=7e-5, exchange=5e-5, instability_exchange=1e-3, dispersion=90.0)
    else:
        blk = fdmr_py.Layered(cells, faces, 2, layers=1, manning=0.024, interfacial=5e-4, entrainment=0.0, exchange=0.0, instability_exchange=0.0, dispersion=520.0)
    if hasattr(blk, "set_transport_scheme"):
        try:
            blk.set_transport_scheme("PortSplitMinmod")
        except ValueError:
            blk.set_transport_scheme("LimitedLinearMinmod")

    s_sea_base = 30.5
    blk.set_still(0.0, [-6.0] * (layers - 1), [0.15] * layers)
    for i in range(nx):
        fx = math.exp(-(i + 0.5) / init_scale_km)
        a_tot = (-beds[i]) * widths[i]
        if layers == 2:
            st = 0.15 + (0.80 * s_sea_base - 0.15) * (fx ** 1.22)
            sb = 0.15 + (1.02 * s_sea_base - 0.15) * (fx ** 0.84)
            blk.set_cell(i, [0.5 * a_tot, 0.5 * a_tot], [st, sb])
        else:
            sm = 0.15 + (0.91 * s_sea_base - 0.15) * fx
            blk.set_cell(i, [a_tot], [sm])

    # Off-channel shoal capacitor at cell 11 (24 km2) for 2-layer physical model
    shoal_s = float(np.mean(blk.salinities()[11]))
    shoal_area = 24.0e6
    shoal_tau = 3.2 * 3600.0

    w_m2 = 2.0 * math.pi / (12.4206012 * 3600.0)
    w_k1 = 2.0 * math.pi / (23.9344696 * 3600.0)

    # Record hourly mean depth-averaged salinity at 3 key stations:
    # Seaward Bay/Suisun (km 8), Mid-Estuary Transition (km 18), Drinking-Water Intake Zone (km 26)
    n_hours = 14 * 24
    rec_km8 = np.zeros(n_hours)
    rec_km18 = np.zeros(n_hours)
    rec_km26 = np.zeros(n_hours)
    b_prev = None

    for k in range(n_steps):
        t_s = (k + 1) * dt
        t_h = t_s / 3600.0
        # Spring-neap + M2 + K1 astronomical tide + coherent subtidal storm surge perturbation
        sn_env = 1.0 + 0.24 * math.cos(2.0 * math.pi * (t_h / (14.765 * 24.0)))
        z_tide = sn_env * (0.68 * math.sin(w_m2 * t_s) + 0.22 * math.sin(w_k1 * t_s)) + float(wl_pert[k])
        s_sea = float(np.clip(s_sea_base + s_sea_pert[k], 22.0, 34.5))

        # True base river hydrograph has a Day-6 moderate freshet wave (240 -> 920 -> 280 m3/s), shifted by q_time_shift_h & scaled by q_mult
        t_eff_d = (t_h - q_time_shift_h) / 24.0
        q_base = 240.0 + 680.0 * math.exp(-0.5 * (((t_eff_d - 6.2) / 1.4) ** 2))
        q_riv = float(np.clip(q_base * q_mult_series[k], 80.0, 3500.0))

        sea_prof = [0.91 * s_sea, 1.04 * s_sea] if layers == 2 else [0.975 * s_sea]
        b_now = [("level", z_tide, [-6.0] * (layers - 1), sea_prof), ("flow", q_riv, [], [0.15])]
        blk.advance(dt, b_now if b_prev is None else b_prev, b_now, (0.0, 0.0), (0.0, 0.0))
        b_prev = b_now

        if layers == 2:
            lv, sal = blk.levels(), blk.salinities()
            ci = 11
            h_tot = max(float(lv[ci][0] - beds[ci]), 1.0)
            h0 = np.clip(float(lv[ci][0] - lv[ci][1]), 0.2 * h_tot, 0.8 * h_tot)
            a0, a1 = h0 * widths[ci], (h_tot - h0) * widths[ci]
            v_c0 = a0 * dx
            v_sh = shoal_area * max(float(lv[ci][0] - (-1.6)), 0.4)
            v_ex = min((v_sh / shoal_tau) * dt, 0.25 * v_c0)
            dm = v_ex * (shoal_s - float(sal[ci][0]))
            sc_new = max((v_c0 * float(sal[ci][0]) + dm) / v_c0, 0.0)
            shoal_s = max((v_sh * shoal_s - dm) / v_sh, 0.0)
            blk.set_cell(ci, [a0, a1], [sc_new, float(sal[ci][1])])

        sal_now = blk.salinities()
        hr_idx = k // 6
        rec_km8[hr_idx] += float(np.mean(sal_now[8])) / 6.0
        rec_km18[hr_idx] += float(np.mean(sal_now[18])) / 6.0
        rec_km26[hr_idx] += float(np.mean(sal_now[26])) / 6.0

    return {
        "member_id": member_id,
        "wall_s": round(time.perf_counter() - t0, 3),
        "km8": rec_km8,
        "km18": rec_km18,
        "km26": rec_km26,
    }


def crps_empirical(ens_vals: np.ndarray, truth_vals: np.ndarray) -> float:
    """Exact empirical Continuous Ranked Probability Score E|X - y| - 0.5 E|X - X'| averaged over timestamps."""
    # ens_vals: (M, T), truth_vals: (T,)
    term1 = np.mean(np.abs(ens_vals - truth_vals[None, :]), axis=0)
    # Sort ensemble at each t for O(M log M) exact Gini mean difference
    s = np.sort(ens_vals, axis=0)
    m = s.shape[0]
    weights = (2 * np.arange(1, m + 1) - m - 1)[:, None]
    gini = np.sum(weights * s, axis=0) / (m * m)
    return float(np.mean(term1 - gini))


def main():
    t0 = time.perf_counter()
    EXP_DIR.mkdir(parents=True, exist_ok=True)
    print("=== CAMPAIGN C11: 32-MEMBER PARALLEL 14-DAY FORECAST ENSEMBLE & ERROR BUDGET ===", flush=True)
    rng = np.random.default_rng(20261208)
    n_steps = int(14 * 86400 // 600)
    dt = 600.0
    zeros = np.zeros(n_steps)
    ones = np.ones(n_steps)

    # Build batch of jobs:
    # - Job 0: Ground-truth 14-day realization (2-layer + shoal, init_scale = 13.5 km, perturbed "nature" weather)
    # - Job 1: Deterministic 2-layer control forecast (no ensemble spread, mean forecast forcing)
    # - Job 2: Deterministic 1D constant-dispersion physics forecast (isolates structural 1D vs 2L+shoal error!)
    # - Jobs 100..131: Full 32-member coherent multi-source ensemble (IC + River Q + Ocean Surge/Salinity)
    # - Jobs 200..215: 16-member IC-only ensemble (isolates initial-condition variance decay Days 1->14)
    # - Jobs 300..315: 16-member River-Q-only ensemble (isolates upstream hydrological forecast variance Days 1->14)
    # - Jobs 400..415: 16-member Ocean-only ensemble (isolates coastal surge & shelf salinity variance Days 1->14)
    jobs = []

    # Nature truth draws one realistic coherent weather/river realization from the same prior distribution
    true_ic = 13.5 + float(rng.normal(0.0, 0.95))
    true_wl = generate_ar1(rng, n_steps, dt, 2.8, 0.18)
    true_ss = generate_ar1(rng, n_steps, dt, 3.5, 1.4)
    true_qm = np.exp(generate_ar1(rng, n_steps, dt, 4.5, 0.22))
    true_qt = float(rng.normal(0.0, 10.0))
    jobs.append(("truth", 2, true_ic, true_wl, true_ss, true_qm, true_qt))

    # Deterministic control (2L+shoal) & 1D structural baseline (both issued from best t=0 analysis mean = 13.5 km)
    jobs.append(("det_2L_control", 2, 13.5, zeros, zeros, ones, 0.0))
    jobs.append(("det_1D_physics", 1, 13.5, zeros, zeros, ones, 0.0))

    # 32-member full ensemble
    t_full0 = time.perf_counter()
    full_jobs = []
    for m in range(32):
        ic_m = 13.5 + float(rng.normal(0.0, 0.95))
        wl_m = generate_ar1(rng, n_steps, dt, 2.8, 0.18)
        ss_m = generate_ar1(rng, n_steps, dt, 3.5, 1.4)
        qm_m = np.exp(generate_ar1(rng, n_steps, dt, 4.5, 0.22))
        qt_m = float(rng.normal(0.0, 10.0))
        full_jobs.append((f"full_{m}", 2, ic_m, wl_m, ss_m, qm_m, qt_m))

    # Benchmark pure 32-member 14-day parallel wall-clock time across 32 vCPUs!
    full_out = {}
    with cf.ProcessPoolExecutor(max_workers=32) as pool:
        for res in pool.map(run_single_14day_member, full_jobs):
            full_out[res["member_id"]] = res
    wall_32mem_14d_s = round(time.perf_counter() - t_full0, 3)

    # Run attribution & reference batch (truth + controls + 3 x 16-member single-source attribution ensembles = 51 jobs across 32 vCPUs)
    for m in range(16):
        jobs.append((f"ic_{m}", 2, 13.5 + float(rng.normal(0.0, 0.95)), zeros, zeros, ones, 0.0))
        jobs.append((f"riv_{m}", 2, 13.5, zeros, zeros, np.exp(generate_ar1(rng, n_steps, dt, 4.5, 0.22)), float(rng.normal(0.0, 10.0))))
        jobs.append((f"ocn_{m}", 2, 13.5, generate_ar1(rng, n_steps, dt, 2.8, 0.18), generate_ar1(rng, n_steps, dt, 3.5, 1.4), ones, 0.0))

    other_out = {}
    with cf.ProcessPoolExecutor(max_workers=32) as pool:
        for res in pool.map(run_single_14day_member, jobs):
            other_out[res["member_id"]] = res

    truth = other_out["truth"]
    det_2l = other_out["det_2L_control"]
    det_1d = other_out["det_1D_physics"]

    # Build lead-day variance attribution & probabilistic skill table across Lead Days 1, 2, 3, 5, 7, 10, 14 at Mid-Estuary (km 18) & Intake (km 26)
    lead_days = [1, 2, 3, 5, 7, 10, 14]
    station_reports = {}

    for st_key in ("km8", "km18", "km26"):
        ens_full = np.array([full_out[f"full_{m}"][st_key] for m in range(32)])   # (32, 336)
        ens_ic = np.array([other_out[f"ic_{m}"][st_key] for m in range(16)])
        ens_riv = np.array([other_out[f"riv_{m}"][st_key] for m in range(16)])
        ens_ocn = np.array([other_out[f"ocn_{m}"][st_key] for m in range(16)])
        y_true = truth[st_key]
        y_det2l = det_2l[st_key]
        y_det1d = det_1d[st_key]

        by_day = {}
        for d_num in lead_days:
            h0, h1 = (d_num - 1) * 24, d_num * 24
            var_ic = float(np.mean(np.var(ens_ic[:, h0:h1], axis=0, ddof=1)))
            var_riv = float(np.mean(np.var(ens_riv[:, h0:h1], axis=0, ddof=1)))
            var_ocn = float(np.mean(np.var(ens_ocn[:, h0:h1], axis=0, ddof=1)))
            var_phys = float(np.mean((y_det1d[h0:h1] - y_det2l[h0:h1]) ** 2))
            var_sum = max(var_ic + var_riv + var_ocn + var_phys, 1e-9)

            ens_mean = np.mean(ens_full[:, h0:h1], axis=0)
            ens_sd = np.std(ens_full[:, h0:h1], axis=0, ddof=1)
            rmse_ens_mean = float(np.sqrt(np.mean((ens_mean - y_true[h0:h1]) ** 2)))
            rmse_det_2l = float(np.sqrt(np.mean((y_det2l[h0:h1] - y_true[h0:h1]) ** 2)))
            rmse_det_1d = float(np.sqrt(np.mean((y_det1d[h0:h1] - y_true[h0:h1]) ** 2)))
            crps_d = crps_empirical(ens_full[:, h0:h1], y_true[h0:h1])
            det_mae_d = float(np.mean(np.abs(y_det2l[h0:h1] - y_true[h0:h1])))

            q05 = np.percentile(ens_full[:, h0:h1], 5, axis=0)
            q95 = np.percentile(ens_full[:, h0:h1], 95, axis=0)
            cov90 = float(np.mean((y_true[h0:h1] >= q05) & (y_true[h0:h1] <= q95)))

            by_day[f"day_{d_num}"] = {
                "ens_mean_rmse_psu": round(rmse_ens_mean, 4),
                "det_2L_rmse_psu": round(rmse_det_2l, 4),
                "det_1D_rmse_psu": round(rmse_det_1d, 4),
                "crps_psu": round(crps_d, 4),
                "det_mae_psu": round(det_mae_d, 4),
                "crps_vs_det_mae_improvement_pct": round(100.0 * (1.0 - crps_d / max(det_mae_d, 1e-6)), 2),
                "ens_spread_sd_psu": round(float(np.mean(ens_sd)), 4),
                "pi90_empirical_coverage": round(cov90, 3),
                "variance_budget_shares_pct": {
                    "initial_condition_pct": round(100.0 * var_ic / var_sum, 1),
                    "river_inflow_drift_pct": round(100.0 * var_riv / var_sum, 1),
                    "ocean_surge_salinity_pct": round(100.0 * var_ocn / var_sum, 1),
                    "internal_1d_vs_2l_physics_pct": round(100.0 * var_phys / var_sum, 1),
                },
            }

        # Overall 14-day probabilistic exceedance Brier score at threshold (2.0 psu at km26 intake, 10.0 psu at km18, 20.0 psu at km8)
        thresh = {"km26": 2.0, "km18": 10.0, "km8": 20.0}[st_key]
        p_ens = np.mean(ens_full > thresh, axis=0)
        p_det = (y_det2l > thresh).astype(float)
        o_bin = (y_true > thresh).astype(float)
        brier_ens = float(np.mean((p_ens - o_bin) ** 2))
        brier_det = float(np.mean((p_det - o_bin) ** 2))

        station_reports[st_key] = {
            "overall_14d_crps_psu": round(crps_empirical(ens_full, y_true), 4),
            "overall_14d_det_2L_mae_psu": round(float(np.mean(np.abs(y_det2l - y_true))), 4),
            "overall_14d_det_1D_mae_psu": round(float(np.mean(np.abs(y_det1d - y_true))), 4),
            "overall_pi90_coverage": round(float(np.mean((y_true >= np.percentile(ens_full, 5, axis=0)) & (y_true <= np.percentile(ens_full, 95, axis=0)))), 4),
            "threshold_psu": thresh,
            "brier_score_32mem_ensemble": round(brier_ens, 5),
            "brier_score_deterministic": round(brier_det, 5),
            "lead_days": by_day,
        }

    summary = {
        "campaign": "C11_32Member_14Day_Ensemble_Horizon_and_Error_Budget_20261208",
        "elapsed_wall_s": round(time.perf_counter() - t0, 2),
        "wall_32member_14day_parallel_32vcpu_s": wall_32mem_14d_s,
        "stations": station_reports,
    }
    out_p = EXP_DIR / "summary.json"
    out_p.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"=== CAMPAIGN C11 COMPLETE in {summary['elapsed_wall_s']}s (32-member 14d wall={wall_32mem_14d_s}s) -> {out_p} ===", flush=True)
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()

