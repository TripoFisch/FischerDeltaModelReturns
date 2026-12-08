"""Verification of floating-roof open-channel ice hydraulics and 4-state seasonal cycle (#273)."""

from __future__ import annotations

import pytest

fdmr_py = pytest.importorskip("fdmr_py")


def test_sabaneev_composite_roughness_and_fixed_discharge_stage_rise():
    nb = 0.025
    ni = 0.055
    assert fdmr_py.ice_composite_manning(120.0, 120.0, 0.0, nb, ni) == pytest.approx(nb, rel=1e-12)
    sab = fdmr_py.ice_sabaneev_manning(nb, ni)
    assert fdmr_py.ice_composite_manning(120.0, 120.0, 1.0, nb, ni) == pytest.approx(sab, rel=1e-12)
    assert sab == pytest.approx(((nb**1.5 + ni**1.5) / 2.0) ** (2.0 / 3.0), rel=1e-12)

    open_st = fdmr_py.ice_wide_normal_stage(400.0, 120.0, 1e-4, nb, 0.0, 0.0, nb)
    locked_st = fdmr_py.ice_wide_normal_stage(400.0, 120.0, 1e-4, nb, 1.0, 0.60, nb)
    # Double wetted perimeter at equal Manning n raises liquid depth by 2^(2/5) = 1.3195079
    assert locked_st["liquid_depth_m"] / open_st["liquid_depth_m"] == pytest.approx(2.0**0.4, rel=1e-12)
    assert locked_st["total_stage_m"] == pytest.approx(locked_st["liquid_depth_m"] + 0.90 * 0.60, rel=1e-12)
    assert locked_st["effective_from_stage_m"] == pytest.approx(locked_st["liquid_depth_m"], rel=1e-12)


def test_four_state_seasonal_ice_cycle_and_surface_shielding():
    tr = fdmr_py.SeasonalIceTracker()
    assert tr.state == "open_summer"

    # Fall freeze-up frazil slush spike
    st, m = tr.step(2 * 86_400.0, -6.0, 0.05, 160.0)
    assert st == "fall_freeze_up"
    assert m["n_ice"] == pytest.approx(0.055)
    assert 0.0 < m["ice_cover"] < 1.0

    # Winter lock: zero wind/reaeration and thermally smoothed ice ceiling
    for _ in range(25):
        st, m = tr.step(86_400.0, -10.0, 0.0, 150.0)
    assert st == "winter_locked"
    assert m["ice_cover"] == pytest.approx(1.0)
    assert m["surface_wind_factor"] == pytest.approx(0.0)
    assert m["reaeration_factor"] == pytest.approx(0.0)
    assert m["n_ice"] < 0.030

    # Mechanical spring breakup from freshet discharge surge
    st, m = tr.step(86_400.0, 5.0, 1.5, 400.0)
    assert st == "spring_breakup"
    assert m["port_constriction"] > 0.20
    assert m["bed_scour_multiplier"] > 2.0

    # Complete spring melt back to open summer
    for _ in range(15):
        st, m = tr.step(86_400.0, 12.0, 8.0, 320.0)
    assert st == "open_summer"
    assert m["ice_cover"] == pytest.approx(0.0)
    assert m["surface_wind_factor"] == pytest.approx(1.0)
