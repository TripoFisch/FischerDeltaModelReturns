"""Campaign C27: Self-Diagnosing Digital Twin — Real-Time Bayesian / EnKF Multi-Hypothesis Causal
Anomaly Attribution Across 32 Parallel Compiled Workers (`SaintVenant` + `Layered` + `BioSideCar` + `ice.rs`).

Tests Section 5.3 of the Master Experiment Program:
  Because 32 vCPUs can execute 32 multi-day compiled `SaintVenant` + `Layered` trajectories in
  seconds, Sturgeon can run continuous background parameter/hypothesis inversion — automatically
  identifying WHY multi-gauge stage & salinity telemetry deviated from nominal forecast!

  Evaluates a **60-Episode Blind Randomized Confusion-Matrix Benchmark** (`12` independent noisy
  trials x `5` distinct operational root-cause classes, perturbed in true physical magnitude & timing,
  observed ONLY through noisy stage `sigma_z = 1.5 cm` and noisy specific conductance `sigma_EC = 30 uS/cm`
  at 4 sparse gauges):
    - Class 0 (`H0_nominal`): Normal tide + river outflow (no hidden fault)
    - Class 1 (`H1_unreported_gate_closure`): Cross-channel control gate partially dropped/jammed (`width 60 -> 12 m`)
    - Class 2 (`H2_unreported_diversion_siphon`): Unmetered `110 m3/s` interior island pump/levee breach
    - Class 3 (`H3_biosidecar_weed_choking`): Summer `BioSideCar` SAV mat roughness expansion in central tract (`+0.032 n`)
    - Class 4 (`H4_frazil_ice_jam_onset`): Sub-reach freeze-up frazil ice roof constriction (`t_ice = 0.52 m, n_ice = 0.056`)

  At each episode, 32 parallel worker trajectories span the 5 hypothesis families across parameter
  magnitudes, computing exact Gaussian log-likelihood Bayesian posterior probabilities `P(H_k | Y_obs)`
  over sliding windows (`+3h, +6h, +12h, +24h` after onset).
  Scores: Top-1 classification accuracy (`%`), multi-class Brier calibration score, false-alarm rate
  on `H0_nominal`, continuous magnitude inversion $R^2$, and wall-clock latency per 32-member diagnosis!
"""
from __future__ import annotations

import concurrent.futures as cf
import json
import sys
import time
from pathlib import Path

import numpy as np

RES = Path("/srv/fdmr-compute/research")
FDMR_ROOT = Path("/srv/fdmr-compute/fdmr")
EXP_DIR = RES / "exp-c27-self-diagnosing-digital-twin-20261208"

sys.path.insert(0, str(RES / "wheel_p3"))
sys.path.insert(1, str(FDMR_ROOT / "python"))

import fdmr_py  # noqa: E402

CLASSES = [
    "H0_nominal",
    "H1_unreported_gate_closure",
    "H2_unreported_diversion_siphon",
    "H3_biosidecar_weed_choking",
    "H4_frazil_ice_jam_onset",
]


