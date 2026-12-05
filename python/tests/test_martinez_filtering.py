import importlib.util
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest


def load(name):
    path = Path(__file__).resolve().parents[2]/"tools/validation/martinez_filtering"/(name+".py")
    spec = importlib.util.spec_from_file_location("test_martinez_"+name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


boundary, score = load("boundary"), load("score")


def rows(values, cadence=900):
    return {i*cadence: {"date": "unused raw label", "value": value, "dataFlag": " ", "obsDate": "unchanged"}
            for i, value in enumerate(values)}


def test_native_spike_rejection_preserves_reason_and_range_only_diagnostic():
    source = rows([100., 100., 900., 100., 100.])
    t, candidate, audit = boundary.prepare(source, 900, "gap-aware")
    _, diagnostic, retained = boundary.prepare(source, 900, "range")
    np.testing.assert_array_equal(t, np.arange(5)*900)
    np.testing.assert_array_equal(candidate, [100.]*5)
    assert diagnostic[2] == 900.
    assert audit["rows"][2]["spike_check"] == "suspect_inherited_threshold"
    assert not audit["rows"][2]["retained"]
    assert retained["rows"][2]["retained"]
    assert retained["rows"][2]["spike_check"] == "suspect_inherited_threshold"
    assert audit["filled_slots"][0]["reason"] == "spike_rejected"


def test_gap_aware_rule_never_compares_across_an_absent_or_invalid_neighbor():
    source = rows([100., None, 1000., None, 100.])
    _, candidate, audit = boundary.prepare(source, 900, "gap-aware")
    _, legacy, old = boundary.prepare(source, 900, "legacy")
    assert candidate[2] == 1000.
    assert legacy[2] == 100.
    assert audit["rows"][2]["spike_check"] == "not_evaluated_cadence_gap"
    assert old["rows"][2]["native_neighbors_exact"] is False


def test_hard_qc_and_provider_flags_do_not_silently_become_pass():
    source = rows([100., -9999., np.nan, 0., 60001., 200.])
    _, _, audit = boundary.prepare(source, 900, "range")
    assert [r["hard_check"] for r in audit["rows"]] == ["range_pass", "missing", "missing", "outside_range", "outside_range", "range_pass"]
    assert audit["hard_valid_rows"] == 2
    assert audit["rows"][0]["source_flag"] == " "
    source[0]["dataFlag"] = "Q"
    with pytest.raises(ValueError, match="uninterpreted primary flag"):
        boundary.prepare(source, 900, "gap-aware")


def test_six_hour_limit_applies_to_interpolation_not_carry_forward():
    source = {0: rows([100.])[0], 8*3600: rows([900.])[0]}
    t, values, audit = boundary.prepare(source, 900, "range")
    np.testing.assert_array_equal(values[:-1], np.full(len(t)-1, 100.))
    assert values[-1] == 900.
    assert audit["max_fill_age_s"] == 8*3600-900
    assert all(r["method"] == "carry_forward" for r in audit["filled_slots"])
    source = {0: rows([100.])[0], 6*3600: rows([700.])[0]}
    t, values, audit = boundary.prepare(source, 900, "range")
    assert values[12] == 400.
    assert all(r["method"] == "linear_bridge" for r in audit["filled_slots"])


def test_actual_native_cadence_and_held_model_operator_are_distinct():
    # A smooth sampled extremum can fail an hourly500 rule yet pass the same rule at15min.
    quarter = rows([100., 400., 800., 1000., 1100., 1000., 800., 400., 100.])
    hourly = {t: r for t, r in quarter.items() if t % 3600 == 0}
    t, q, _ = boundary.prepare(quarter, 900, "gap-aware")
    h_t, h, _ = boundary.prepare(hourly, 3600, "legacy")
    assert q[4] == 1100.
    assert h[1] == 100.
    np.testing.assert_array_equal(boundary.held_on_steps(t, q, np.array([0, 300, 600, 900])), [100., 100., 100., 400.])
    assert boundary.held_on_steps(h_t, h, np.array([0, 300, 600, 900]))[-1] == 100.


def test_replacement_keeps_origin_history_other_ports_and_original_unchanged():
    source = SimpleNamespace(boundary={2: np.array([1., 2., 3., 4.]), 5: np.array([8., 9., 10., 11.])}, conc={"drain": np.array([5.]*4)})
    candidate = boundary.replace_after_origin(source, 2, np.array([100.]*4), 1)
    np.testing.assert_array_equal(candidate.boundary[2], [1., 2., 100., 100.])
    np.testing.assert_array_equal(source.boundary[2], [1., 2., 3., 4.])
    np.testing.assert_array_equal(candidate.boundary[5], source.boundary[5])
    np.testing.assert_array_equal(candidate.conc["drain"], source.conc["drain"])


def test_stage_water_budget_includes_pools_signed_external_ports_banks_and_reversal():
    basin = SimpleNamespace(face_a=[0], bank_node=np.array([0, 1]))
    net = SimpleNamespace(up=np.array([0, 1]), down=np.array([1, 0]), open_node=np.array([0, 1]), basins=[basin])
    grid = SimpleNamespace(net=net, qext_pool=np.array([False, False, True]), qext_at=np.array([0, 0, 0]))
    water = SimpleNamespace(flow=np.array([[[10., 0.], [0., 3.]], [[-10., 0.], [0., -3.]]]),
        opening_flow=np.array([[2., 900.], [-2., 900.]]), qext=np.array([[5., -1., 800.], [-5., 1., 800.]]),
        basin_flow=[np.array([[700., -1., 600.], [700., 1., 600.]])])
    incoming, outgoing = boundary.stage_exchange(water, grid, 0)
    np.testing.assert_array_equal(incoming, [4., 0.])
    np.testing.assert_array_equal(outgoing, [0., 4.])


def test_independent_stage_integral_equals_transport_input_counter_under_reversal():
    from fdmr_plugins.transport import Network, Transport, Water
    net = Network(2, [0, 1], [1, 0], [100., 100.], [0., 0.], 1, [(0, 0), (0, 1)], [0])
    grid = SimpleNamespace(net=net, qext_pool=np.array([False, False]), qext_at=np.array([0, 0]))
    flow = np.array([[[10., 0.], [0., 3.]], [[-10., 0.], [0., -3.]]])
    openings = np.array([[2., 0.], [-2., 0.]])
    external = np.array([[5., -1.], [-5., 1.]])
    water = SimpleNamespace(flow=flow, opening_flow=openings, qext=external, basin_flow=[])
    incoming, _ = boundary.stage_exchange(water, grid, 0)
    for k in range(2):
        counters = []
        for concentration in (10., 20.):
            transport = Transport(net, np.array([1000., 1000.]), conc=10., pool_volume=np.array([1000.]))
            n_in = np.array([max(external[k, 0], 0)+max(external[k, 1], 0), 0.])
            n_out = np.array([max(-external[k, 0], 0)+max(-external[k, 1], 0), 0.])
            transport.step(Water(.1, np.array([1000., 1000.]), flow[k], pool_volume=np.array([1000.]),
                opening_flow=openings[k], node_inflow=n_in, node_outflow=n_out, node_load=10*n_in,
                boundary_conc=np.array([concentration, 0.])))
            counters.append(transport.inn)
        assert counters[1]-counters[0] == pytest.approx(incoming[k]*.1*10.)


def test_material_gate_requires_absolute_and_relative_changes_without_hiding_harm():
    assert score.material_change(1000., 995.)["verdict"] == "smaller_change"
    assert score.material_change(1000., 990.)["verdict"] == "material_improvement"
    assert score.material_change(2., 2.9)["verdict"] == "smaller_change"
    assert score.material_change(2., 3.)["verdict"] == "material_harm"
