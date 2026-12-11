"""Unit tests for v1.9.0 solver physics upgrades:
1. Compound-section width-centroid `P1_b(z)` exact salt-inventory conservation (`layered.sample_p1_profile`).
2. Millimeter soil-water deficit runoff accounting, back-to-back storm memory, and SMAP latency bridging (`soil_deficit`).
"""

from __future__ import annotations

import numpy as np

from fdmr_plugins.layered import sample_p1_profile
from fdmr_plugins.river_routing.soil_deficit import (
    bridge_smap_latency_deficit,
    deficit_from_smap_volumetric,
    simulate_soil_deficit_runoff,
)


def _interp_w(z: float, sz: list[float], sw: list[float]) -> float:
    return float(np.interp(z, sz, sw))


def test_compound_section_p1_conserves_layer_salt_to_machine_precision() -> None:
    # Carquinez / Rotterdam style compound trench + broad shallow shelf
    section_z = [-24.0, -10.0, -7.0, -6.5, 2.0]
    section_w = [180.0, 260.0, 320.0, 1450.0, 1620.0]
    levels = [0.6, -5.0, -11.5, -24.0]
    salinities = [8.4, 17.9, 27.6]

    for k in range(3):
        zb, zt = levels[k + 1], levels[k]
        # High-order composite Gauss-Legendre quadrature over piecewise-linear knots
        knots = [zb] + [zk for zk in section_z if zb < zk < zt] + [zt]
        gq, gw = np.polynomial.legendre.leggauss(8)
        area_k = 0.0
        salt_k = 0.0
        for a, b in zip(knots[:-1], knots[1:]):
            mid, half = 0.5 * (a + b), 0.5 * (b - a)
            for xi, wi in zip(gq, gw):
                zp = float(mid + half * xi)
                bz = _interp_w(zp, section_z, section_w)
                sz = sample_p1_profile(levels, salinities, zp, section_z=section_z, section_w=section_w)
                area_k += float(wi) * half * bz
                salt_k += float(wi) * half * bz * sz
        recovered_mean = salt_k / area_k
        assert abs(recovered_mean - salinities[k]) < 1e-12, (
            f"Layer {k} compound salt mean mismatch: {recovered_mean} vs {salinities[k]}"
        )


def test_soil_deficit_closes_millimeter_budget_and_remembers_storm1() -> None:
    # Back-to-back storms separated by 36 dry hours (> 24h old DRY_GAP_H reset!)
    storm1 = [4.0] * 15  # 60 mm
    dry_36h = [0.0] * 36
    storm2 = [4.0] * 15  # 60 mm

    res_pair = simulate_soil_deficit_runoff(storm1 + dry_36h + storm2, s_max_mm=140.0, initial_deficit_mm=110.0)
    res_single = simulate_soil_deficit_runoff(storm2, s_max_mm=140.0, initial_deficit_mm=110.0)

    assert abs(res_pair.mass_balance_residual_mm) < 1e-10
    q_storm1 = sum(res_pair.direct_runoff_mm[:15])
    q_storm2_after_storm1 = sum(res_pair.direct_runoff_mm[51:])
    assert q_storm2_after_storm1 > 2.0 * q_storm1
    assert q_storm2_after_storm1 > 2.0 * res_single.total_direct_runoff_mm


def test_smap_volumetric_to_deficit_and_latency_bridge() -> None:
    d_dry = deficit_from_smap_volumetric(0.14, theta_sat=0.44, theta_wilt=0.10, s_max_mm=150.0)
    d_wet = deficit_from_smap_volumetric(0.41, theta_sat=0.44, theta_wilt=0.10, s_max_mm=150.0)
    assert d_dry > 120.0
    assert d_wet < 20.0
    # 25 mm rain during 60-hour SMAP latency shrinks deficit before issue time
    d_bridged = bridge_smap_latency_deficit(d_dry, [0.0] * 48 + [2.5] * 10 + [0.0] * 2, s_max_mm=150.0)
    assert d_bridged < d_dry - 15.0
