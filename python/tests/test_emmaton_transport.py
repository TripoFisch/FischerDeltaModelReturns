"""Transparent diagnostics and analytic controls, without target calibration."""

import importlib.util
from pathlib import Path

import numpy as np
import pytest
from fdmr_plugins import transport

PATH = (
    Path(__file__).resolve().parents[2]
    / "tools/validation/emmaton_transport/diagnostics.py"
)
spec = importlib.util.spec_from_file_location("emmaton_test_diagnostics", PATH)
d = importlib.util.module_from_spec(spec)
spec.loader.exec_module(d)


def test_instrumentation_is_numerically_transparent():
    net = transport.Network(
        3, [0, 1], [1, 2], [2000.0, 2000.0], [100.0, 100.0], boundary_nodes=[0, 2]
    )
    volume = np.full(2, 200000.0)
    ordinary = transport.Transport(net, volume, conc=7.0)
    watched = d.InstrumentedTransport(net, volume, conc=7.0)
    for q in (50.0, 0.0, -40.0, 20.0):
        water = transport.Water(
            300.0, volume, np.full((2, 2), q), boundary_conc=np.array([2.0, 0.0, 9.0])
        )
        ordinary.step(water)
        watched.step(water)
    for name in ("c", "cn", "cp", "v", "vp", "node_concentration_time"):
        assert np.array_equal(getattr(ordinary, name), getattr(watched, name))
    assert (
        ordinary.mass() == watched.mass()
        and ordinary.inn == watched.inn
        and ordinary.out == watched.out
    )
    assert len(watched.interval_diagnostics) == 4


def test_operator_distinction_does_not_change_state():
    net = transport.Network(2, [0], [1], [1000.0], [0.0], boundary_nodes=[0, 1])
    block = transport.Transport(net, np.array([100000.0]), conc=4.0)
    block.cn[:] = [1.0, 9.0]
    points = [("start", 0, 0.0), ("middle", 0, 500.0), ("end", 0, 1000.0)]
    before = block.c.copy()
    mass = block.mass()
    assert [block.at(c, x) for _, c, x in points] == [1.0, 4.0, 9.0]
    assert np.array_equal(d.adjacent_values(block, points), [4.0, 4.0, 4.0])
    assert np.array_equal(block.c, before) and block.mass() == mass


def test_exact_reversal_water_uses_true_zero_crossings():
    knots = d.reversal_knots(44712.0, 300.0)
    motion = d.displacement(knots, 0.6, 44712.0)
    assert knots[0] == 0.0 and knots[-1] == 44712.0 and 22356.0 in knots
    assert motion[-1] == pytest.approx(0.0, abs=1e-12)
    assert abs(np.diff(motion)).sum() == pytest.approx(
        2 * 0.6 * 44712.0 / np.pi, rel=1e-14
    )


def test_gaussian_cell_average_preserves_analytic_inventory():
    edges = np.arange(0.0, 40000.0 + 200.0, 200.0)
    c = d.gaussian_average(edges[:-1], edges[1:], 20000.0, 800.0, 800.0)
    wider = d.gaussian_average(edges[:-1], edges[1:], 20000.0, 2000.0, 800.0)
    assert np.sum(c * 200.0) == pytest.approx(np.sqrt(2 * np.pi) * 800.0, rel=1e-12)
    assert np.sum(wider * 200.0) == pytest.approx(np.sum(c * 200.0), rel=1e-12)


def test_linear_junction_control_has_known_time_centering(monkeypatch):
    setup = {
        "length_each_m": 2000.0,
        "area_m2": 100.0,
        "initial_intercept": 10.0,
        "slope_per_m": 0.001,
        "duration_s": 300.0,
    }
    monkeypatch.setattr(transport, "COURANT", 0.9)
    for u in (-0.5, 0.5):
        result = d.linear_junction(setup, 200.0, u)
        assert result["substeps"] == 1
        assert result["node_minus_exact_end"] == pytest.approx(
            0.001 * u * 150.0, abs=1e-12
        )


def test_invalid_cell_width_is_rejected():
    with pytest.raises(ValueError):
        d.gaussian_average(np.array([1.0]), np.array([1.0]), 0.0, 1.0, 1.0)


def test_prescribed_junction_water_defect_is_reported_not_injected():
    net = transport.Network(
        3, [0, 1], [1, 2], [2000.0, 2000.0], [0.0, 0.0], boundary_nodes=[0, 2]
    )
    volume = np.full(2, 200000.0)
    ordinary = transport.Transport(net, volume, conc=7.0)
    watched = d.InstrumentedTransport(net, volume, conc=7.0)
    water = transport.Water(
        300.0,
        volume,
        np.array([[50.0, 50.0], [55.0, 55.0]]),
        boundary_conc=np.full(3, 7.0),
    )
    ordinary.step(water)
    watched.step(water)
    row = watched.interval_diagnostics[-1]
    assert row[2] == pytest.approx(5.0 * 7.0 * 300.0)
    assert row[9] == pytest.approx(row[2])
    assert row[10] == 0.0 and abs(row[11]) < 1e-8
    assert row[3] > 1e-8 and row[12] < 1e-12
    assert np.array_equal(ordinary.c, watched.c) and ordinary.mass() == watched.mass()


def test_existing_volume_floor_inventory_is_explicit():
    net = transport.Network(2, [0], [1], [1000.0], [0.0], boundary_nodes=[0, 1])
    block = d.InstrumentedTransport(net, np.array([0.5]), conc=7.0)
    block.step(transport.Water(300.0, np.array([1.0]), np.zeros((1, 2))))
    row = block.interval_diagnostics[-1]
    assert row[2] == pytest.approx(3.5)
    assert row[9] == 0.0 and row[10] == pytest.approx(3.5)
    assert abs(row[11]) < 1e-12


def test_unexplained_state_change_still_fails(monkeypatch):
    original = transport.Transport.step

    def corrupt(self, water):
        result = original(self, water)
        self.c[0] += 1.0
        return result

    monkeypatch.setattr(transport.Transport, "step", corrupt)
    net = transport.Network(2, [0], [1], [1000.0], [0.0], boundary_nodes=[0, 1])
    block = d.InstrumentedTransport(net, np.array([100000.0]), conc=7.0)
    with pytest.raises(ValueError, match="unexplained"):
        block.step(transport.Water(300.0, np.array([100000.0]), np.zeros((1, 2))))
