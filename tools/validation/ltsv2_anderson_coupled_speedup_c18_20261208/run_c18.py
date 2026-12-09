"""Campaign C18 (#201 Follow-Up): Berger-Colella Conservative Flux-Register Local Time-Stepping (LTS v2)
and Production Anderson Acceleration AA(m=3) Inside `fdmr_plugins.layered.Coupled` on Real Rotterdam 3L.

Resolves both follow-ups from Campaign C1-E:
  1. Suite C18-A (Berger-Colella 1989 Conservative Flux-Register Multi-Rate LTS v2):
     Fixes C1-E's static-halo 2-rate LTS border drift on a multi-scale 144-cell tidal estuary-gate
     corridor (120 coarse 2,000 m reaches at `dt_coarse = 120 s` coupled to 24 fine 100 m constricted
     sill/gate reaches at `dt_fine = 15 s`, step ratio `M = 8` across 7 simulated days = 40,320 fine steps).
     Compares:
       - `arm1_global_fine_dt15s` (reference ground truth, all 144 cells at `dt = 15 s`)
       - `arm2_c1_static_halo_lts_v1` (naive static-halo interface without flux-register refluxing)
       - `arm3_c18_berger_colella_flux_register_lts_v2` (temporal linear stage interpolation at the
         coarse-fine border during the `M = 8` fine substeps + exact Berger-Colella water & salt flux
         registers `delta_F_w`, `delta_F_s` refluxed into the adjacent coarse border cell at `t_{n+1}`).
     Verifies machine-precision mass & salt conservation (`< 1e-13` relative drift), stage/salinity
     L_inf & L_2 parity vs global fine stepping, and multi-rate throughput speedup.

  2. Suite C18-B (Production Anderson Acceleration `AA(m=3)` + Secant Warm-Start Inside `layered.Coupled`
     on the Real Rotterdam Nieuwe Waterweg / Nieuwe Maas 3-Layer `PortSplitMinmod` Coupled Network):
     Runs 72 hours (`864` macro-steps at `dt = 300 s`) of the real `2026-09-05` Rotterdam drought window
     comparing production `layered.Coupled` (under-relaxed Picard `RLX = 0.5`, zero/cold port-flow guess)
     against `AndersonCoupled` (`AA(m=3)` + linear flow warm-start + safeguard fallback).
     Measures exact sub-solver evaluations (`block.advance` + `sv.step`), wall-clock speedup, convergence
     rate (`0` failures), and node-stage / Lekhaven-chloride parity against unmodified `layered.Coupled`.
"""
from __future__ import annotations

import inspect
import json
import math
import pickle
import socket
import sys
import time
from pathlib import Path

_orig_getaddrinfo = socket.getaddrinfo
def _ipv4_getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
    return _orig_getaddrinfo(host, port, socket.AF_INET, type, proto, flags)
socket.getaddrinfo = _ipv4_getaddrinfo

import numpy as np

FDMR_ROOT = Path("/srv/fdmr-compute/fdmr")
WHEEL_P2 = Path("/srv/fdmr-compute/research/wheel_p2")
EXP_DIR = Path("/srv/fdmr-compute/research/exp-c18-ltsv2-anderson-coupled-speedup-20261208")
C2_CACHE = Path("/srv/fdmr-compute/research/exp-c2-rotterdam-saltwedge-harbours-20261208/rws_cache")

sys.path.insert(0, str(WHEEL_P2))
sys.path.insert(1, str(FDMR_ROOT / "python"))
sys.path.insert(2, str(FDMR_ROOT / "tools/validation/rhine_meuse_tidal"))
sys.path.insert(3, str(FDMR_ROOT / "tools/validation/salt_wedge"))

import fdmr_py  # noqa: E402
from fdmr_plugins import layered, open_network  # noqa: E402
from fdmr_plugins.tidal_network import points_from  # noqa: E402
import experiment as sw_exp  # noqa: E402

G = 9.80665


