"""Independent polynomial, moments, conservation, quadrature and extrema checks."""
import numpy as np
import pytest

from tools.validation.coastal_flux_e3.method import interpolate_psi, split_float32
from tools.validation.coastal_flux_e3.test_method import rectangle
from tools.validation.coastal_flux_e4.extrema import stationary_points, triangle_extrema
from tools.validation.coastal_flux_e4.method import Correction, product_moments


def model(depth=None):
    xy, tri, join, sea = rectangle()
    return Correction(xy, tri, np.full(len(xy), 3.) if depth is None else depth(xy), join, sea)


def moments(m, psi):
    a, b = m.edges.T
    signs = np.array([m.signs[k][0] for k in m.join])
    zero = psi[b] - psi[a]
    first = -4 / 3 * (psi[m.n:] - (psi[a] + psi[b]) / 2)
    return zero[m.join] * signs, first[m.join] * signs


def test_p2_reproduces_manufactured_polynomial_and_normal_trace():
    m = model()
    xy = np.vstack([m.xy, m.xy[m.edges].mean(axis=1)])
    x, y = xy.T
    psi = 7 + 2*x - 3*y + .4*x*x + .7*x*y - .2*y*y
    q = m.transport_vertices(psi)
    x, y = m.xy[m.tri].transpose(2, 0, 1)
    np.testing.assert_allclose(q, np.stack([-3 + .7*x - .4*y, -2 - .8*x - .7*y], axis=-1), atol=3e-14)
    gq = np.einsum("tiv,tij->tvj", q, m.gradient)
    np.testing.assert_allclose(np.trace(gq, axis1=1, axis2=2), 0, atol=3e-14)
    for k, owners in enumerate(m.owners):
        a, b = m.edges[k]
        n = np.array([m.xy[b, 1] - m.xy[a, 1], m.xy[a, 0] - m.xy[b, 0]])
        for owner in owners:
            local = [int(np.flatnonzero(m.tri[owner] == v)[0]) for v in (a, b)]
            endpoint_flux = q[owner, local] @ n
            assert endpoint_flux.mean() == pytest.approx(psi[b] - psi[a], abs=3e-14)
            assert (endpoint_flux[1] - endpoint_flux[0])/6 == pytest.approx(
                -4/3*(psi[m.n+k] - (psi[a]+psi[b])/2), abs=3e-14)


def test_solver_closes_both_moments_cells_shore_and_internal_normals():
    m = model(lambda xy: 1 + .2*xy[:, 0] + .1*xy[:, 1])
    target, first = np.array([-2., 1., -1.]), np.array([.2, -.1, .3])
    psi = m.solve(target, first)
    actual = moments(m, psi)
    np.testing.assert_allclose(actual[0], target, atol=1e-12)
    np.testing.assert_allclose(actual[1], first, atol=1e-12)
    q = m.transport_vertices(psi)
    cell = np.zeros(len(m.tri))
    for k, (a, b) in enumerate(m.edges):
        normal = np.array([m.xy[b, 1] - m.xy[a, 1], m.xy[a, 0] - m.xy[b, 0]])
        traces = []
        for owner, sign in zip(m.owners[k], m.signs[k]):
            local = [int(np.flatnonzero(m.tri[owner] == v)[0]) for v in (a, b)]
            trace = q[owner, local] @ normal
            traces.append(trace)
            cell[owner] += sign * trace.mean()
        if k in m.land:
            np.testing.assert_allclose(traces[0], 0, atol=1e-12)
        if len(traces) == 2:
            np.testing.assert_allclose(traces[0], traces[1], atol=1e-12)
    np.testing.assert_allclose(cell, 0, atol=1e-12)
    np.testing.assert_array_equal(m.solve(np.zeros(3), np.zeros(3)), np.zeros(m.dof_n))


def test_uniform_solution_quadrature_spd_and_fixed_quadratic_time_operator():
    m = model()
    psi = m.solve(np.full(3, -2.), np.zeros(3))
    np.testing.assert_allclose(m.transport_vertices(psi), np.broadcast_to([2., 0.], (18, 3, 2)), atol=3e-13)
    np.testing.assert_allclose(m.stiffness.toarray(), m.stiffness.T.toarray(), atol=1e-14)
    reduced = (m.prolongation.T @ m.stiffness @ m.prolongation).toarray()
    assert np.linalg.eigvalsh(reduced).min() > 0
    np.testing.assert_allclose(m.assemble(8).toarray(), m.stiffness.toarray(), atol=2e-14)
    def force(a):
        return np.array([-2+a*a, 1-.2*a, -1+.3*a*a]), np.array([.1+.2*a*a, -.1*a, .3-.1*a*a])
    left, mid, right = [m.solve(*force(a)) for a in (0, .5, 1)]
    packed = [sum(x.astype(float) for x in split_float32(p)) for p in (left, right, mid-(left+right)/2)]
    for a in (.1, .25, .5, .75, .9):
        value = interpolate_psi(*packed, a)
        np.testing.assert_allclose(value, m.solve(*force(a)), atol=3e-13)
        actual = moments(m, value)
        for x, y in zip(actual, force(a)):
            np.testing.assert_allclose(x, y, atol=3e-13)