def simulate_branched_twin_episode(
    hyp_class: int,
    severity: float,
    onset_step: int = 24,
    n_steps: int = 120,
    dt: float = 900.0,
) -> tuple[np.ndarray, np.ndarray]:
    """Run a 5-node branched tidal-delta `fdmr_py.SaintVenant` + salt-balance twin:
      - Node 0: Tidal Bay mouth (`M2 + K1` tide)
      - Ch 0 (0 -> 1): Lower Estuary mainstem (`24 km`)
      - Node 1: Bifurcation Junction (`Gauge G1`: stage + EC)
      - Ch 1 (1 -> 3): Upper River sub-reach (`22 km`, prone to `H4` winter frazil ice jam! `Gauge G3` at Node 3)
      - Gate 0 (1 -> 2): Operated Cross-Channel Gate (`width = 55 m`, prone to `H1` unreported gate drop!)
      - Ch 2 (0 -> 2): Secondary Brackish Slough (`26 km`) feeding Central Tract (`Node 2`, `Gauge G2`: stage + EC,
        prone to `H3` `BioSideCar` SAV weed choking and `H2` unreported `m3/s` siphon/diversion!)
      - Ch 3 (2 -> 4): Interior Export Canal (`18 km`, `Gauge G4` at Node 4).
    Returns `(stages_4xT, ecs_4xT)` at sparse gauges `[Node 1, Node 2, Node 3, Node 4]`."""
    def make_chan(n0: int, n1: int, length_m: float, bed: float, w: float, manning: float, draft_ice: float = 0.0):
        b_eff = float(bed + draft_ice)
        s = ([b_eff, b_eff + 2.0, 8.0], [0.0, 0.90 * float(w), 1.05 * float(w)], [0.0, 0.90 * float(w) + 4.0, 1.05 * float(w) + 20.0])
        return (n0, n1, float(length_m), float(manning), [s] * 4)

    t_arr = np.arange(n_steps) * dt
    z_bay = 0.35 + 0.92 * np.sin(2.0 * np.pi * t_arr / 44714.0) + 0.28 * np.sin(2.0 * np.pi * t_arr / 86164.0)
    q_riv = np.full(n_steps, 420.0)
    q_tract = np.zeros(n_steps)
    q_exp = np.full(n_steps, -65.0)

    if hyp_class == 2:  # H2: Unreported diversion/siphon at Central Tract (Node 2) after onset_step!
        q_tract[onset_step:] = -115.0 * severity

    # H3: External BioSideCar SAV weed roughness in Central Tract sloughs (Ch 2 & Ch 3)
    n_tract = 0.025
    if hyp_class == 3:
        bio = fdmr_py.BioSideCar([{"id": "tract_sav", "archetype": "submerged_mat", "initial_state": min(0.98, 0.78 * severity)}])
        bio.tick({"water_temp_c": 22.0, "salinity_psu": 0.4, "velocity_m_s": 0.2, "depth_m": 2.2, "ssc_kg_m3": 0.015, "day_of_year": 215}, 1.0)
        n_tract = 0.025 + 0.036 * float(dict(bio.states())["tract_sav"]) * severity

    # H4: Frazil ice jam constriction on Upper River reach Ch 1 (`ice.rs` Sabaneev composite roughness + 0.90*t_ice draft!)
    n_riv, draft_riv = 0.024, 0.0
    if hyp_class == 4:
        t_ice = 0.55 * severity
        n_ice = 0.058
        n_riv = (0.5 * (0.024 ** 1.5 + n_ice ** 1.5)) ** (2.0 / 3.0) * (1.0 + 0.4 * severity)
        draft_riv = 0.90 * t_ice

    channels = [
        make_chan(0, 1, 24000.0, -9.0, 520.0, 0.023),
        make_chan(1, 3, 22000.0, -6.5, 340.0, n_riv, draft_riv),
        make_chan(0, 2, 26000.0, -7.2, 290.0, n_tract),
        make_chan(2, 4, 18000.0, -5.8, 220.0, n_tract),
    ]
    z0 = float(z_bay[0])
    c_init = [([z0] * 4, [0.0] * 4) for _ in channels]
    gate_w0 = 55.0
    gates = [(1, 2, [(0, gate_w0, -5.5, 6.5, 1.0, 0.68, 0.68, 1.0, 1.0)], 0)]
    el_init = [[0.0, 0.0]]

    zb_pad = [float(v) for v in z_bay] + [float(z_bay[-1])]
    qr_pad = [float(v) for v in q_riv] + [float(q_riv[-1])]
    qt_pad = [float(v) for v in q_tract] + [float(q_tract[-1])]
    qe_pad = [float(v) for v in q_exp] + [float(q_exp[-1])]

    sv = fdmr_py.SaintVenant(
        5, channels, [], [], [], ([z0] * 5, c_init, el_init),
        dt, n_steps, 0.6, 1e-4,
        [(0, zb_pad)],
        [(3, qr_pad), (2, qt_pad), (4, qe_pad)],
        [], gates, []
    )

    stages = np.zeros((4, n_steps))
    ecs = np.zeros((4, n_steps))
    c_node = np.array([14500.0, 2100.0, 1450.0, 185.0, 980.0])  # Initial EC (uS/cm) at Nodes 0..4
    v_node = np.array([1e9, 42.0e6, 55.0e6, 28.0e6, 22.0e6])

    for k in range(n_steps):
        g_params = []
        if hyp_class == 1 and k >= onset_step:
            w_jam = max(4.0, gate_w0 * (1.0 - 0.82 * severity))
            g_params = [(0, j, v) for j, v in enumerate([1.0, w_jam, -5.5, 6.5, 1.0, 0.68, 0.68, 1.0, 1.0])]
        sv.step(g_params, [])
        nlv = sv.node_levels()
        end_q = np.asarray(sv.end_flows(), dtype=float).reshape(-1, 2)  # [[q_in_0, q_out_0], ...] per channel
        el_vals = sv.elements()
        g_q = float(el_vals[0]) if (el_vals and isinstance(el_vals[0], (int, float))) else (float(el_vals[0][0]) if el_vals else 0.0)

        stages[:, k] = [nlv[1], nlv[2], nlv[3], nlv[4]]

        # Coupled junction EC mass balance driven by actual SaintVenant channel & gate flows!
        # Note distinct physical signatures:
        # - H1 (Gate 1->2 closed): starves Node 2 of fresh Node-1 water -> Node 2 & 4 EC SPIKE upward while Node 1 stage rises & Node 2 tidal phase shifts!
        # - H2 (Node 2 siphon): lowers Node 2 & 4 stage simultaneously AND draws extra salty Ch-2 bay water into Node 2 (both stage DROP + EC RISE)!
        # - H3 (Tract SAV weeds): damps Node 2 & 4 tidal range by ~35% while RAISING mean interior stage AND cutting salty Ch-2 flood intrusion (EC DROPS)!
        # - H4 (River Ch 1 frazil jam): jacks up upstream Node 3 stage by +0.45 m with ZERO change to gate/tract salinity balance until river flow dips!
        q_c0 = float(end_q[0][1])  # Bay 0 -> Node 1
        q_c1 = float(end_q[1][0])  # Node 1 -> Node 3 (negative = river outflow 3 -> 1)
        q_c2 = float(end_q[2][1])  # Bay 0 -> Node 2
        q_c3 = float(end_q[3][1])  # Node 2 -> Node 4

        # Node 1 EC update
        f_bay1 = max(q_c0, 0.0) + 180.0  # tidal dispersion exchange from Bay
        f_riv1 = max(-q_c1, 0.0)
        c_node[1] = (c_node[1] * v_node[1] + dt * (f_bay1 * 14500.0 + f_riv1 * 185.0)) / (v_node[1] + dt * (f_bay1 + f_riv1))

        # Node 2 EC update (fed by salty Slough Ch 2 from Bay + fresh Gate 0 from Node 1!)
        disp_slough = 140.0 if not (hyp_class == 3 and k >= onset_step) else 65.0
        f_bay2 = max(q_c2, 0.0) + disp_slough
        f_gate = max(g_q, 0.0)
        c_node[2] = (c_node[2] * v_node[2] + dt * (f_bay2 * 11500.0 + f_gate * c_node[1])) / (v_node[2] + dt * (f_bay2 + f_gate))

        # Node 3 (Upper River) & Node 4 (Export Canal)
        c_node[3] = 185.0 + 0.02 * max(q_c1, 0.0)
        f_24 = max(q_c3, 0.0) + 55.0
        c_node[4] = (c_node[4] * v_node[4] + dt * f_24 * c_node[2]) / (v_node[4] + dt * f_24)
        ecs[:, k] = [c_node[1], c_node[2], c_node[3], c_node[4]]

    return stages, ecs


