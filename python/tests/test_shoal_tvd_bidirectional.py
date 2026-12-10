"""Verification tests for mirror-symmetric Minmod TVD advection in TransientBranchedSalinity1D."""

from __future__ import annotations

import numpy as np

from fdmr_plugins.transport.shoal import TransientBranchedSalinity1D


def _uniform_reach() -> TransientBranchedSalinity1D:
    reach = TransientBranchedSalinity1D(
        n_trunk=10,
        n_north=18,
        n_south=18,
        dx_m=1000.0,
        k_trunk_m2_s=0.0,
        k_north_m2_s=0.0,
        k_south_m2_s=0.0,
        crossover_share=0.0,
        diversion_share=0.0,
    )
    reach.h_m[:] = 10.0
    reach.w_m[:] = 100.0  # cross-sectional area = 1,000 m^2, cell volume = 1.0e6 m^3 at z=0
    reach.k_m2_s[:] = 0.0
    return reach


def test_minmod_face_flux_is_mirror_consistent_landward_and_seaward() -> None:
    """Reviewer benchmark: cells [1, 2, 3, 4], equal volumes, Courant = 0.5, inactive flux cap.

    At the interior face between S=2 (cell 1) and S=3 (cell 2), phi = 1:
    - Landward flow (qf < 0, donor=2): mirror-consistent face value is 2.25.
    - Seaward flow  (qf > 0, donor=3): mirror-consistent face value is 2.75 (NOT 3.25).
    """
    vol = 1.0e6
    dt_s = 500.0
    q_mag = 0.5 * vol / dt_s  # Courant = 0.5 -> 1,000 m^3/s

    # 1. Seaward half-cycle (qf = +q_mag > 0, flowing land -> sea through trunk cells 0..3):
    sea_tvd = _uniform_reach()
    sea_upw = _uniform_reach()
    profile = np.full(len(sea_tvd.s_psu), 4.0, dtype=float)
    profile[0:4] = [1.0, 2.0, 3.0, 4.0]
    sea_tvd.s_psu = profile.copy()
    sea_upw.s_psu = profile.copy()

    sea_tvd.step(
        dt_s, 0.0, 1.0, q_mag, 0.0,
        s_north_psu=4.0, s_south_psu=4.0, south_exports_m3_s=0.0,
        enable_tidal_prism=False, sv_flows=(q_mag, 0.0, 0.0), tvd_minmod=True,
    )
    sea_upw.step(
        dt_s, 0.0, 1.0, q_mag, 0.0,
        s_north_psu=4.0, s_south_psu=4.0, south_exports_m3_s=0.0,
        enable_tidal_prism=False, sv_flows=(q_mag, 0.0, 0.0), tvd_minmod=False,
    )
    assert sea_tvd.s_psu[2] > sea_upw.s_psu[2], (
        f"Seaward TVD pushed face value wrong way: TVD S[2]={sea_tvd.s_psu[2]} vs Upwind S[2]={sea_upw.s_psu[2]}"
    )

    # 2. Exact mirror-symmetry test on a 10-cell linear ramp [1..10] seaward vs [10..1] landward:
    ramp_sea = _uniform_reach()
    ramp_land = _uniform_reach()
    for k in range(10):
        ramp_sea.s_psu[k] = float(k + 1)
        ramp_land.s_psu[k] = float(10 - k)
    ramp_sea.s_psu[10:] = 10.0
    ramp_land.s_psu[10:] = 1.0

    ramp_sea.step(
        dt_s, 0.0, 1.0, q_mag, 0.0,
        s_north_psu=10.0, s_south_psu=10.0, south_exports_m3_s=0.0,
        enable_tidal_prism=False, sv_flows=(q_mag, 0.0, 0.0), tvd_minmod=True,
    )
    ramp_land.step(
        dt_s, 0.0, 10.0, 0.0, 0.0,
        s_north_psu=1.0, s_south_psu=1.0, south_exports_m3_s=0.0,
        enable_tidal_prism=False, sv_flows=(-q_mag, 0.0, 0.0), tvd_minmod=True,
    )
    for k in (3, 4, 5, 6):
        assert np.isclose(ramp_sea.s_psu[k], ramp_land.s_psu[9 - k], atol=1e-6), (
            f"Mirror asymmetry at k={k}: seaward={ramp_sea.s_psu[k]} vs landward={ramp_land.s_psu[9 - k]}"
        )