def test_exact_product_moments_orientation_and_boundary_cycle_rejection():
    m = model()
    h = 2 + m.xy[:, 1]
    u = np.c_[1 + 2*m.xy[:, 1], np.zeros(m.n)]
    # F(y)=-(2+5y+2y^2), y=0..1: M0=-31/6, M1=-7/6.
    zero, first = product_moments(m.xy, np.array([[0, 4]]), np.array([[-1., 0.]]), h, u)
    assert zero[0] == pytest.approx(-31/6)
    assert first[0] == pytest.approx(-7/6)
    z2, f2 = product_moments(m.xy, np.array([[4, 0]]), np.array([[-1., 0.]]), h, u)
    np.testing.assert_allclose(z2, zero)
    np.testing.assert_allclose(f2, -first)
    xy, tri, join, sea = rectangle()
    n = len(xy)
    both = Correction(np.vstack([xy, xy+[10, 0]]), np.vstack([tri, tri+n]), np.full(2*n, 3.),
                      np.vstack([join, join+n]), sea)
    with pytest.raises(ValueError, match="boundary cycle"):
        both.solve(np.ones(6), np.zeros(6))


def test_continuous_extrema_include_interior_edge_maximum_and_constant_depth():
    m = model()
    h = 1 + m.xy[m.tri, 0]
    u = np.stack([m.xy[m.tri, 0]-3, np.zeros_like(h)], axis=-1)
    q = np.broadcast_to([2., 0.], u.shape).copy()
    speed, gradient = triangle_extrema(h, u, q, m.gradient)
    # On x in[0,1], -3+x+2/(1+x) has largest magnitude at sqrt(2)-1.
    assert speed[0] == pytest.approx(4 - 2*np.sqrt(2), abs=1e-12)
    assert gradient[0] == pytest.approx(1., abs=1e-12)
    flat = np.full_like(h, 3.)
    sp, gr = triangle_extrema(flat, u, q, m.gradient)
    np.testing.assert_allclose(sp, np.linalg.norm(u+q/3, axis=-1).max(axis=1), atol=1e-12)
    np.testing.assert_allclose(gr, 1, atol=1e-12)
    roots = stationary_points(np.array([[.25, -1., 1.], [0., 0., 0.], [-1., 1., 0.]]))
    assert np.min(abs(roots[0]-.5)) < 1e-7
    assert np.isfinite(roots).all()


def test_analytic_extrema_dominate_dense_independent_triangle_samples():
    rng = np.random.default_rng(34)
    m = model()
    h = rng.uniform(.2, 20., size=(len(m.tri), 3))
    u, q = rng.normal(size=(2, len(m.tri), 3, 2))
    speed, gradient = triangle_extrema(h, u, q, m.gradient)
    a, b = np.meshgrid(np.linspace(0, 1, 101), np.linspace(0, 1, 101))
    keep = a+b <= 1
    bary = np.c_[1-a[keep]-b[keep], a[keep], b[keep]]
    hh = h @ bary.T
    uu, qq = [np.einsum("tiv,pi->tpv", x, bary) for x in (u, q)]
    dense_speed = np.linalg.norm(uu+qq/hh[..., None], axis=-1).max(axis=1)
    gu, gq = [np.einsum("tiv,tij->tvj", x, m.gradient) for x in (u, q)]
    gh = np.einsum("ti,tij->tj", h, m.gradient)
    grad = gu[:, None]+gq[:, None]/hh[..., None, None]-qq[..., :, None]*gh[:, None, None, :]/hh[..., None, None]**2
    dense_gradient = np.linalg.norm(grad, axis=(2, 3)).max(axis=1)
    assert np.all(speed >= dense_speed-1e-10)
    assert np.all(gradient >= dense_gradient-1e-10)
    np.testing.assert_allclose(speed, dense_speed, rtol=2e-3, atol=1e-9)
    np.testing.assert_allclose(gradient, dense_gradient, rtol=2e-3, atol=1e-9)


def test_probe_ledger_and_actual_point_operator_on_uniform_manufactured_flow():
    import json
    from pathlib import Path
    from types import SimpleNamespace
    from tools.validation.coastal_flux_e4.probe import diagnostics

    m = model()
    a, b = m.edges.T
    inputs = SimpleNamespace(model=m, normals=np.c_[m.xy[b, 1]-m.xy[a, 1], m.xy[a, 0]-m.xy[b, 0]],
        edge_owner=np.array([x[0] for x in m.owners]), edge_sign=np.array([x[0] for x in m.signs]),
        edge_local=np.array([[int(np.flatnonzero(m.tri[o[0]] == v)[0]) for v in edge] for o, edge in zip(m.owners, m.edges)]),
        other_owner=np.array([m.owners[k][1] for k in m.interior]),
        other_local=np.array([[int(np.flatnonzero(m.tri[m.owners[k][1]] == v)[0]) for v in m.edges[k]] for k in m.interior]),
        bay_edges=m.edges[m.open], bay_trace_edges=m.edges[m.open], coast_sign=np.full(3, -1),
        plan=json.loads((Path(__file__).parent/"plan.json").read_text()),
        forcing_moments=lambda _: (np.full(3, -.6), np.zeros(3)))
    h = np.full(m.n, 3.)
    u = np.c_[.25+.01*m.xy[:, 0], np.zeros(m.n)]
    bu = np.c_[.45+.01*(m.xy[:, 0]-3), np.zeros(m.n)]
    psi = m.solve(*inputs.forcing_moments(None))
    result = diagnostics(inputs, (h, u, h, bu), psi)
    assert all(result["gates"].values())
    assert result["join_first_moment_residual_m3_s"]["max_abs"] < 1e-12
    assert result["cell_added_divergence_volume_m3_s"]["max_abs"] < 1e-12
    assert result["spatial_trace"]["E4"]["difference_m2_s"]["max_abs"] < 1e-12
    assert result["analytic_max_speed_m_s"] == pytest.approx(.48)
