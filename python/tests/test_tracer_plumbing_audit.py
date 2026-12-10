"""Permanent CI regression test for per-connection passive tracer plumbing across all 4 regions (C94A)."""
from __future__ import annotations

import importlib.util
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
AUDIT_PATH = REPO_ROOT / "tools" / "validation" / "v160_completeness_and_severe_weather_20261210" / "run_c94a_tracer_plumbing_audit.py"


def test_passive_tracer_plumbing_all_regions():
    spec = importlib.util.spec_from_file_location("run_c94a_tracer_plumbing_audit", AUDIT_PATH)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    res = mod.run_full_audit()

    assert res["max_global_mass_error_rel"] < 1e-11
    col = res["gate_and_topology_invariants"]["columbia"]
    assert col["skipanon_first_receiving"] == "warrenton-mouth"
    assert col["dairy_creek_closed_flux_kg"] == 0.0
    assert col["dairy_creek_reopened_flux_kg"] > 0.0

    rm = res["gate_and_topology_invariants"]["rhine-meuse"]
    assert rm["closed_balgstuw_ramspol_flux_kg"] == 0.0

    ny = res["gate_and_topology_invariants"]["ny-harbor"]
    assert ny["brooklyn_bridge_opposite_directions"] is True

    sfb = res["regions"]["sf-bay-delta"]["invariants"]
    assert all(sfb.values())
