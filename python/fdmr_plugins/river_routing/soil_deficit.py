"""Continuous millimeter soil-water deficit runoff accounting (`v1.9.0`).

Replaces seasonal wetness-percentile curve-number scaling (`cn_for_wetness`,
which worsened 130 held-out California storms from 62% to 70% median error
because 'wetter than usual for summer' still leaves deep dry pore space) and
24-hour memory resets (`DRY_GAP_H = 24`) with a physical millimeter soil-water
deficit store `D(t) in [0, S_max_mm]`.

At every hourly step `dt_h`:
1. Infiltrating capacity depends directly on the remaining pore deficit `D(t)`
   (mm of water the catchment can still absorb before rapid saturation-excess
   and preferential drainage take over).
2. Every millimeter of precipitation `P` is partitioned with exact mass balance:
       P = Q_direct + dS_soil + E_et + Q_perc
   where `S_soil(t) = S_max_mm - D(t)`.
3. Satellite volumetric soil moisture (`theta_smap` m3/m3 from NASA SMAP L4
   root-zone/surface product) maps directly to physical deficit
       D_smap = clip((theta_sat - theta_smap) * root_depth_mm, 0, S_max_mm)
   and can be bridged forward across SMAP's ~2.5-day latency using observed
   interim rain and potential evapotranspiration before forecast issue time.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass


@dataclass
class SoilDeficitResult:
    """Hourly outputs and closed millimeter water ledger for a catchment run."""

    direct_runoff_mm: list[float]
    percolation_baseflow_mm: list[float]
    evapotranspiration_mm: list[float]
    deficit_mm: list[float]
    total_rain_mm: float
    total_direct_runoff_mm: float
    total_percolation_mm: float
    total_et_mm: float
    storage_change_mm: float
    mass_balance_residual_mm: float


def deficit_from_smap_volumetric(
    theta_m3_m3: float,
    *,
    theta_sat: float = 0.44,
    theta_wilt: float = 0.10,
    root_depth_mm: float = 1000.0,
    s_max_mm: float | None = None,
) -> float:
    """Convert SMAP volumetric root-zone moisture (m3/m3) into millimeter pore deficit `D`."""
    cap = s_max_mm if s_max_mm is not None else max(10.0, (theta_sat - theta_wilt) * root_depth_mm)
    th = min(max(float(theta_m3_m3), theta_wilt), theta_sat)
    raw_def = (theta_sat - th) / max(theta_sat - theta_wilt, 1e-6) * cap
    return min(max(raw_def, 0.0), cap)


def bridge_smap_latency_deficit(
    smap_deficit_mm: float,
    interim_rain_mm: Sequence[float],
    *,
    s_max_mm: float,
    et_mm_per_day: float = 2.0,
    drain_tau_days: float = 12.0,
    step_h: float = 1.0,
) -> float:
    """Advance a lagged SMAP deficit observation across its ~2.5-day latency to forecast issue time."""
    res = simulate_soil_deficit_runoff(
        interim_rain_mm,
        s_max_mm=s_max_mm,
        initial_deficit_mm=smap_deficit_mm,
        et_mm_per_day=et_mm_per_day,
        drain_tau_days=drain_tau_days,
        step_h=step_h,
    )
    return res.deficit_mm[-1] if res.deficit_mm else min(max(smap_deficit_mm, 0.0), s_max_mm)


def simulate_soil_deficit_runoff(
    rain_mm: Sequence[float],
    *,
    s_max_mm: float,
    initial_deficit_mm: float,
    ia_fraction: float = 0.08,
    et_mm_per_day: float = 1.8,
    drain_tau_days: float = 10.0,
    impervious_fraction: float = 0.0,
    step_h: float = 1.0,
) -> SoilDeficitResult:
    """Run continuous millimeter soil-deficit storm-runoff accounting with exact water balance."""
    s_cap = max(float(s_max_mm), 1.0)
    imp = min(max(float(impervious_fraction), 0.0), 0.95)
    d = min(max(float(initial_deficit_mm), 0.0), s_cap)
    s_init = s_cap - d

    et_step_max = max(0.0, float(et_mm_per_day)) * (step_h / 24.0)
    k_drain = (step_h / 24.0) / max(float(drain_tau_days), 0.25)
    # Field-capacity gravity drainage threshold (`top 35%` of pore space drains between storms)
    s_fc = 0.65 * s_cap

    q_out: list[float] = []
    perc_out: list[float] = []
    et_out: list[float] = []
    def_out: list[float] = []

    tot_p = tot_q = tot_perc = tot_et = 0.0

    for p_raw in rain_mm:
        p = max(0.0, float(p_raw or 0.0))
        tot_p += p
        s_curr = s_cap - d

        # 1. Direct impervious runoff + pervious variable-source saturation runoff (PDM / Zhao-Moore form)
        q_imp = imp * p
        p_perv = (1.0 - imp) * p

        ia = ia_fraction * d
        if p_perv <= 0.0:
            q_perv = 0.0
        elif d <= 1e-9:
            q_perv = p_perv
        elif p_perv <= ia:
            q_perv = 0.0
        else:
            eff = p_perv - ia
            q_perv = (eff * eff) / (eff + d)
            # Never allow infiltration `p_perv - q_perv` to exceed remaining pore deficit `d`!
            infil_try = p_perv - q_perv
            if infil_try > d:
                q_perv = p_perv - d

        infil = p_perv - q_perv
        s_after_rain = min(s_cap, s_curr + infil)
        # Any numerical overflow beyond `s_cap` goes straight to saturation-excess runoff
        overflow = max(0.0, (s_curr + infil) - s_cap)
        q_step = q_imp + q_perv + overflow

        # 2. Gravity percolation / interflow recharge when `s_after_rain > s_fc` (restores storm-to-storm deficit gradually!)
        if s_after_rain > s_fc:
            perc = min(s_after_rain - s_fc, (s_after_rain - s_fc) * min(1.0, k_drain))
        else:
            perc = 0.0
        s_after_perc = s_after_rain - perc

        # 3. Moisture-limited evapotranspiration
        et = min(s_after_perc, et_step_max * (s_after_perc / s_cap))
        s_end = s_after_perc - et
        d = s_cap - s_end

        q_out.append(q_step)
        perc_out.append(perc)
        et_out.append(et)
        def_out.append(d)

        tot_q += q_step
        tot_perc += perc
        tot_et += et

    s_final = s_cap - d
    ds = s_final - s_init
    residual = tot_p - (tot_q + tot_perc + tot_et + ds)

    return SoilDeficitResult(
        direct_runoff_mm=q_out,
        percolation_baseflow_mm=perc_out,
        evapotranspiration_mm=et_out,
        deficit_mm=def_out,
        total_rain_mm=tot_p,
        total_direct_runoff_mm=tot_q,
        total_percolation_mm=tot_perc,
        total_et_mm=tot_et,
        storage_change_mm=ds,
        mass_balance_residual_mm=residual,
    )
