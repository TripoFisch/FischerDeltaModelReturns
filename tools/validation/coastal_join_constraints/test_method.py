"""Manufactured operator, conservative family, conic and temporal checks."""
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np

from tools.validation.coastal_flux_e3.method import interpolate_psi
from tools.validation.coastal_flux_e4.extrema import triangle_extrema
from tools.validation.coastal_flux_e4.test_method import model, moments
from tools.validation.coastal_join_constraints.audit import CartesianAudit
from tools.validation.coastal_join_constraints.method import (
    Constrained,
    extrema_locations,
    point_operator,
)


def setup():
    m = model(lambda xy: 3+.1*xy[:, 0]+.2*xy[:, 1])
    i = SimpleNamespace(model=m)
    i.edge_owner = np.array([owners[0] for owners in m.owners])
    i.edge_local = np.array([[int(np.flatnonzero(m.tri[owners[0]] == v)[0]) for v in edge] for owners, edge in zip(m.owners, m.edges)])
    i.other_owner = np.array([m.owners[k][1] for k in m.interior])
    i.other_local = np.array([[int(np.flatnonzero(m.tri[m.owners[k][1]] == v)[0]) for v in m.edges[k]] for k in m.interior])
    plan = json.loads((Path(__file__).parent/"plan.json").read_text())
    h = m.reference_depth
    u = np.c_[.1+.01*m.xy[:, 0], .01*m.xy[:, 1]]
    return m, Constrained(i, plan), (h, u)


def test_sparse_actual_depth_operators_match_direct_cartesian_values():
    m, _, (h, u) = setup()
    rng = np.random.default_rng(4)
    psi = rng.normal(size=m.dof_n)
    bary = rng.dirichlet([1., 1., 1.], len(m.tri))
    cells = np.arange(len(m.tri))
    a, b = point_operator(m, h, u, cells, bary)
    direct = m.point_velocity(psi, h, u, cells, bary)
    np.testing.assert_allclose((a@psi).reshape(-1, 2)+b, direct, atol=2e-14)
    a, b = point_operator(m, h, u, cells, bary, derivative=True)
    q = m.transport_vertices(psi)
    gradient = np.einsum("tiv,tij->tvj", u[m.tri], m.gradient)
    dq = np.einsum("tiv,tij->tvj", q, m.gradient)
    dh = np.einsum("ti,tij->tj", h[m.tri], m.gradient)
    hh = np.sum(h[m.tri]*bary, axis=1)
    qq = np.sum(q*bary[..., None], axis=1)
    expected = gradient+dq/hh[:, None, None]-qq[:, :, None]*dh[:, None, :]/hh[:, None, None]**2
    np.testing.assert_allclose((a@psi).reshape(-1, 4)+b, expected.reshape(-1, 4), atol=3e-14)


def test_separator_locations_match_old_continuous_extrema_and_direct_values():
    m, _, (h, u) = setup()
    psi = np.random.default_rng(7).normal(size=m.dof_n)
    q = m.transport_vertices(psi)
    actual, bary = extrema_locations(h[m.tri], u[m.tri], q, m.gradient)
    expected = triangle_extrema(h[m.tri], u[m.tri], q, m.gradient)
    for kind in range(2):
        np.testing.assert_allclose(actual[kind], expected[kind], atol=1e-12)
        a, b = point_operator(m, h, u, np.arange(len(m.tri)), bary[kind], derivative=bool(kind))
        np.testing.assert_allclose(np.linalg.norm((a@psi).reshape(b.shape)+b, axis=1), actual[kind], atol=3e-13)


def test_independent_cartesian_audit_matches_continuous_manufactured_fields():
    m, c, fields = setup()
    psi = np.random.default_rng(82).normal(size=m.dof_n)
    c.inputs.forcing_moments = lambda _: moments(m, psi)
    result = CartesianAudit(c.inputs).evaluate(psi, fields)
    speed, gradient = triangle_extrema(fields[0][m.tri], fields[1][m.tri], m.transport_vertices(psi), m.gradient)
    np.testing.assert_allclose(result["max_speed_m_s"], speed.max(), rtol=1e-11)
    np.testing.assert_allclose(result["max_gradient_s_inv"], gradient.max(), rtol=1e-11)


def test_free_conic_variables_preserve_boundary_moments_and_divergence():
    m, c, _ = setup()
    zero, first = np.array([-.1, .2, -.3]), np.array([.02, .01, -.01])
    lift = m.solve(zero, first)
    psi = lift+c.free@np.random.default_rng(1).normal(size=c.count)
    for actual, expected in zip(moments(m, psi), (zero, first)):
        np.testing.assert_allclose(actual, expected, atol=1e-13)
    q = m.transport_vertices(psi)
    np.testing.assert_allclose(np.trace(np.einsum("tiv,tij->tvj", q, m.gradient), axis1=1, axis2=2), 0, atol=1e-13)


def test_zero_mismatch_keeps_exact_zero_correction():
    m, c, fields = setup()
    lift = np.zeros(m.dof_n)
    values, receipt = c.solve([(fields, lift, 1.)], lift)
    assert receipt["success"] and receipt["status"] == "unconstrained_admissible"
    np.testing.assert_array_equal(values, np.zeros(c.count))


def test_forced_feasible_and_impossible_boundary_constraints():
    m, c, fields = setup()
    # First weak, spatially uniform forcing is feasible without optimization.
    lift = m.solve(np.full(3, -.02), np.zeros(3))
    values, receipt = c.solve([(fields, lift, 1.)], lift)
    assert receipt["success"]
    for actual, expected in zip(moments(m, lift+c.free@values), (np.full(3, -.02), np.zeros(3))):
        np.testing.assert_allclose(actual, expected, atol=1e-13)
    # Each constrained edge's mandatory average speed is now far above cap.
    lift = m.solve(np.full(3, -100.), np.zeros(3))
    _, receipt = c.solve([(fields, lift, 1.)], lift)
    assert not receipt["success"] and receipt["status"] == "PrimalInfeasible"


def test_active_cone_solve_recovers_a_feasible_conservative_carrier():
    m, c, fields = setup()
    expected = m.solve(np.full(3, -.02), np.zeros(3))
    # A deliberately poor, still conservative lift exercises a successful
    # nontrivial cone solve; its known energy minimizer is feasible.
    lift = expected+c.free@np.random.default_rng(17).normal(size=c.count)
    value, receipt = c.solve([(fields, lift, 1.)], lift)
    assert receipt["success"] and receipt["status"] == "solved"
    candidate = lift+c.free@value
    assert max(receipt["continuous_bound_fractions"][0]) < 1
    np.testing.assert_allclose(candidate, expected, atol=1e-6)


def test_fractional_bubble_keeps_exact_quadratic_boundary_moments():
    m, c, fields = setup()
    def targets(a):
        return np.full(3, -.01-.005*a*a), np.zeros(3)
    left, right = [m.solve(*targets(a)) for a in (0., 1.)]
    middle = m.solve(*targets(.5))
    bubble = middle-.5*(left+right)
    states = [(fields, interpolate_psi(left, right, bubble, a), 4*a*(1-a)) for a in (.25, .5, .75)]
    value, receipt = c.solve(states, middle)
    assert receipt["success"]
    bubble += c.free@value
    for a in (.25, .5, .75):
        for actual, expected in zip(moments(m, interpolate_psi(left, right, bubble, a)), targets(a)):
            np.testing.assert_allclose(actual, expected, atol=1e-13)