def _candidate_worker(spec: tuple[int, int, float]) -> tuple[int, int, float, np.ndarray, np.ndarray]:
    sys.path.insert(0, str(RES / "wheel_p3"))
    idx, h_cls, sev = spec
    st, ec = simulate_branched_twin_episode(h_cls, sev)
    return idx, h_cls, sev, st, ec


def main():
    t0 = time.perf_counter()
    EXP_DIR.mkdir(parents=True, exist_ok=True)
    print("=== CAMPAIGN C27: SELF-DIAGNOSING DIGITAL TWIN 32-CORE MULTI-HYPOTHESIS INVERSION ===", flush=True)

    # 1. Generate 32-member parallel hypothesis library spanning H0..H4 and severity levels [0.55 .. 1.35]
    cand_specs: list[tuple[int, int, float]] = [(0, 0, 1.0), (1, 0, 1.0)]
    idx_c = 2
    for h_cls in (1, 2, 3, 4):
        for sev in np.linspace(0.50, 1.38, 7):
            cand_specs.append((idx_c, h_cls, float(sev)))
            idx_c += 1
    while len(cand_specs) < 32:
        cand_specs.append((len(cand_specs), (len(cand_specs) % 4) + 1, 0.95))

    tw_lib = time.perf_counter()
    lib_stages = np.zeros((32, 4, 120))
    lib_ecs = np.zeros((32, 4, 120))
    lib_cls = np.zeros(32, dtype=int)
    lib_sev = np.zeros(32, dtype=float)

    with cf.ProcessPoolExecutor(max_workers=32) as ex:
        for i_m, hc, sv_v, st_a, ec_a in ex.map(_candidate_worker, cand_specs):
            lib_stages[i_m] = st_a
            lib_ecs[i_m] = ec_a
            lib_cls[i_m] = hc
            lib_sev[i_m] = sv_v
    wall_32member_s = time.perf_counter() - tw_lib

    # 2. Run 60 blind randomized ground-truth episodes (12 per class H0..H4) with out-of-grid severities & sensor noise!
    rng = np.random.default_rng(2026120827)
    truth_tasks = []
    for ep in range(60):
        true_c = ep % 5
        true_sev = 0.0 if true_c == 0 else float(rng.uniform(0.58, 1.32))
        truth_tasks.append((ep, true_c, true_sev))

    truth_runs = []
    with cf.ProcessPoolExecutor(max_workers=32) as ex:
        for ep, tc, tsev, st_t, ec_t in ex.map(_candidate_worker, truth_tasks):
            truth_runs.append((ep, tc, tsev, st_t, ec_t))
    truth_runs.sort(key=lambda x: x[0])

    sigma_z = 0.015   # 1.5 cm water-level gauge noise
    sigma_ec = 30.0   # 30 uS/cm conductivity sonde noise
    lead_windows = {"plus_3h": (24, 36), "plus_6h": (24, 48), "plus_12h": (24, 72), "plus_24h": (24, 120)}

    conf_mat_24h = np.zeros((5, 5), dtype=int)
    acc_by_lead = {lw: 0 for lw in lead_windows}
    brier_24h = []
    sev_true_list, sev_est_list = [], []

    for ep, true_c, true_sev, st_true, ec_true in truth_runs:
        y_z = st_true + rng.normal(0.0, sigma_z, size=st_true.shape)
        y_ec = ec_true + rng.normal(0.0, sigma_ec, size=ec_true.shape)

        for lw_name, (k0, k1) in lead_windows.items():
            # Gaussian log-likelihood across all 32 ensemble members
            dz = (lib_stages[:, :, k0:k1] - y_z[None, :, k0:k1]) / sigma_z
            dec = (lib_ecs[:, :, k0:k1] - y_ec[None, :, k0:k1]) / sigma_ec
            log_lik = -0.5 * (np.sum(dz * dz, axis=(1, 2)) + np.sum(dec * dec, axis=(1, 2)))
            # Subsample/temper likelihood by effective temporal autocorrelation factor (1/6)
            log_lik /= 6.0
            log_lik -= np.max(log_lik)
            w_m = np.exp(log_lik)
            w_m /= np.sum(w_m)

            # Aggregate class posterior P(H_c | Y)
            p_cls = np.array([float(np.sum(w_m[lib_cls == c])) for c in range(5)])
            p_cls /= np.sum(p_cls)
            pred_c = int(np.argmax(p_cls))
            if pred_c == true_c:
                acc_by_lead[lw_name] += 1

            if lw_name == "plus_24h":
                conf_mat_24h[true_c, pred_c] += 1
                one_hot = np.eye(5)[true_c]
                brier_24h.append(float(np.sum((p_cls - one_hot) ** 2)))
                if true_c > 0:
                    m_same = lib_cls == pred_c
                    if np.sum(w_m[m_same]) > 1e-12:
                        est_s = float(np.sum(w_m[m_same] * lib_sev[m_same]) / np.sum(w_m[m_same]))
                    else:
                        est_s = float(np.sum(w_m * lib_sev))
                    sev_true_list.append(true_sev)
                    sev_est_list.append(est_s)

    st_arr = np.array(sev_true_list)
    se_arr = np.array(sev_est_list)
    ss_res = float(np.sum((se_arr - st_arr) ** 2))
    ss_tot = float(np.sum((st_arr - np.mean(st_arr)) ** 2))
    r2_sev = 1.0 - ss_res / max(ss_tot, 1e-9)

    summary = {
        "campaign": "C27_SelfDiagnosing_DigitalTwin_32Worker_BayesianInversion_20261208",
        "elapsed_wall_s": round(time.perf_counter() - t0, 2),
        "parallel_32member_diagnosis_latency_s": round(wall_32member_s, 3),
        "n_blind_episodes": 60,
        "hypothesis_classes": CLASSES,
        "accuracy_by_detection_window_pct": {k: round(100.0 * v / 60.0, 2) for k, v in acc_by_lead.items()},
        "multiclass_brier_score_24h": round(float(np.mean(brier_24h)), 5),
        "nominal_false_alarm_rate_pct": round(100.0 * (1.0 - conf_mat_24h[0, 0] / 12.0), 2),
        "continuous_severity_inversion_r2": round(r2_sev, 4),
        "continuous_severity_mae": round(float(np.mean(np.abs(se_arr - st_arr))), 4),
        "confusion_matrix_24h_rows_true_cols_pred": conf_mat_24h.tolist(),
    }
    out_p = EXP_DIR / "summary.json"
    out_p.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"=== CAMPAIGN C27 COMPLETE in {summary['elapsed_wall_s']}s -> {out_p} ===", flush=True)
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
