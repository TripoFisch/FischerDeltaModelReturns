"""Increment attribution preserves inventories and measures nonadditivity."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

from fdmr_plugins.dsm2 import qual_driver as qd
from fdmr_plugins.transport.assimilate import snapshot
from test_forecast_origin import case, experiment

PATH = Path(__file__).resolve().parents[2] / "tools/validation/assimilation/diagnose_transport.py"
SPEC = importlib.util.spec_from_file_location("diagnose_transport", PATH)
diagnosis = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(diagnosis)


def states():
    water, src, grid, initial, _, _, given, held, origin, last = case()
    initial.scheme = "upwind"
    _, _, before, _ = qd.run(water, src, grid, 0, origin // grid.dt, given + held, start=initial)
    after = snapshot(before)
    after.c += np.array([20., -10., 15., -5.])
    after.cp += 7.
    after.cn += np.array([-3., 5., -2.])
    after.added += after.mass() - before.mass()
    distances = diagnosis.boundary_distances(grid, [2])
    return water, src, grid, before, after, given + held, origin // grid.dt, last, distances


def test_partition_is_disjoint_and_inventory_conservative_without_mutation():
    _, _, _, before, after, _, _, _, distance = states()
    original = experiment.state_digest(before)
    parts = diagnosis.partition(before, after, distance, 1000.)
    mass = 0.
    for part in parts.values():
        state = diagnosis.perturbed(before, part, 1.)
        assert np.all(state.c >= 0) and np.all(state.cp >= 0)
        mass += state.mass() - before.mass()
    assert mass == pytest.approx(after.mass() - before.mass(), abs=1e-8)
    assert experiment.state_digest(before) == original
    after.cb[0][0] += 1
    with pytest.raises(ValueError, match="ground increment"):
        diagnosis.partition(before, after, distance, 1000.)


def test_upwind_components_superpose_and_close_paired_external_budgets():
    water, src, grid, before, after, points, issue, last, distances = states()
    result, arrays = diagnosis.propagate(water, src, grid, issue, last, before, after, points,
                                        distances, 1000., [1., .01])
    parts = ["near_positive", "near_negative", "far_positive", "far_negative"]
    errors = diagnosis.superposition(arrays, parts, [1., .01], points)
    assert abs(result["initial_partition_inventory_residual_uScm_m3"]) < 1e-8
    for stations in errors.values():
        for station in stations.values():
            assert station["maximum_absolute_residual_uScm"] < 1e-7
            assert station["passes_additive_screen"]
    for branch in result["branches"].values():
        budget = branch["paired_budget_difference"]
        assert abs(budget["in"]) < 1e-8  # identical prescribed incoming loads
        assert abs(budget["mass_end"] - budget["mass_start"] - budget["in"] + budget["out"]) < 1e-6
    # A nonadditive response is detected rather than silently called a tracer.
    arrays["near_positive_1.0"] += 10.
    errors = diagnosis.superposition(arrays, parts, [1.], points)
    assert not errors["1.0"][points[0][0]]["passes_additive_screen"]
