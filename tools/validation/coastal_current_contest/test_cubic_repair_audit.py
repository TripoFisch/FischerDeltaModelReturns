import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy import sparse

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
SPEC = importlib.util.spec_from_file_location(
    "repair_independent", HERE / "audit_cubic_repair.py"
)
AUDIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)
PUBLIC_SPEC = importlib.util.spec_from_file_location(
    "repair_public", HERE / "audit_cubic_compact_candidate.py"
)
PUBLIC = importlib.util.module_from_spec(PUBLIC_SPEC)
PUBLIC_SPEC.loader.exec_module(PUBLIC)


def test_analytic_boundary_optimum_and_independent_certificate_failures():
    # min .5*x² - 2*x subject to |x|<=1: x=1, objective=-1.5,
    # SOC slack (1,1), dual (1,-1), and one exact active boundary.
    p, q = sparse.eye(1, format="csc"), np.array([-2.0])
    a, b = sparse.csc_matrix([[0.0], [-1.0]]), np.array([1.0, 0.0])
    dims = np.array([2])
    correct = (np.array([1.0]), np.array([1.0, 1.0]), np.array([1.0, -1.0]))
    value = AUDIT.original_certificate(p, q, a, b, dims, *correct)
    assert value["pass"] and value["primal_objective"] == -1.5
    assert value["gap_abs"] == 0 and value["dual_residual"] == 0
    # A solver-returned status cannot hide infeasibility, invalid dual,
    # missing stationarity, or an inconsistent internal slack vector.
    for x, s, z in [
        (np.array([1.01]), np.array([1.0, 1.01]), correct[2]),
        (correct[0], correct[1], np.array([-1.0, 1.0])),
        (correct[0], correct[1], np.zeros(2)),
        (correct[0], np.array([-1.0, -1.0]), correct[2]),
    ]:
        assert not AUDIT.original_certificate(p, q, a, b, dims, x, s, z)["pass"]


def test_public_reader_binds_exact_relocated_inventory(tmp_path):
    original = tmp_path / "original"
    copied = tmp_path / "copy"
    original.mkdir()
    copied.mkdir()
    path = original / "coefficients-000.npz"
    path.write_bytes(b"exact audited payload")
    reference = {
        "coefficients": {
            str(path): PUBLIC.REVIEW.sha(path),
            str(
                original / "tasks/hour-000/solution.npz"
            ): "task hash belongs to initial audit only",
        }
    }
    copy = copied / path.name
    copy.write_bytes(path.read_bytes())
    assert PUBLIC.verified_parts(copied, reference) == [copy]
    # Original remains intact; replacing the relocated consumed bytes must fail.
    copy.write_bytes(b"substituted payload")
    with pytest.raises(ValueError, match="bytes differ"):
        PUBLIC.verified_parts(copied, reference)
    copy.write_bytes(path.read_bytes())
    extra = copied / "coefficients-001.npz"
    extra.write_bytes(path.read_bytes())
    with pytest.raises(ValueError, match="inventory"):
        PUBLIC.verified_parts(copied, reference)
    copy.unlink()
    with pytest.raises(ValueError, match="inventory"):
        PUBLIC.verified_parts(copied, reference)
