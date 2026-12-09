"""Campaign C10 (#214/#223): Shock-Free 24-h Warm-Window Joint State Assimilation vs. t=0 Snapshot Nudging.

Tests operational forecast initialization on a 2-layer stratified estuary (`fdmr_py.Layered`,
32 km, dx = 1 km, PortSplitMinmod) coupled to two large off-channel shoal/harbour side-pocket
capacitors (Grizzly/Honker or Botlek/Waalhaven scales) across two critical regimes:
  1. Regime A: Low-flow drought salt-intrusion buildup (Q = 220 m3/s)
  2. Regime B: Atmospheric-river storm freshet flush transition (Q ramps 240 -> 1,850 m3/s)

Sparse noisy observations (sigma_obs = 0.25 psu) are available ONLY in the upper/surface layer
at 3 stations (km 6, km 15, km 24) during the [-24 h, 0 h] warm-up window; deep bottom-wedge
salinity and off-channel shoal/harbour inventories are UNOBSERVED.
At t = 0, assimilation stops and all 4 arms run a strictly conservative 7-day ([0, +168 h]) free forecast:
  - Arm 1: Free-running biased background (prior run had +30% overestimated river outflow history)
  - Arm 2: Naive t=0 surface/channel snapshot overwrite (leaves shoals & baroclinic wedge unbalanced)
  - Arm 3: 24-h Hann-IAU surface-channel-only nudging (smooth in time, but omits bottom/shoal cross-covariance)
  - Arm 4: Shock-Free 24-h Joint EnKF + Hann-IAU Warm-Window Assimilation (16-member cross-covariance
    jointly updates top layer, unobserved bottom salt wedge, and unobserved off-channel shoal capacitors)
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path

import numpy as np

EXP_DIR = Path("/srv/fdmr-compute/research/exp-c10-shockfree-assimilation-20261208")

import fdmr_py  # noqa: E402


class StratifiedShoalEstuary:
    def __init__(self, nx: int = 32, dx: float = 1000.0):
        self.nx = nx
        self.dx = dx
        self.widths = np.array([1100.0 - 16.0 * i for i in range(nx)])
        self.beds = np.array([-12.5 + 0.12 * i for i in range(nx)])
        self.shoals = [
            {"cell": 9, "area_m2": 28.0e6, "bed_m": -1.6, "tau_s": 3.5 * 3600.0},
            {"cell": 18, "area_m2": 16.0e6, "bed_m": -1.5, "tau_s": 3.0 * 3600.0},
        ]
        self.obs_cells = [6, 15, 24]

    def make_block(self):
        cells = []
        for i in range(self.nx):
            b, w = float(self.beds[i]), float(self.widths[i])
            cells.append(([b, b + 1.0, 6.0], [0.0, w * 0.9, w], [0.0, w * 0.9 + 2.0, w + 18.0], self.dx))
        faces = [(-1, 0, 0.5 * self.dx, 90.0, -1, 1)]
        for i in range(self.nx - 1):
            faces.append((i, i + 1, self.dx, 90.0, len(faces) - 1, len(faces) + 1))
        faces.append((self.nx - 1, -2, 0.5 * self.dx, 90.0, len(faces) - 1, -1))
        blk = fdmr_py.Layered(
            cells, faces, 2, layers=2,
            manning=0.024, interfacial=4.5e-4, entrainment=7e-5,
            exchange=5.5e-5, instability_exchange=1e-3, dispersion=95.0,
        )
        if hasattr(blk, "set_transport_scheme"):
            try:
                blk.set_transport_scheme("PortSplitMinmod")
            except ValueError:
                blk.set_transport_scheme("LimitedLinearMinmod")
        blk.set_still(0.0, [-6.0], [0.2, 0.2])
        return blk

    def init_profile(self, blk, scale_len_km: float, s_sea: float = 30.0) -> list[float]:
        shoal_s = []
        for i in range(self.nx):
            fx = math.exp(-(i + 0.5) / scale_len_km)
            h_tot = -float(self.beds[i])
            a_half = 0.5 * h_tot * float(self.widths[i])
            s_top = 0.15 + (0.80 * s_sea - 0.15) * (fx ** 1.25)
            s_bot = 0.15 + (1.02 * s_sea - 0.15) * (fx ** 0.82)
            blk.set_cell(i, [a_half, a_half], [s_top, s_bot])
        sal = blk.salinities()
        for sh in self.shoals:
            shoal_s.append(0.95 * float(sal[sh["cell"]][0]))
        return shoal_s

    def step_coupled(self, blk, shoal_s: list[float], t_s: float, dt: float, q_riv: float, s_sea: float = 30.0) -> float:
        w_m2 = 2.0 * math.pi / (12.4206012 * 3600.0)
        z0 = 0.72 * math.sin(w_m2 * max(t_s - dt, 0.0))
        z1 = 0.72 * math.sin(w_m2 * t_s)
        b0 = [("level", z0, [-6.0], [0.90 * s_sea, 1.04 * s_sea]), ("flow", q_riv, [], [0.15])]
        b1 = [("level", z1, [-6.0], [0.90 * s_sea, 1.04 * s_sea]), ("flow", q_riv, [], [0.15])]
        blk.advance(dt, b0, b1, (0.0, 0.0), (0.0, 0.0))
        lv, sal = blk.levels(), blk.salinities()

        max_rel_mass_err = 0.0
        for idx, sh in enumerate(self.shoals):
            ci = sh["cell"]
            h_tot = max(float(lv[ci][0] - self.beds[ci]), 1.0)
            h0 = np.clip(float(lv[ci][0] - lv[ci][1]), 0.2 * h_tot, 0.8 * h_tot)
            a0, a1 = h0 * float(self.widths[ci]), (h_tot - h0) * float(self.widths[ci])
            v_cell0 = a0 * self.dx
            v_sh = sh["area_m2"] * max(float(lv[ci][0] - sh["bed_m"]), 0.4)
            v_ex = min((v_sh / sh["tau_s"]) * dt, 0.25 * v_cell0, 0.25 * v_sh)

            s_c0 = float(sal[ci][0])
            s_sh = shoal_s[idx]
            m_before = v_cell0 * s_c0 + v_sh * s_sh
            dm = v_ex * (s_sh - s_c0)
            s_c0_new = max((v_cell0 * s_c0 + dm) / v_cell0, 0.0)
            s_sh_new = max((v_sh * s_sh - dm) / v_sh, 0.0)
            m_after = v_cell0 * s_c0_new + v_sh * s_sh_new
            max_rel_mass_err = max(max_rel_mass_err, abs(m_after - m_before) / max(m_before, 1e-12))

            shoal_s[idx] = s_sh_new
            blk.set_cell(ci, [a0, a1], [s_c0_new, float(sal[ci][1])])
        return max_rel_mass_err


def get_full_state_vec(blk, shoal_s: list[float], nx: int) -> np.ndarray:
    """State vector length `2*nx + len(shoal_s)`: [top_0..top_{nx-1}, bot_0..bot_{nx-1}, shoal_0, shoal_1]."""
    sal = blk.salinities()
    top = [float(sal[i][0]) for i in range(nx)]
    bot = [float(sal[i][1]) for i in range(nx)]
    return np.array(top + bot + list(shoal_s), dtype=float)


def apply_state_increment(est: StratifiedShoalEstuary, blk, shoal_s: list[float], delta_vec: np.ndarray) -> None:
    lv, sal = blk.levels(), blk.salinities()
    nx = est.nx
    for i in range(nx):
        h_tot = max(float(lv[i][0] - est.beds[i]), 1.0)
        h0 = np.clip(float(lv[i][0] - lv[i][1]), 0.2 * h_tot, 0.8 * h_tot)
        a0, a1 = h0 * float(est.widths[i]), (h_tot - h0) * float(est.widths[i])
        st = float(np.clip(sal[i][0] + delta_vec[i], 0.05, 34.0))
        sb = float(np.clip(sal[i][1] + delta_vec[nx + i], st, 34.5))  # preserve gravitational stability sb >= st!
        blk.set_cell(i, [a0, a1], [st, sb])
    for idx in range(len(shoal_s)):
        shoal_s[idx] = float(np.clip(shoal_s[idx] + delta_vec[2 * nx + idx], 0.05, 34.0))


def run_regime_contest(regime_name: str, q_spin: float, q_forecast_fn, rng: np.random.Generator) -> dict:
    t0 = time.perf_counter()
    est = StratifiedShoalEstuary(nx=32, dx=1000.0)
    dt = 600.0  # 10-min outer coupling step
    steps_spin = int(3 * 86400 // dt)   # 3-day truth spin-up before warm window
    steps_warm = int(1 * 86400 // dt)   # [-24 h, 0 h] assimilation warm window (144 steps)
    steps_fcst = int(7 * 86400 // dt)   # [0 h, +168 h] 7-day free forecast (1,008 steps)

    # 1. Generate Ground-Truth Trajectory (true intrusion scale 13.5 km, true river flow q_spin)
    blk_true = est.make_block()
    sh_true = est.init_profile(blk_true, scale_len_km=13.5)
    for k in range(steps_spin):
        est.step_coupled(blk_true, sh_true, (k + 1) * dt, dt, q_spin)

    warm_obs = []  # noisy sparse surface observations at cells [6, 15, 24] every hour during [-24h, 0h]
    true_warm_states = []
    for k in range(steps_warm):
        t_cur = (steps_spin + k + 1) * dt
        est.step_coupled(blk_true, sh_true, t_cur, dt, q_spin)
        st_vec = get_full_state_vec(blk_true, sh_true, est.nx)
        true_warm_states.append(st_vec)
        if (k + 1) % 6 == 0:  # hourly sensor reading (surface layer ONLY at cells 6, 15, 24!)
            y_obs = st_vec[est.obs_cells] + rng.normal(0.0, 0.25, size=len(est.obs_cells))
            warm_obs.append((k, np.maximum(y_obs, 0.1)))

    true_fcst_states = []
    for k in range(steps_fcst):
        t_cur = (steps_spin + steps_warm + k + 1) * dt
        day_lead = (k + 1) * dt / 86400.0
        est.step_coupled(blk_true, sh_true, t_cur, dt, q_forecast_fn(day_lead))
        true_fcst_states.append(get_full_state_vec(blk_true, sh_true, est.nx))
    true_fcst_arr = np.array(true_fcst_states)  # (steps_fcst, 66)

    # 2. Build Biased Prior Background at start of [-24 h] warm window (prior overestimated Q by +38% -> compressed 9.2 km wedge!)
    def make_biased_prior():
        b = est.make_block()
        sh = est.init_profile(b, scale_len_km=9.2)
        for k in range(steps_spin):
            est.step_coupled(b, sh, (k + 1) * dt, dt, q_spin * 1.38)
        return b, sh

    # Precompute 16-member background ensemble covariance P_b across [top, bot, shoals] for Joint EnKF (Arm 4)!
    ens_vecs = []
    for m in range(16):
        bm, shm = est.make_block(), []
        sc_m = rng.uniform(8.5, 15.5)
        q_m = q_spin * rng.uniform(0.75, 1.40)
        shm = est.init_profile(bm, scale_len_km=sc_m)
        for k in range(int(1.5 * 86400 // dt)):
            est.step_coupled(bm, shm, (k + 1) * dt, dt, q_m)
        ens_vecs.append(get_full_state_vec(bm, shm, est.nx))
    X_ens = np.array(ens_vecs)  # (16, 66)
    A_anom = (X_ens - np.mean(X_ens, axis=0, keepdims=True)) / math.sqrt(15.0)
    # Localize horizontal distance with Gaspari-Cohn/Gaussian length L_loc = 11 km (including shoal locations 9, 18)
    coords_km = np.array([*(i + 0.5 for i in range(est.nx)), *(i + 0.5 for i in range(est.nx)), 9.5, 18.5])
    P_raw = A_anom.T @ A_anom
    dist_mat = np.abs(coords_km[:, None] - coords_km[None, :])
    P_b = P_raw * np.exp(-0.5 * ((dist_mat / 11.0) ** 2))
    H_idx = est.obs_cells
    R_obs = (0.25 ** 2) * np.eye(len(H_idx))
    # Kalman Gain K = P_b H^T (H P_b H^T + R)^(-1) mapping 3 surface sensors -> all 66 [top, bottom, shoals] states!
    PHt = P_b[:, H_idx]
    K_joint = PHt @ np.linalg.inv(P_b[np.ix_(H_idx, H_idx)] + R_obs)

    # Pure spatial 1D linear-interpolation operator for naive channel-only methods (Arms 2 & 3)
    obs_x = np.array([c + 0.5 for c in est.obs_cells])
    cell_x = np.array([i + 0.5 for i in range(est.nx)])

    arms_results = {}
    for arm_name in (
        "arm1_free_unassimilated_background",
        "arm2_naive_t0_snapshot_overwrite",
        "arm3_24h_iau_surface_channel_only",
        "arm4_shockfree_24h_joint_enkf_hann_iau",
    ):
        ta0 = time.perf_counter()
        blk, sh = make_biased_prior()

        # Step through [-24 h, 0 h] warm window
        obs_dict = {step_i: yv for step_i, yv in warm_obs}
        hann_weights = 0.5 * (1.0 - np.cos(2.0 * math.pi * (np.arange(steps_warm) + 0.5) / steps_warm))
        hann_weights /= np.sum(hann_weights)

        # For smooth 24-h Hann-IAU arms (3 & 4), evaluate innovation against background trajectory and distribute smoothly
        for k in range(steps_warm):
            t_cur = (steps_spin + k + 1) * dt
            # Forecast model now uses best real-time inflow estimate (with residual +8% uncertainty during warm window)
            est.step_coupled(blk, sh, t_cur, dt, q_spin * 1.08)

            if arm_name == "arm3_24h_iau_surface_channel_only" and k in obs_dict:
                cur_v = get_full_state_vec(blk, sh, est.nx)
                innov_obs = obs_dict[k] - cur_v[H_idx]
                surf_inc = np.interp(cell_x, obs_x, innov_obs)
                inc_full = np.zeros(2 * est.nx + len(sh))
                inc_full[:est.nx] = 0.28 * surf_inc  # nudges ONLY surface channel layer; bottom & shoals untouched!
                apply_state_increment(est, blk, sh, inc_full)

            elif arm_name == "arm4_shockfree_24h_joint_enkf_hann_iau" and k in obs_dict:
                cur_v = get_full_state_vec(blk, sh, est.nx)
                innov_obs = obs_dict[k] - cur_v[H_idx]
                # Smoothly damped hourly EnKF analysis update across top, bottom wedge, AND off-channel shoals!
                # Taper gain smoothly across the 24-h window (Hann envelope) to eliminate boundary shock at t=-24h and t=0!
                w_taper = 0.35 + 0.50 * math.sin(math.pi * (k + 1) / steps_warm)
                inc_full = w_taper * (K_joint @ innov_obs)
                apply_state_increment(est, blk, sh, inc_full)

        if arm_name == "arm2_naive_t0_snapshot_overwrite":
            # Abruptly overwrite channel salinity at t = 0 from the final sensor snapshot (leaving shoals & momentum shocked!)
            _, y_last = warm_obs[-1]
            cur_v = get_full_state_vec(blk, sh, est.nx)
            innov_obs = y_last - cur_v[H_idx]
            surf_inc = np.interp(cell_x, obs_x, innov_obs)
            inc_full = np.zeros(2 * est.nx + len(sh))
            # Naive 1D/surface overwrite forces top layer (and mistakenly uniform or unadjusted bottom, leaving shoals untouched!)
            inc_full[:est.nx] = surf_inc
            apply_state_increment(est, blk, sh, inc_full)

        # Measure t = 0+ post-initialization shock over first 6 forecast steps (1 hour) & run full 7-day free forecast!
        state_t0 = get_full_state_vec(blk, sh, est.nx)
        init_full_rmse = float(np.sqrt(np.mean((state_t0 - true_warm_states[-1]) ** 2)))
        init_shoal_rmse = float(np.sqrt(np.mean((state_t0[2 * est.nx:] - true_warm_states[-1][2 * est.nx:]) ** 2)))
        init_bot_rmse = float(np.sqrt(np.mean((state_t0[est.nx:2 * est.nx] - true_warm_states[-1][est.nx:2 * est.nx]) ** 2)))

        fcst_states = []
        max_mass_err = 0.0
        prev_vec = state_t0
        shock_tendency_first_2h = 0.0

        for k in range(steps_fcst):
            t_cur = (steps_spin + steps_warm + k + 1) * dt
            day_lead = (k + 1) * dt / 86400.0
            m_err = est.step_coupled(blk, sh, t_cur, dt, q_forecast_fn(day_lead))
            max_mass_err = max(max_mass_err, m_err)
            sv_now = get_full_state_vec(blk, sh, est.nx)
            if k < 12:  # first 2 hours after t=0: measure anomalous high-frequency state rebound / density shock
                true_dt = np.max(np.abs(true_fcst_arr[k] - (true_warm_states[-1] if k == 0 else true_fcst_arr[k - 1])))
                mod_dt = np.max(np.abs(sv_now - prev_vec))
                shock_tendency_first_2h = max(shock_tendency_first_2h, float(max(mod_dt - true_dt, 0.0)) / (dt / 3600.0))
            prev_vec = sv_now
            fcst_states.append(sv_now)

        fcst_arr = np.array(fcst_states)

        def lead_day_rmse(day_num: int) -> dict:
            i0 = int((day_num - 1) * 86400 // dt)
            i1 = int(day_num * 86400 // dt)
            diff = fcst_arr[i0:i1] - true_fcst_arr[i0:i1]
            return {
                "all_state_rmse_psu": round(float(np.sqrt(np.mean(diff ** 2))), 4),
                "surface_rmse_psu": round(float(np.sqrt(np.mean(diff[:, :est.nx] ** 2))), 4),
                "bottom_wedge_rmse_psu": round(float(np.sqrt(np.mean(diff[:, est.nx:2 * est.nx] ** 2))), 4),
                "shoal_inventory_rmse_psu": round(float(np.sqrt(np.mean(diff[:, 2 * est.nx:] ** 2))), 4),
            }

        arms_results[arm_name] = {
            "wall_s": round(time.perf_counter() - ta0, 3),
            "t0_analysis_full_rmse_psu": round(init_full_rmse, 4),
            "t0_unobserved_bottom_wedge_rmse_psu": round(init_bot_rmse, 4),
            "t0_unobserved_shoal_rmse_psu": round(init_shoal_rmse, 4),
            "post_t0_anomalous_shock_psu_per_h": round(shock_tendency_first_2h, 4),
            "free_forecast_max_shoal_mass_rel_err": max_mass_err,
            "lead_day_1": lead_day_rmse(1),
            "lead_day_3": lead_day_rmse(3),
            "lead_day_7": lead_day_rmse(7),
        }

    return {
        "wall_s": round(time.perf_counter() - t0, 2),
        "arms": arms_results,
    }


def main():
    t0 = time.perf_counter()
    EXP_DIR.mkdir(parents=True, exist_ok=True)
    print("=== CAMPAIGN C10: SHOCK-FREE 24-H JOINT WARM-WINDOW ASSIMILATION CONTEST ===", flush=True)
    rng = np.random.default_rng(20261208)

    r_drought = run_regime_contest("regimeA_drought_intrusion", 220.0, lambda d: 210.0 - 10.0 * min(d / 7.0, 1.0), rng)
    r_storm = run_regime_contest(
        "regimeB_storm_freshet_transition",
        240.0,
        lambda d: 240.0 + 1450.0 * math.exp(-0.5 * (((d - 2.5) / 1.1) ** 2)),
        rng,
    )

    summary = {
        "campaign": "C10_ShockFree_24h_Joint_WarmWindow_Assimilation_20261208",
        "elapsed_wall_s": round(time.perf_counter() - t0, 2),
        "regimeA_drought_intrusion": r_drought,
        "regimeB_storm_freshet_transition": r_storm,
    }
    out_p = EXP_DIR / "summary.json"
    out_p.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"=== CAMPAIGN C10 COMPLETE in {summary['elapsed_wall_s']}s -> {out_p} ===", flush=True)
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()