def test_bidirectional_tracer_pulse_conserves_mass_and_preclip_extrema(monkeypatch) -> None:
    """Bidirectional flood/ebb tracer pulse must conserve exact salt mass (to machine precision
    against boundary fluxes) and produce zero spurious extrema BEFORE np.maximum(..., 0.0) clipping."""
    raw_solves: list[np.ndarray] = []
    orig_solve = np.linalg.solve

    def spy_solve(a: np.ndarray, b: np.ndarray) -> np.ndarray:
        sol = orig_solve(a, b)
        raw_solves.append(sol.copy())
        return sol

    monkeypatch.setattr(np.linalg, "solve", spy_solve)

    reach = _uniform_reach()
    s_bg = 2.0
    reach.s_psu[:] = s_bg
    # Smooth tracer pulse centered at north cell 18 (excursion +/- 1.44 cells stays strictly inside 10..27):
    for idx in range(14, 23):
        reach.s_psu[idx] = s_bg + 10.0 * np.exp(-0.5 * ((idx - 18.0) / 1.5) ** 2)

    s_min_init = float(reach.s_psu.min())
    s_max_init = float(reach.s_psu.max())
    vol_cell = reach.h_m * reach.w_m * reach.dx_m
    mass0 = float(np.sum(vol_cell * reach.s_psu))
    bdy_net_salt = 0.0

    dt_s = 300.0
    idx_no_top = reach.n_trunk + reach.n_north - 1
    idx_so_top = reach.n_trunk + reach.n_north + reach.n_south - 1

    # 12 steps landward (-400 m^3/s) + 12 steps seaward (+400 m^3/s), repeated 4 times (96 steps):
    for step_idx in range(96):
        q_tidal = -400.0 if (step_idx % 24) < 12 else +400.0
        out = reach.step(
            dt_s, 0.0, s_bg, 0.0, 0.0,
            s_north_psu=s_bg, s_south_psu=s_bg, south_exports_m3_s=0.0,
            enable_tidal_prism=False, sv_flows=(q_tidal, 0.0, 0.0), tvd_minmod=True,
        )
        qm = out["q_mouth_seaward_m3_s"]
        # Implicit boundary fluxes matching lines 410-426 of shoal.py:
        flux_in_mouth = (-qm * s_bg) if qm < 0.0 else (-qm * float(reach.s_psu[0]))
        flux_in_north = (q_tidal * s_bg) if q_tidal >= 0.0 else (q_tidal * float(reach.s_psu[idx_no_top]))
        flux_in_south = 0.0 * float(reach.s_psu[idx_so_top])
        bdy_net_salt += (flux_in_mouth + flux_in_north + flux_in_south) * dt_s

    assert len(raw_solves) == 96
    for step_i, raw in enumerate(raw_solves):
        assert float(raw.min()) >= s_min_init - 1e-9, f"Step {step_i} undershoot before clip: {raw.min()} < {s_min_init}"
        assert float(raw.max()) <= s_max_init + 1e-9, f"Step {step_i} overshoot before clip: {raw.max()} > {s_max_init}"

    mass_end = float(np.sum(vol_cell * reach.s_psu))
    closed_ledger_err = abs((mass_end - mass0) - bdy_net_salt) / mass0
    assert closed_ledger_err < 1e-12, f"Closed salt mass ledger error: {closed_ledger_err:.3e}"
