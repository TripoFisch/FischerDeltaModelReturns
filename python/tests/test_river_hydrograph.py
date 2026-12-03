import importlib.util
from pathlib import Path

import pytest


def module():
    path = Path(__file__).resolve().parents[2] / "tools/validation/river_hydrograph/run.py"
    spec = importlib.util.spec_from_file_location("river_hydrograph", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_outgoing_mass_is_not_renormalized_when_tail_has_not_arrived():
    result = module().summarize([(3600.0, 20.0), (7200.0, 30.0)],
        {"released": 100.0, "past_end": 50.0, "in_water": 50.0,
         "decayed": 0.0, "to_air": 0.0, "recovered": 0.0}, 0, 10800, 100)
    assert result["arrived_fraction"] == 0.5
    assert result["arrival_seconds"]["p50"] == 7200
    assert result["arrival_seconds"]["p95"] is None
    assert result["mass_residual_kg"] == 0
    assert sum(r["mass_kg"] for r in result["hydrograph"]) == 50
    assert result["peak_kg_per_s"] == pytest.approx(30 / 3600)


def test_handoff_budget_disagreement_is_an_error():
    with pytest.raises(ValueError, match="outflow"):
        module().summarize([(10, 1)], {"released": 2, "past_end": 2,
            "in_water": 0, "decayed": 0, "to_air": 0, "recovered": 0}, 0, 100, 2)
