"""A physical postmortem must never rescue an unresolved optimizer status."""
import importlib.util
import json
import shutil
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
SPEC = importlib.util.spec_from_file_location("contest_candidate", HERE/"score_candidate.py")
C = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(C)


@pytest.mark.parametrize("change", [
    {"solver_failures": [{"label": "interval-101", "status": "AlmostSolved"}]},
    {"completed": False},
    {"support": "development"},
    {"all_gates_pass": False},
])
def test_candidate_is_not_scored_after_incomplete_or_unresolved_physics(tmp_path, change):
    candidate, independent = tmp_path/"candidate", tmp_path/"independent"
    candidate.mkdir()
    independent.mkdir()
    result = {"support": "full", "completed": True, "all_gates_pass": True,
              "solver_failures": [], "rows": [{}]*1345, **change}
    (candidate/"results.json").write_text(json.dumps(result))
    # Even apparently passing independent physical diagnostics cannot override
    # the declared optimization/completeness gate.
    (independent/"admission.json").write_text(json.dumps({"independent_continuous_pass": True}))
    (independent/"audit.json").write_text(json.dumps({"pass": True, "support": "full", "rows": [{}]*1345}))
    with pytest.raises(ValueError, match="Full independently admitted physical screen required"):
        C.admission(candidate, independent, {}, {})


def relocated_fixture(tmp_path):
    candidate, original, independent = (tmp_path/name for name in ["relocated", "original", "audit"])
    for folder in [candidate, original, independent]:
        folder.mkdir()
    parts = {}
    for name in ["coefficients-000.npz", "coefficients-084.npz"]:
        (original/name).write_bytes(name.encode()+b" original audited bytes")
        shutil.copyfile(original/name, candidate/name)
        parts[str(original/name)] = C.c.sha(original/name)
    plan = {"frozen_inputs": {}}
    for name in ["series", "geometry"]:
        path = tmp_path/name
        path.write_bytes(name.encode())
        plan["frozen_inputs"][name] = {"path": str(path), "sha256": C.c.sha(path)}
    result = {"support": "full", "completed": True, "all_gates_pass": True,
              "solver_failures": [], "rows": [{}]*1345, "plan_sha256": "declared-plan",
              "input_sha256": plan["frozen_inputs"]["series"]["sha256"],
              "geometry_sha256": {"coast": plan["frozen_inputs"]["geometry"]["sha256"]}}
    (candidate/"results.json").write_text(json.dumps(result))
    audit = {"pass": True, "support": "full", "rows": [{}]*1345, "plan_sha256": "declared-plan",
             "producer_results_sha256": C.c.sha(candidate/"results.json"), "coefficients": parts}
    (independent/"audit.json").write_text(json.dumps(audit))
    receipt = {"independent_continuous_pass": True, "plan_sha256": "declared-plan",
               "independent_audit_sha256": C.c.sha(independent/"audit.json")}
    (independent/"admission.json").write_text(json.dumps(receipt))
    return candidate, original, independent, {"candidate_plan_sha256": "declared-plan"}, plan


def test_exact_relocated_coefficient_copy_has_verified_load_inventory(tmp_path):
    candidate, _, independent, contract, plan = relocated_fixture(tmp_path)
    binding = C.admission(candidate, independent, contract, plan)
    assert binding["verified_coefficient_files"] == {name: C.c.sha(candidate/name)
        for name in ["coefficients-000.npz", "coefficients-084.npz"]}


@pytest.mark.parametrize("change", ["substituted", "extra", "missing"])
def test_relocated_candidate_cannot_use_unbound_or_missing_coefficients(tmp_path, change):
    candidate, original, independent, contract, plan = relocated_fixture(tmp_path)
    path = candidate/"coefficients-000.npz"
    if change == "substituted":
        path.write_bytes(b"different coefficients while original audited path remains intact")
    elif change == "extra":
        (candidate/"coefficients-168.npz").write_bytes(b"unreviewed part")
    else:
        path.unlink()
    assert (original/"coefficients-000.npz").is_file()
    with pytest.raises(ValueError, match="Candidate coefficient"):
        C.admission(candidate, independent, contract, plan)
