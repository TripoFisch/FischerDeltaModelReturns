"""Frozen timing evidence refuses omitted and too-short samples."""
import importlib.util
import json
from pathlib import Path
import shutil

import pytest

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("runtime_audit", HERE / "audit_runtime.py")
A = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(A)


def test_frozen_timing_evidence_passes():
    result = A.audit(HERE / "evidence/runtime-a")
    assert result["samples"] == 54
    assert result["minimum_wall_seconds"] > 1


@pytest.mark.parametrize("tamper", ["missing", "short", "state", "nonfinite"])
def test_timing_support_duration_and_default_identity_are_required(tmp_path, tamper):
    for name in ("results.json", "plan.json", "runtime_benchmark.py"):
        shutil.copyfile(HERE / "evidence/runtime-a" / name, tmp_path / name)
    path = tmp_path / "results.json"
    data = json.loads(path.read_text())
    if tamper == "missing":
        data["samples"].pop()
    elif tamper == "short":
        data["samples"][0]["wall_seconds"] = .1
    elif tamper == "state":
        data["samples"][0]["final_state_sha256"] = "changed"
    else:
        data["samples"][0]["cpu_seconds"] = float("nan")
    path.write_text(json.dumps(data))
    with pytest.raises(AssertionError):
        A.audit(tmp_path)