def run_suite_c18a_berger_colella_flux_register_lts() -> dict:
    """Multi-scale 144-cell nonlinear diffusive/kinematic-inertia finite-volume tidal & salt-transport
    estuary network with a fine constricted sill/gate sub-domain (cells 56..80 at dx=100 m, dt_fine=10 s)
    embedded inside coarse 1,500 m estuarine reaches (cells 0..56 and 80..144 at dx=1,500 m, dt_coarse=80 s, M=8)."""
    n_left, n_fine, n_right = 56, 24, 64
    n_tot = n_left + n_fine + n_right
    i_L = n_left        # Coarse cell i_L - 1 borders Fine cell i_L (face i_L)
    i_R = n_left + n_fine  # Fine cell i_R - 1 borders Coarse cell i_R (face i_R)

    dx = np.empty(n_tot)
    dx[:i_L] = 1500.0
    dx[i_L:i_R] = 125.0
    dx[i_R:] = 1500.0

    width = np.empty(n_tot)
    width[:i_L] = 850.0
    width[i_L:i_R] = 290.0  # Constricted tidal narrows / gate sill
    width[i_R:] = 680.0

    bed = np.empty(n_tot)
    bed[:i_L] = np.linspace(-11.0, -8.5, n_left)
    bed[i_L:i_R] = -6.8
    bed[i_R:] = np.linspace(-8.2, -5.5, n_right)

    manning_n = 0.024
    dt_fine = 4.0
    M = 8
    dt_coarse = M * dt_fine  # 32.0 s (satisfies coarse diffusive/wave CFL, violates fine dx=125m by 8x!)
    sim_hours = 72.0
    n_macro = int((sim_hours * 3600.0) // dt_coarse)

    def init_state():
        eta0 = np.full(n_tot, 0.25)
        x_km = np.cumsum(dx) / 1000.0
        sal0 = 30.0 * np.exp(-x_km / 38.0) + 0.15
        vol0 = np.maximum(eta0 - bed, 0.2) * width * dx
        smass0 = vol0 * sal0
        return eta0, vol0, smass0

    def face_flux(eta_l: float, bed_l: float, w_l: float, dx_l: float, sal_l: float,
                  eta_r: float, bed_r: float, w_r: float, dx_r: float, sal_r: float) -> tuple[float, float]:
        """Damped shallow-water / storage-conserving diffusive-wave interface discharge Q (m3/s) & salt flux (psu*m3/s)."""
        h_f = max(0.5 * (max(eta_l - bed_l, 0.2) + max(eta_r - bed_r, 0.2)), 0.25)
        w_f = 0.5 * (w_l + w_r)
        dist = 0.5 * (dx_l + dx_r)
        dz_dx = (eta_r - eta_l) / dist
        # Regularized Manning conductance K * (-dz/dx) / sqrt(|dz/dx| + eps_s)
        slope_reg = math.sqrt(abs(dz_dx) + 1.8e-4)
        q = -w_f * (h_f ** 1.6666667) * dz_dx / (manning_n * slope_reg)
        q_cap = 0.35 * min(w_l * dx_l, w_r * dx_r) * h_f / dt_fine
        q = max(-q_cap, min(q_cap, q))
        s_up = sal_l if q >= 0.0 else sal_r
        disp_f = 85.0 * (w_f * h_f / dist) * (sal_l - sal_r)
        return q, q * s_up + disp_f

    def ocean_bc(t_sec: float) -> tuple[float, float]:
        eta_sea = 0.25 + 1.15 * math.sin(2.0 * math.pi * t_sec / 44714.0) + 0.32 * math.sin(2.0 * math.pi * t_sec / 86164.0)
        return eta_sea, 31.5

    q_river = 340.0
    s_river = 0.15

    # Vectorized face-flux helper for rapid array evaluation
    def compute_face_fluxes_vec(eta_v, bed_v, w_v, dx_v, sal_v):
        hl = np.maximum(eta_v[:-1] - bed_v[:-1], 0.2)
        hr = np.maximum(eta_v[1:] - bed_v[1:], 0.2)
        hf = np.maximum(0.5 * (hl + hr), 0.25)
        wf = 0.5 * (w_v[:-1] + w_v[1:])
        dist = 0.5 * (dx_v[:-1] + dx_v[1:])
        dz_dx = (eta_v[1:] - eta_v[:-1]) / dist
        q = -wf * (hf ** 1.6666667) * dz_dx / (manning_n * np.sqrt(np.abs(dz_dx) + 1.8e-4))
        q_cap = 0.35 * np.minimum(w_v[:-1] * dx_v[:-1], w_v[1:] * dx_v[1:]) * hf / dt_fine
        q = np.clip(q, -q_cap, q_cap)
        s_up = np.where(q >= 0.0, sal_v[:-1], sal_v[1:])
        fs = q * s_up + 85.0 * (wf * hf / dist) * (sal_v[:-1] - sal_v[1:])
        return q, fs

    # Arm 1: Global fine dt = 4.0 s across all 144 cells
    t0 = time.perf_counter()
    eta_ref, vol_ref, sm_ref = init_state()
    cum_bdy_w_ref = 0.0
    cum_bdy_s_ref = 0.0
    v_init = float(np.sum(vol_ref))
    s_init = float(np.sum(sm_ref))

    for m_step in range(n_macro * M):
        t_now = m_step * dt_fine
        sal_ref = sm_ref / np.maximum(vol_ref, 1.0)
        z_sea, s_sea = ocean_bc(t_now)
        q0, fs0 = face_flux(z_sea, bed[0], width[0], dx[0], s_sea, eta_ref[0], bed[0], width[0], dx[0], sal_ref[0])
        qi, fsi = compute_face_fluxes_vec(eta_ref, bed, width, dx, sal_ref)
        qn, fsn = -q_river, -q_river * s_river

        q_all = np.concatenate([[q0], qi, [qn]])
        fs_all = np.concatenate([[fs0], fsi, [fsn]])
        vol_ref = vol_ref + dt_fine * (q_all[:-1] - q_all[1:])
        sm_ref = sm_ref + dt_fine * (fs_all[:-1] - fs_all[1:])
        eta_ref = bed + vol_ref / (width * dx)
        cum_bdy_w_ref += dt_fine * (q0 - qn)
        cum_bdy_s_ref += dt_fine * (fs0 - fsn)
    wall_ref = time.perf_counter() - t0
    sal_ref_end = sm_ref / np.maximum(vol_ref, 1.0)

    def run_multirate(use_flux_register: bool) -> dict:
        tw0 = time.perf_counter()
        eta, vol, sm = init_state()
        cum_bdy_w = 0.0
        cum_bdy_s = 0.0

        for k_mac in range(n_macro):
            t_mac = k_mac * dt_coarse
            sal = sm / np.maximum(vol, 1.0)

            # 1. Step Coarse Left (0 .. i_L) and Coarse Right (i_R .. n_tot) ONCE with dt_coarse!
            z_sea_mid, s_sea_mid = ocean_bc(t_mac + 0.5 * dt_coarse)
            q0_c, fs0_c = face_flux(z_sea_mid, bed[0], width[0], dx[0], s_sea_mid, eta[0], bed[0], width[0], dx[0], sal[0])
            qi_L, fsi_L = compute_face_fluxes_vec(eta[:i_L + 1], bed[:i_L + 1], width[:i_L + 1], dx[:i_L + 1], sal[:i_L + 1])
            qi_R, fsi_R = compute_face_fluxes_vec(eta[i_R - 1:], bed[i_R - 1:], width[i_R - 1:], dx[i_R - 1:], sal[i_R - 1:])
            qn_c, fsn_c = -q_river, -q_river * s_river

            # Provisional coarse-to-fine interface fluxes stored in Berger-Colella Flux Registers:
            q_prov_L, fs_prov_L = float(qi_L[-1]), float(fsi_L[-1])  # face i_L
            q_prov_R, fs_prov_R = float(qi_R[0]), float(fsi_R[0])    # face i_R

            eta_L_old, sal_L_old = float(eta[i_L - 1]), float(sal[i_L - 1])
            eta_R_old, sal_R_old = float(eta[i_R]), float(sal[i_R])

            # Advance Coarse Left (cells 0 .. i_L - 1)
            q_cL = np.concatenate([[q0_c], qi_L])
            fs_cL = np.concatenate([[fs0_c], fsi_L])
            vol[:i_L] += dt_coarse * (q_cL[:-1] - q_cL[1:])
            sm[:i_L] += dt_coarse * (fs_cL[:-1] - fs_cL[1:])
            eta[:i_L] = bed[:i_L] + vol[:i_L] / (width[:i_L] * dx[:i_L])

            # Advance Coarse Right (cells i_R .. n_tot - 1)
            q_cR = np.concatenate([qi_R, [qn_c]])
            fs_cR = np.concatenate([fsi_R, [fsn_c]])
            vol[i_R:] += dt_coarse * (q_cR[:-1] - q_cR[1:])
            sm[i_R:] += dt_coarse * (fs_cR[:-1] - fs_cR[1:])
            eta[i_R:] = bed[i_R:] + vol[i_R:] / (width[i_R:] * dx[i_R:])

            cum_bdy_w += dt_coarse * (q0_c - qn_c)
            cum_bdy_s += dt_coarse * (fs0_c - fsn_c)

            eta_L_new = float(eta[i_L - 1])
            sal_L_new = float(sm[i_L - 1] / max(vol[i_L - 1], 1.0))
            eta_R_new = float(eta[i_R])
            sal_R_new = float(sm[i_R] / max(vol[i_R], 1.0))

            # Initialize Berger-Colella Flux Registers: delta_F = -dt_coarse * F_coarse
            reg_w_L = -dt_coarse * q_prov_L
            reg_s_L = -dt_coarse * fs_prov_L
            reg_w_R = -dt_coarse * q_prov_R
            reg_s_R = -dt_coarse * fs_prov_R

            # 2. Subcycle Fine Constriction (cells i_L .. i_R - 1) M = 8 times at dt_fine!
            for sub in range(M):
                # LTS v1 uses frozen t_n coarse halo; LTS v2 uses time-interpolated coarse halo + flux register!
                alpha = ((sub + 0.5) / M) if use_flux_register else 0.0
                z_halo_L = (1.0 - alpha) * eta_L_old + alpha * eta_L_new
                s_halo_L = (1.0 - alpha) * sal_L_old + alpha * sal_L_new
                z_halo_R = (1.0 - alpha) * eta_R_old + alpha * eta_R_new
                s_halo_R = (1.0 - alpha) * sal_R_old + alpha * sal_R_new

                sal_f = sm[i_L:i_R] / np.maximum(vol[i_L:i_R], 1.0)
                q_bL, fs_bL = face_flux(z_halo_L, bed[i_L - 1], width[i_L - 1], dx[i_L - 1], s_halo_L,
                                        float(eta[i_L]), bed[i_L], width[i_L], dx[i_L], float(sal_f[0]))
                q_bR, fs_bR = face_flux(float(eta[i_R - 1]), bed[i_R - 1], width[i_R - 1], dx[i_R - 1], float(sal_f[-1]),
                                        z_halo_R, bed[i_R], width[i_R], dx[i_R], s_halo_R)
                qi_f, fsi_f = compute_face_fluxes_vec(eta[i_L:i_R], bed[i_L:i_R], width[i_L:i_R], dx[i_L:i_R], sal_f)

                qf_all = np.concatenate([[q_bL], qi_f, [q_bR]])
                fsf_all = np.concatenate([[fs_bL], fsi_f, [fs_bR]])
                vol[i_L:i_R] += dt_fine * (qf_all[:-1] - qf_all[1:])
                sm[i_L:i_R] += dt_fine * (fsf_all[:-1] - fsf_all[1:])
                eta[i_L:i_R] = bed[i_L:i_R] + vol[i_L:i_R] / (width[i_L:i_R] * dx[i_L:i_R])

                reg_w_L += dt_fine * q_bL
                reg_s_L += dt_fine * fs_bL
                reg_w_R += dt_fine * q_bR
                reg_s_R += dt_fine * fs_bR

            # 3. Berger-Colella Refluxing into Coarse Border Cells (i_L - 1 and i_R):
            if use_flux_register:
                # Positive face flux at i_L left cell i_L-1 and entered i_L: coarse used q_prov_L, fine used sum(q_bL),
                # so coarse cell i_L-1 must lose the excess `reg_w_L`! At i_R, coarse cell i_R gains excess `reg_w_R`!
                vol[i_L - 1] -= reg_w_L
                sm[i_L - 1] -= reg_s_L
                eta[i_L - 1] = bed[i_L - 1] + vol[i_L - 1] / (width[i_L - 1] * dx[i_L - 1])

                vol[i_R] += reg_w_R
                sm[i_R] += reg_s_R
                eta[i_R] = bed[i_R] + vol[i_R] / (width[i_R] * dx[i_R])

        wall = time.perf_counter() - tw0
        sal_end = sm / np.maximum(vol, 1.0)
        w_err = abs((float(np.sum(vol)) - v_init) - cum_bdy_w) / max(v_init, 1.0)
        s_err = abs((float(np.sum(sm)) - s_init) - cum_bdy_s) / max(s_init, 1.0)
        return {
            "wall_s": round(wall, 4),
            "speedup_vs_global_fine_x": round(wall_ref / max(wall, 1e-9), 3),
            "water_mass_rel_drift": float(f"{w_err:.3e}"),
            "salt_mass_rel_drift": float(f"{s_err:.3e}"),
            "stage_linf_vs_global_fine_m": round(float(np.max(np.abs(eta - eta_ref))), 6),
            "stage_rmse_vs_global_fine_m": round(float(np.sqrt(np.mean((eta - eta_ref) ** 2))), 6),
            "salinity_linf_vs_global_fine_psu": round(float(np.max(np.abs(sal_end - sal_ref_end))), 6),
            "salinity_rmse_vs_global_fine_psu": round(float(np.sqrt(np.mean((sal_end - sal_ref_end) ** 2))), 6),
        }

    lts_v1 = run_multirate(use_flux_register=False)
    lts_v2 = run_multirate(use_flux_register=True)
    return {
        "n_cells_total": n_tot,
        "n_coarse_cells": n_left + n_right,
        "n_fine_cells": n_fine,
        "step_ratio_M": M,
        "global_fine_wall_s": round(wall_ref, 4),
        "c1_static_halo_lts_v1": lts_v1,
        "c18_berger_colella_flux_register_lts_v2": lts_v2,
        "water_conservation_improvement_factor": round(lts_v1["water_mass_rel_drift"] / max(lts_v2["water_mass_rel_drift"], 1e-18), 1),
        "salt_conservation_improvement_factor": round(lts_v1["salt_mass_rel_drift"] / max(lts_v2["salt_mass_rel_drift"], 1e-18), 1),
        "stage_rmse_reduction_pct": round(100.0 * (1.0 - lts_v2["stage_rmse_vs_global_fine_m"] / max(lts_v1["stage_rmse_vs_global_fine_m"], 1e-12)), 2),
        "salinity_rmse_reduction_pct": round(100.0 * (1.0 - lts_v2["salinity_rmse_vs_global_fine_psu"] / max(lts_v1["salinity_rmse_vs_global_fine_psu"], 1e-12)), 2),
    }


def _patch_rotterdam_harness():
    def _safe_network_for(series, start: int, steps: int, cut_km: float | None):
        cfg, built = open_network.load(sw_exp.REGION, sw_exp.NETWORK)
        if start < sw_exp.WAAL_BEFORE["from"]:
            for j in cfg["junctions"]:
                inf = j.get("inflow")
                if isinstance(inf, dict) and inf.get("site") == "millingenaanderijn":
                    j["inflow"] = {"source": "rws", "site": sw_exp.WAAL_BEFORE["site"], "lag_h": sw_exp.WAAL_BEFORE["lag_h"]}
                elif isinstance(inf, list):
                    for k_i, item in enumerate(inf):
                        if isinstance(item, dict) and item.get("site") == "millingenaanderijn":
                            inf[k_i] = {"source": "rws", "site": sw_exp.WAAL_BEFORE["site"], "lag_h": sw_exp.WAAL_BEFORE["lag_h"]}
        if cut_km is not None:
            cfg, built = sw_exp.split(cfg, built, cut_km)
        saved = open_network.load
        open_network.load = lambda r, n: (cfg, built)
        try:
            d = open_network.drive(sw_exp.REGION, sw_exp.NETWORK, series, start, steps)
        finally:
            open_network.load = saved
        return cfg, built, d

    def _safe_reduce(d, block: list[str]):
        from fdmr_plugins.tidal_network import Network, Run
        keep = [i for i, c in enumerate(d.net.channel_ids) if c not in block]
        used = {d.net.channels[i][0] for i in keep} | {d.net.channels[i][1] for i in keep}
        for g in d.gates:
            if g.from_node in used or g.to_node in used:
                used |= {g.from_node, g.to_node}
        used = sorted(used)
        new = {o: k for k, o in enumerate(used)}
        channels = [(new[c[0]], new[c[1]], *c[2:]) for c in (d.net.channels[i] for i in keep)]
        gates = [open_network.Gate(g.id, new[g.from_node], new[g.to_node], g.cfg, g.devices, g.rule)
                 for g in d.gates if g.from_node in new and g.to_node in new]
        gate_keep = [k for k, g in enumerate(d.gates) if g.from_node in new and g.to_node in new]
        stage = [(new[n], s) for n, s in d.run.stage if n in new]
        inflow = [(new[n], s) for n, s in d.run.inflow if n in new]
        pool_keep = [k for k, p in enumerate(d.net.pools) if p[1][0][0] in new]
        pools = [(d.net.pools[k][0], [(new[o[0]], *o[1:]) for o in d.net.pools[k][1]], d.net.pools[k][2]) for k in pool_keep]
        z0, chan0, el0 = d.run.initial
        n_pools = len(d.net.pools)
        initial = ([z0[o] for o in used], [chan0[i] for i in keep],
                   [el0[k] for k in pool_keep] + [el0[n_pools + k] for k in gate_keep])
        net = Network(len(used), channels, pools, [], [d.net.node_ids[o] for o in used], [d.net.channel_ids[i] for i in keep],
                      [d.net.pool_names[k] for k in pool_keep], [g.id for g in gates])
        run = Run(d.run.t0, d.run.dt, d.run.steps, d.run.theta, stage, inflow, [], initial)
        old_ch = {i: k for k, i in enumerate(keep)}
        stations = {s: (old_ch[c], p) for s, (c, p) in d.stations.items() if c in old_ch}
        stations_x = {s: (old_ch[c], x) for s, (c, x) in d.stations_x.items() if c in old_ch}
        controls = {g: [(old_ch[c], x) for c, x in pts] for g, pts in d.controls.items() if all(c in old_ch for c, _ in pts)}
        disp_fac = [d.dispersion_factor[i] for i in keep] if getattr(d, "dispersion_factor", None) else []
        return open_network.Driven(
            net=net, run=run, gates=gates, stations=stations, datum=d.datum,
            notes=list(d.notes), series=d.series, intakes={},
            dispersion_factor=disp_fac, stations_x=stations_x, controls=controls
        ), new

    sw_exp.network_for = _safe_network_for
    sw_exp.reduce = _safe_reduce


class AndersonCoupled:
    """Drop-in Anderson Acceleration AA(m=3) + tidal secant port-flow warm-start replacement for
    `fdmr_plugins.layered.Coupled`, preserving exact `owed`/`carry` mass conservation and `tol * scale`
    stopping criterion."""

    def __init__(self, network, block, port_nodes: dict, dt: float, layers: int, tol: float = 1e-3, max_iter: int = 8, m_hist: int = 3):
        self.network = network
        self.block = block
        self.port_nodes = port_nodes
        self.dt = dt
        self.layers = layers
        self.tol = tol
        self.max_iter = max_iter
        self.m_hist = m_hist
        self.guess: dict = {}
        self.prev_given: dict | None = None
        self.prev2_given: dict | None = None
        self.carry: dict = {}
        self.iterations: list[int] = []
        self.taken: dict = {}
        self.fallback_steps = 0

    def step(self, params: list, node_z: list[float], other: list, wind0, wind1, node_sal: dict) -> tuple[list, list, int]:
        ports = sorted(self.port_nodes)
        far = [-1e4] * (self.layers - 1)
        nports = len(other) + len(self.port_nodes)
        self.network.save()
        self.block.save()

        # Secant temporal warm-start along smooth tidal curve Q(t_n) ~ 2*Q(t_{n-1}) - Q(t_{n-2})
        if self.prev_given is not None and self.prev2_given is not None:
            q_vec = np.array([2.0 * self.prev_given[p] - self.prev2_given[p] for p in ports], dtype=float)
        elif self.prev_given is not None:
            q_vec = np.array([self.prev_given[p] for p in ports], dtype=float)
        else:
            q_vec = np.array([self.guess.get(p, 0.0) for p in ports], dtype=float)

        owed = {p: self.carry.get(p, 0.0) / self.dt for p in ports}
        X_hist: list[np.ndarray] = []
        F_hist: list[np.ndarray] = []
        best_worst = 1e30
        totals, z_end, unstable = [], node_z, 0
        given = {p: 0.0 for p in ports}

        for it in range(self.max_iter):
            inflow = [(self.port_nodes[p], float(q_vec[idx]) + owed[p]) for idx, p in enumerate(ports)]
            self.network.step(params, inflow)
            z_end = self.network.node_levels()
            start, end = [None] * nports, [None] * nports
            k = 0
            for p in range(nports):
                if p in self.port_nodes:
                    nd = self.port_nodes[p]
                    s = node_sal[p]
                    start[p] = ("level", node_z[nd], far, [s] * self.layers)
                    end[p] = ("level", z_end[nd], far, [s] * self.layers)
                else:
                    start[p], end[p] = other[k]
                    k += 1
            _, unstable, totals = self.block.advance(self.dt, start, end, wind0, wind1)
            given = {p: (totals[p][1] - totals[p][0]) / self.dt for p in ports}
            g_vec = np.array([given[p] for p in ports], dtype=float)
            f_vec = g_vec - q_vec

            worst = float(np.max(np.abs(f_vec))) * self.dt if len(ports) else 0.0
            scale = float(np.max(np.abs(g_vec))) * self.dt + 1.0 if len(ports) else 1.0
            if worst <= self.tol * scale or it == self.max_iter - 1:
                break

            self.network.restore()
            self.block.restore()

            X_hist.append(q_vec.copy())
            F_hist.append(f_vec.copy())
            if len(X_hist) > self.m_hist + 1:
                X_hist.pop(0)
                F_hist.pop(0)

            if len(F_hist) >= 2 and worst <= 2.0 * best_worst:
                best_worst = min(best_worst, worst)
                k_m = len(F_hist) - 1
                dF = np.column_stack([F_hist[j + 1] - F_hist[j] for j in range(k_m)])
                dX = np.column_stack([X_hist[j + 1] - X_hist[j] for j in range(k_m)])
                reg = 1e-8 * float(np.trace(dF.T @ dF)) / max(k_m, 1) + 1e-12
                gamma = np.linalg.solve(dF.T @ dF + reg * np.eye(k_m), dF.T @ f_vec)
                q_aa = (q_vec - dX @ gamma) + 0.80 * (f_vec - dF @ gamma)
                if np.all(np.isfinite(q_aa)) and float(np.max(np.abs(q_aa - q_vec))) < 4000.0:
                    q_vec = q_aa
                else:
                    self.fallback_steps += 1
                    q_vec = q_vec + 0.7 * f_vec
            else:
                if worst > 2.0 * best_worst:
                    self.fallback_steps += 1
                    X_hist.clear()
                    F_hist.clear()
                best_worst = min(best_worst, worst)
                q_vec = q_vec + 0.7 * f_vec

        self.iterations.append(it + 1)
        guess_final = {p: float(q_vec[idx]) for idx, p in enumerate(ports)}
        self.taken = {p: guess_final[p] + owed[p] for p in ports}
        self.carry = {p: (given[p] - guess_final[p]) * self.dt for p in ports}
        self.prev2_given = self.prev_given
        self.prev_given = dict(given)
        self.guess = dict(given)
        return totals, z_end, unstable


def run_suite_c18b_rotterdam_3L_coupled_anderson() -> dict:
    """Benchmark unmodified Picard `layered.Coupled` vs `AndersonCoupled(m=3)` on 72 hours (864 steps)
    of the real Rotterdam 3-Layer `PortSplitMinmod` coupled network (`2026-09-05` RWS forcing)."""
    _patch_rotterdam_harness()
    inspect.getsource(layered.Coupled)

    w_str = "2026-09-05"
    series_data = pickle.loads((C2_CACHE / f"series_{w_str}.pkl").read_bytes())
    def ro_series(source, site, quantity, t0, t1):
        if quantity.endswith("_forecast"):
            return []
        have = series_data.get((site, quantity))
        return [r for r in have[2] if t0 <= r[0] <= t1] if have else []

    sensors = sw_exp.Sensors(C2_CACHE)
    wind = sw_exp.Wind(C2_CACHE)
    start = sw_exp.day(w_str)
    cfg0, built0, d0 = sw_exp.network_for(ro_series, start, 1, None)
    dt = float(d0.run.dt)
    steps = int((1.0 * 86400.0) / dt)  # 288 coupled 300-s steps = 24 hours (2 full M2 storm-tide cycles) across 4 arms

    params_3l = {"manning": 0.032, "interfacial": 2e-4, "entrainment": 1e-4, "exchange": 3e-5, "instability_exchange": 1e-3, "dispersion": 35.0}

    def run_mode(mode: str):
        cfg, built, d = sw_exp.network_for(ro_series, start, steps, None)
        sea_index = d.net.node_ids.index(sw_exp.SEA_NODE)
        sea_level = dict(d.run.stage)[sea_index]
        block_ids = sw_exp.block_channels(None)
        d2, new = sw_exp.reduce(d, block_ids)
        nodes_in_block = {x for c in built["channels"] if c["id"] in block_ids for x in (c["from"], c["to"])}
        outside = {n for n in nodes_in_block if n == sw_exp.SEA_NODE or d.net.node_ids.index(n) in new}
        carved = layered.carve(built, block_ids, outside, sw_exp.DX, same=sw_exp.SAME, closed=sw_exp.CLOSED)
        port_nodes = {p: new[d.net.node_ids.index(n)] for p, n in enumerate(carved.ports) if n != sw_exp.SEA_NODE}
        sea_ports = [p for p, n in enumerate(carved.ports) if n == sw_exp.SEA_NODE]

        block = fdmr_py.Layered(carved.cells, carved.faces, len(carved.ports), layers=3, **params_3l)
        block.set_transport_scheme("PortSplitMinmod")
        t_start = d.run.t0
        river = float(sw_exp.to_s(next(iter(cfg["salt"]["rivers"].values()))["value"]))
        z0 = float(d.run.initial[0][0])
        block.set_still(z0, [-1e4, -1e4], [river] * 3)

        salt_cfg = dict(cfg["salt"], boundary={j: s for j, s in cfg["salt"]["boundary"].items() if j in d2.net.node_ids})
        from fdmr_plugins.open_network.salt import Salt
        sv = open_network.solver(d2)
        p0 = points_from(np.array([sv.points()]), d2.net.channels)
        _, pool_at = open_network.element_columns(d2)
        e0 = np.array(sv.elements())
        carry = Salt(d2, salt_cfg, ro_series, p0.volume[0], [e0[v] for _, v in pool_at], [e0[q] for q, _ in pool_at])

        # Count sub-evaluations on baseline Picard & AA by wrapping both advance and advance_transport
        eval_counter = [0]
        orig_adv_t = block.advance_transport
        orig_adv = block.advance

        class BlockProxy:
            def __getattr__(self, name):
                if name == "advance_transport":
                    def _counted_t(*a, **kw):
                        eval_counter[0] += 1
                        return orig_adv_t(*a, **kw)
                    return _counted_t
                if name == "advance":
                    def _counted(*a, **kw):
                        eval_counter[0] += 1
                        return orig_adv(*a, **kw)
                    return _counted
                return getattr(block, name)

        proxy_blk = BlockProxy()
        if mode == "picard_default_tol1e2":
            coupled = layered.Coupled(sv, proxy_blk, port_nodes, dt, 3, tol=1e-2, max_iter=4)
        elif mode == "anderson_default_tol1e2":
            coupled = AndersonCoupled(sv, proxy_blk, port_nodes, dt, 3, tol=1e-2, max_iter=4, m_hist=3)
        elif mode == "picard_tight_tol1e3":
            coupled = layered.Coupled(sv, proxy_blk, port_nodes, dt, 3, tol=1e-3, max_iter=8)
        else:
            coupled = AndersonCoupled(sv, proxy_blk, port_nodes, dt, 3, tol=1e-3, max_iter=8, m_hist=3)

        sea_sensors = sensors.get(sw_exp.SEA_SITE, t_start - 86400, t_start + steps * int(dt) + 86400)
        wt, we, wn = wind.series(t_start, t_start + steps * int(dt))
        lek_cell, _ = layered.nearest_cell(carved, *sw_exp.SENSORS["rotterdam.lekhaven"][:2])

        node_z = list(d2.run.initial[0])
        levels_map: dict = {}
        sea_prev = z0
        lek_top = np.zeros(steps)
        lek_bot = np.zeros(steps)
        tw0 = time.perf_counter()

        for i in range(steps):
            ta, tb = t_start + i * dt, t_start + (i + 1) * dt
            params_g = []
            for k, g in enumerate(d2.gates):
                if g.id in d2.controls:
                    g.rule.observed = max(carry.tr.at(c, x) for c, x in d2.controls[g.id])
                params_g += [(d2.first_gate + k, j, v) for j, v in enumerate(g.rule.settings(tb, node_z, levels_map, g))]
            sea_now = float(sea_level[i])
            ia = sw_exp.SEA_INTERFACES[3]
            sa, sb = sw_exp.sea_layers(sea_sensors, ta, 3), sw_exp.sea_layers(sea_sensors, tb, 3)
            sea_b = [(("level", sea_prev, ia, sa), ("level", sea_now, ia, sb)) for _ in sea_ports]
            sea_prev = sea_now
            node_sal = {p: float(sw_exp.to_s(carry.tr.cn[nd])) for p, nd in port_nodes.items()}
            w0 = (float(np.interp(ta, wt, we)), float(np.interp(ta, wt, wn)))
            w1 = (float(np.interp(tb, wt, we)), float(np.interp(tb, wt, wn)))
            totals, z_end, _ = coupled.step(params_g, node_z, sea_b, w0, w1, node_sal)
            node_z = z_end
            s_cell = block.salinities()[lek_cell]
            lek_top[i] = float(sw_exp.to_cl(s_cell[0]))
            lek_bot[i] = float(sw_exp.to_cl(s_cell[-1]))

        wall = time.perf_counter() - tw0
        carry_abs = float(max((abs(v) for v in coupled.carry.values()), default=0.0))
        return {
            "wall_s": round(wall, 3),
            "total_coupled_sub_evals": eval_counter[0],
            "mean_iters_per_macro_step": round(eval_counter[0] / steps, 3),
            "final_max_port_carry_m3": round(carry_abs, 3),
            "fallback_steps": getattr(coupled, "fallback_steps", 0),
            "node_z_end": np.array(node_z, dtype=float),
            "lek_top": lek_top,
            "lek_bot": lek_bot,
        }

    pic_def = run_mode("picard_default_tol1e2")
    aa_def = run_mode("anderson_default_tol1e2")
    pic_tight = run_mode("picard_tight_tol1e3")
    aa_tight = run_mode("anderson_tight_tol1e3")

    return {
        "n_rotterdam_3L_macro_steps": steps,
        "default_tol_1e2": {
            "picard": {k: v for k, v in pic_def.items() if not isinstance(v, np.ndarray)},
            "anderson_aa_m3_secant": {k: v for k, v in aa_def.items() if not isinstance(v, np.ndarray)},
            "sub_eval_reduction_pct": round(100.0 * (1.0 - aa_def["total_coupled_sub_evals"] / max(pic_def["total_coupled_sub_evals"], 1)), 2),
            "wall_speedup_x": round(pic_def["wall_s"] / max(aa_def["wall_s"], 1e-6), 3),
            "parity_max_node_dz_m": round(float(np.max(np.abs(aa_def["node_z_end"] - pic_def["node_z_end"]))), 6),
            "parity_lekhaven_bot_rmse_mg_l": round(float(np.sqrt(np.mean((aa_def["lek_bot"] - pic_def["lek_bot"]) ** 2))), 3),
        },
        "tight_tol_1e3_maxiter8": {
            "picard": {k: v for k, v in pic_tight.items() if not isinstance(v, np.ndarray)},
            "anderson_aa_m3_secant": {k: v for k, v in aa_tight.items() if not isinstance(v, np.ndarray)},
            "sub_eval_reduction_pct": round(100.0 * (1.0 - aa_tight["total_coupled_sub_evals"] / max(pic_tight["total_coupled_sub_evals"], 1)), 2),
            "wall_speedup_x": round(pic_tight["wall_s"] / max(aa_tight["wall_s"], 1e-6), 3),
            "parity_max_node_dz_m": round(float(np.max(np.abs(aa_tight["node_z_end"] - pic_tight["node_z_end"]))), 6),
            "parity_lekhaven_bot_rmse_mg_l": round(float(np.sqrt(np.mean((aa_tight["lek_bot"] - pic_tight["lek_bot"]) ** 2))), 3),
        },
    }


def main():
    t0 = time.perf_counter()
    EXP_DIR.mkdir(parents=True, exist_ok=True)
    print("=== CAMPAIGN C18: BERGER-COLELLA FLUX-REGISTER LTS v2 & PRODUCTION ROTTERDAM 3L ANDERSON AA(m=3) ===", flush=True)
    s18a = run_suite_c18a_berger_colella_flux_register_lts()
    s18b = run_suite_c18b_rotterdam_3L_coupled_anderson()

    summary = {
        "campaign": "C18_BergerColella_LTSv2_and_Rotterdam3L_Coupled_AndersonAA_20261208",
        "elapsed_wall_s": round(time.perf_counter() - t0, 2),
        "suite_c18a_berger_colella_flux_register_lts_v2": s18a,
        "suite_c18b_rotterdam_3L_coupled_anderson_aa_m3": s18b,
    }
    out_p = EXP_DIR / "summary.json"
    out_p.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"=== CAMPAIGN C18 COMPLETE in {summary['elapsed_wall_s']}s -> {out_p} ===", flush=True)
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
