"""Keep raw-replacement caps tied to the unchanged original control."""
import json

import numpy as np

from tools.validation.coastal_flux_e4.test_method import moments
from tools.validation.coastal_join_constraints.method import Constrained
from tools.validation.coastal_join_constraints.probe import write
from tools.validation.coastal_join_constraints.raw_audit import RawCartesianAudit
from tools.validation.coastal_join_constraints.raw_method import (
    RawConstrained,
    ReferenceFields,
)
from tools.validation.coastal_join_constraints.test_method import setup


def test_original_control_limits_survive_raw_replacement():
    m, _, (h, u) = setup()
    raw = ReferenceFields((h, 3*u), u)
    np.testing.assert_array_equal(RawConstrained.limits(raw, m), Constrained.limits((h, u), m))
    assert not np.array_equal(RawConstrained.limits(raw, m), Constrained.limits(raw, m))


def test_independent_raw_audit_uses_control_caps_and_reports_raw_ratios():
    m, c, (h, u) = setup()
    psi = np.zeros(m.dof_n)
    fields = ReferenceFields((h, 3*u), u)
    c.inputs.forcing_moments = lambda _: moments(m, psi)
    result = RawCartesianAudit(c.inputs).evaluate(psi, fields)
    np.testing.assert_allclose(result['speed_ratio'], 3.)
    np.testing.assert_allclose(result['gradient_ratio'], 3.)
    np.testing.assert_allclose(result['raw_reference_ratios']['speed_ratio'], 1.)
    np.testing.assert_allclose(result['raw_reference_ratios']['gradient_ratio'], 1.)
    assert not result['all_original_gates_pass']


def test_nonfinite_solver_diagnostic_retains_explicit_failure_value(tmp_path):
    path = tmp_path/'result.json'
    write(path, {'success': np.bool_(False), 'status': 'PrimalInfeasible', 'objective': float('nan')})
    assert json.loads(path.read_text()) == {'success': False, 'status': 'PrimalInfeasible',
        'objective': {'nonfinite_solver_diagnostic': 'nan'}}
