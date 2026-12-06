"""Decision and identity gates tested independently of native outputs."""
import copy
import importlib.util
from pathlib import Path

import pytest

SPEC = importlib.util.spec_from_file_location("paired_comparison", Path(__file__).with_name("compare.py"))
C = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(C)


def record():
    summary = {f"{p}_layer{k}": {"rms_over_eight_noninitial_common_times": .2,
                               "rms_concentration_error_over_eight_noninitial_times": 1e-6}
               for p in C.S.PROFILES for k in (0, 1)}
    scores = [{"time_s": t * 5589., "profile": p, "layer": k,
               "relative_l1_mass_error": .2, "concentration_rmse_kgm3": 1e-6,
               "max_concentration_error_kgm3": 2e-6}
              for t in range(1, 9) for p in C.S.PROFILES for k in (0, 1)]
    return {"carrier": "constant_same", "dx_m": 500., "target_advection_courant": .2,
            "continuum_l1_summary": summary, "scores": scores}


def test_all_raw_harms_survive_accounting_envelope():
    baseline = record()
    candidate = copy.deepcopy(baseline)
    candidate["continuum_l1_summary"]["hat_layer0"]["rms_over_eight_noninitial_common_times"] += 1e-10
    candidate["scores"][0]["relative_l1_mass_error"] += .01
    groups, panels = C.comparison_rows([baseline], [candidate])
    assert len(groups) == 4 and len(panels) == 32
    group = next(g for g in groups if g["profile"] == "hat" and g["layer"] == 0)
    assert group["pass"] and group["relative_l1"]["raw_harm"]
    assert sum(p["relative_l1_mass_error"]["raw_harm"] for p in panels) == 1
    candidate["continuum_l1_summary"]["hat_layer0"]["rms_over_eight_noninitial_common_times"] += .01
    assert not all(g["pass"] for g in C.comparison_rows([baseline], [candidate])[0])


def test_missing_and_duplicate_case_or_time_identity_is_refused():
    baseline = record()
    with pytest.raises(C.S.EvidenceError, match="case identities"):
        C.comparison_rows([baseline, baseline], [baseline])
    candidate = copy.deepcopy(baseline)
    candidate["scores"].pop()
    with pytest.raises(C.S.EvidenceError, match="time support"):
        C.comparison_rows([baseline], [candidate])


def test_empty_or_failed_matrix_still_returns_failed_receipt(tmp_path):
    import json
    prior = tmp_path / "prior.json"
    prior.write_text(json.dumps({"files": {}}))
    result = C.compare(tmp_path, prior)
    assert result["status"] == "fail" and not result["hard_gates_pass"]
    assert result["counts"]["groups"] == 0
    assert result["baseline"]["errors"] and result["candidate"]["errors"]
