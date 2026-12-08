"""Verification of PortSplitMinmod (#282) and density-braked parallel-lane mixing (#279)."""

from __future__ import annotations

import pytest

fdmr_py = pytest.importorskip("fdmr_py")


def _make_lane(salinity_top: float, salinity_bot: float, temp_c: float, dispersion: float = 8.0):
    if not hasattr(fdmr_py, "Layered"):
        pytest.skip("fdmr_py compiled without layered feature")
    cell = ([-10.0, 10.0], [100.0, 100.0], [100.0, 120.0], 250.0)
    faces = [(-1, 0, 125.0, 90.0, -1, 1)]
    faces += [(i - 1, i, 250.0, 90.0, i - 1, i + 1) for i in range(1, 4)]
    faces += [(3, -2, 125.0, 90.0, 3, -1)]
    blk = fdmr_py.Layered(
        [cell] * 4,
        faces,
        2,
        layers=2,
        manning=0.025,
        temperature=temp_c,
        dispersion=dispersion,
    )
    blk.set_still(0.0, [-5.0], [salinity_top, salinity_bot])
    return blk


def test_stateless_confluence_ri_zero_identity_and_high_ri_stretch():
    iso = fdmr_py.confluence_transverse_metrics(
        0.0, 20.0, 0.0,
        0.0, 20.0, 0.0,
        15.0, 2000.0, 500.0, 1.2, 0.07,
    )
    assert iso["ri"] == 0.0
    assert iso["e_eff_m2s"] == pytest.approx(iso["e_t_m2s"], rel=1e-12)
    assert iso["mixing_length_damped_m"] == pytest.approx(iso["mixing_length_unbraked_m"], rel=1e-12)

    damped = fdmr_py.confluence_transverse_metrics(
        0.0, 30.0, 0.005,
        0.0, 22.0, 0.400,
        20.0, 3000.0, 1000.0, 1.4, 0.089,
    )
    assert damped["ri"] > 50.0
    assert damped["mixing_length_damped_m"] / damped["mixing_length_unbraked_m"] > 1500.0


def test_layered_port_split_minmod_and_parallel_lane_transverse_conservation():
    lane_a = _make_lane(10.0, 24.0, 14.0, dispersion=8.0)
    lane_b = _make_lane(28.0, 32.0, 12.0, dispersion=8.0)

    lane_a.set_transport_scheme("PortSplitMinmod")
    assert lane_a.transport_scheme() == "PortSplitMinmod"
    lane_a.set_tracer([[1.0, 0.2], [3.0, 0.5], [5.0, 1.0], [2.0, 0.4]])
    lane_b.set_tracer([[0.0, 0.0]] * 4)

    bounds = [
        ("flow", 150.0, [], [10.0]),
        ("level", 0.0, [-5.0], [10.0, 24.0]),
    ]
    q = [[150.0, 50.0]] * 5
    lane_a.step_prescribed_carrier(0.5, q, bounds, [[0.0, 0.0], [0.0, 0.0]])
    audit = lane_a.transport_audit()
    assert audit["dye"]["dispersion_fallback"] == 0
    assert audit["dye"]["invalid_partition_fallback"] == 0
    assert audit["dye"]["reconstructed"] > 0

    def totals(a, b):
        vol = sum(sum(r) * 250.0 for blk in (a, b) for r in blk.areas())
        salt = sum(sum(r) for blk in (a, b) for r in blk.salt_mass())
        dye = sum(sum(r) for blk in (a, b) for r in blk.tracer_mass())
        return vol, salt, dye

    v0, s0, d0 = totals(lane_a, lane_b)
    rep = lane_a.transverse_exchange(lane_b, 30.0, 1600.0, lock_exchange_c=0.25)
    v1, s1, d1 = totals(lane_a, lane_b)

    assert rep["mean_ri"] > 100.0
    assert rep["mean_e_eff_m2s"] < rep["mean_et_m2s"] * 0.01
    assert rep["water_exchanged_m3"] > 0.0
    assert v1 == pytest.approx(v0, rel=1e-12)
    assert s1 == pytest.approx(s0, rel=1e-12)
    assert d1 == pytest.approx(d0, rel=1e-12)
