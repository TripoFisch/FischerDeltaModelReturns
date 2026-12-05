"""Analytic conservation, temporal compatibility and real point-carrier tests."""
import numpy as np
import pytest

from tools.validation.coastal_flux_e3.method import Correction, exact_product_flux, interpolate_field, interpolate_psi, split_float32


def rectangle(n=4):
    x, y = np.meshgrid(np.arange(n, dtype=float), np.arange(n, dtype=float))
    tri = []
    for j in range(n - 1):
        for i in range(n - 1):
            a = n * j + i
            tri.extend([[a, a + 1, a + n + 1], [a, a + n + 1, a + n]])
    xy = np.c_[x.ravel(), y.ravel()]
    join = np.array([[n * j, n * (j + 1)] for j in range(n - 1)])
    sea = join + n - 1
    return xy, np.array(tri), join, sea


def test_uniform_transport_and_zero_correction_preserve_analytic_particle_field():
    xy, tri, join, sea = rectangle()
    model = Correction(xy, tri, np.full(len(xy), 3.), join, sea)
    psi = model.solve(np.full(len(join), -2.))
    np.testing.assert_allclose(model.transport(psi), np.tile([2., 0.], (len(tri), 1)), atol=1e-13)
    # Variable actual H: carrying q/H directly remains conservative; averaging
    # these velocities to nodes would generally destroy that identity.
    depth = 1 + xy[:, 0]
    cells = np.arange(len(tri))
    bary = np.tile([.2, .3, .5], (len(tri), 1))
    velocity = np.zeros_like(xy)
    actual = model.point_velocity(psi, depth, velocity, cells, bary)
    np.testing.assert_allclose(actual[:, 0], 2 / (depth[tri] * bary).sum(axis=1), atol=1e-13)
    np.testing.assert_allclose(actual[:, 1], 0., atol=1e-13)
    zero = model.solve(np.zeros(len(join)))
    np.testing.assert_array_equal(zero, np.zeros(len(xy)))
    velocity = np.c_[.2 + .1 * xy[:, 0], -.1 * xy[:, 1]]
    np.testing.assert_array_equal(model.point_velocity(zero, depth, velocity, cells, bary),
                                  (velocity[tri] * bary[..., None]).sum(axis=1))


def test_edge_fluxes_close_each_cell_and_internal_normals_with_free_outer_balance():
    xy, tri, join, sea = rectangle()
    model = Correction(xy, tri, np.full(len(xy), 3.), join, sea)
    target = np.array([-2., 1., -1.])
    psi = model.solve(target)
    q = model.transport(psi)
    a, b = model.edges.T
    normal = np.c_[xy[b, 1] - xy[a, 1], xy[a, 0] - xy[b, 0]]
    exact = psi[b] - psi[a]
    cells = np.zeros(len(tri))
    for i, owners in enumerate(model.owners):
        for cell, sign in zip(owners, model.signs[i]):
            actual = sign * np.dot(q[cell], normal[i])
            assert actual == pytest.approx(sign * exact[i], abs=1e-12)
            cells[cell] += actual
    np.testing.assert_allclose(cells, 0., atol=1e-12)
    signs = np.array([model.signs[k][0] for k in model.join])
    np.testing.assert_allclose(exact[model.join] * signs, target, atol=1e-12)
    np.testing.assert_allclose(exact[model.land], 0., atol=1e-12)
    sea_out = sum(exact[k] * model.signs[k][0] for k in model.open)
    assert sea_out == pytest.approx(-target.sum(), abs=1e-12)
    # The energy is minimized within the exact-constraint affine space.
    changed = psi.copy()
    changed[5] += .7  # interior vertex, no boundary constraint changes
    assert changed @ model.stiffness @ changed > psi @ model.stiffness @ psi


def test_time_bubble_retains_quadratic_transport_at_every_fraction_after_serialization():
    xy, tri, join, sea = rectangle()
    model = Correction(xy, tri, np.full(len(xy), 3.), join, sea)
    def forcing(a):
        return -((2 + .3 * a) * (1 + .2 * a) - (1.5 - .1 * a) * (.4 + .1 * a))
    left = model.solve(np.full(len(join), forcing(0)))
    right = model.solve(np.full(len(join), forcing(1)))
    bubble = model.solve(np.full(len(join), forcing(.5))) - (left + right) / 2
    packed = [sum((part.astype(float) for part in split_float32(p))) for p in (left, right, bubble)]
    for a in (0., .1, .25, .5, .75, 1.):
        q = model.transport(interpolate_psi(*packed, a))
        np.testing.assert_allclose(q[:, 0], -forcing(a), rtol=0, atol=2e-14)
        np.testing.assert_allclose(q[:, 1], 0., rtol=0, atol=2e-14)
    assert abs(forcing(.5) - (forcing(0) + forcing(1)) / 2) > .001


def test_native_field_interpolation_widens_both_float32_endpoints_before_arithmetic():
    left = np.array([.12345679, -.7777778], np.float32)
    right = np.array([.9876543, 1234.567], np.float32)
    for fraction in (.25, .5, .75):
        expected = np.array([(1 - fraction) * float(a) + fraction * float(b) for a, b in zip(left, right)])
        actual = interpolate_field(left, right, fraction)
        assert actual.dtype == np.float64
        np.testing.assert_array_equal(actual, expected)
    # The former NumPy2 expression rounds the right product before the sum.
    previous = .25 * left.astype(float) + .75 * right
    assert not np.array_equal(previous, interpolate_field(left, right, .75))


def test_exact_product_flux_and_winding_are_independent_of_node_order():
    xy, tri, join, sea = rectangle()
    first = Correction(xy, tri, np.full(len(xy), 3.), join, sea)
    second = Correction(xy, tri[:, ::-1], np.full(len(xy), 3.), join[:, ::-1], sea[:, ::-1])
    target = np.array([-2., 1., -1.])
    np.testing.assert_allclose(first.transport(first.solve(target)), second.transport(second.solve(target)), atol=1e-12)
    # Along x=0,y=0..1: H=2+y,u=1+2y, integral=31/6; left normal is negative x.
    h = 2 + xy[:, 1]
    uv = np.c_[1 + 2 * xy[:, 1], np.zeros(len(xy))]
    actual = exact_product_flux(xy, np.array([[0, 4]]), [-1], h, uv)
    assert actual[0] == pytest.approx(-31 / 6)


def test_unsupported_closed_cycle_and_dry_fields_are_rejected():
    xy, tri, _, _ = rectangle()
    # A second disconnected square has no open drain and a nonzero imposed
    # join flux. Its fully constrained boundary cycle cannot carry that flux.
    xy2, tri2, join2, sea2 = rectangle()
    n = len(xy)
    both = np.vstack([xy, xy2 + [10., 0.]])
    triangles = np.vstack([tri, tri2 + n])
    join = np.vstack([join2, join2 + n])
    model = Correction(both, triangles, np.full(len(both), 3.), join, sea2)
    with pytest.raises(ValueError, match="boundary cycle"):
        model.solve(np.ones(len(join)))
    normal = Correction(xy, tri, np.full(n, 3.), join2, sea2)
    with pytest.raises(ValueError, match="H must be finite"):
        normal.point_velocity(np.zeros(n), np.zeros(n), np.zeros((n, 2)), [0], [[1., 0., 0.]])


def test_development_diagnostics_use_real_point_and_spatial_trace_operators():
    import json
    from pathlib import Path
    from types import SimpleNamespace

    from tools.validation.coastal_flux_e3.probe import diagnostics

    xy, tri, join, sea = rectangle()
    model = Correction(xy, tri, np.full(len(xy), 3.), join, sea)
    h = np.full(len(xy), 3.)
    u = np.tile([.25, 0.], (len(xy), 1))
    bu = np.tile([.5, 0.], (len(xy), 1))
    inputs = SimpleNamespace(model=model, bay_xy=xy - [3., 0.], bay_edges=sea, bay_trace_edges=sea,
                             plan=json.loads((Path(__file__).parent / "plan.json").read_text()),
                             coast_sign=np.full(len(join), -1), forcing=lambda _: np.full(len(join), -.75))
    psi = model.solve(inputs.forcing(None))
    result = diagnostics(inputs, (h, u, h, bu), psi)
    assert result["join_flux_residual_m3_s"]["max_abs"] < 1e-12
    assert result["spatial_trace"]["E3"]["difference_m2_s"]["max_abs"] < 1e-12
    assert result["spatial_trace"]["control"]["difference_m2_s"]["max_abs"] == pytest.approx(.75)
    assert result["sampled_max_speed_m_s"] == pytest.approx(.5)
    assert result["max_tangent_jump_m_s"] < 1e-12
    weak = u * .04
    inputs.forcing = lambda _: np.full(len(join), -1.47)
    result = diagnostics(inputs, (h, weak, h, bu), model.solve(inputs.forcing(None)))
    control, changed = (result["spatial_trace"][key] for key in ("control", "E3"))
    assert control["strong_points"] == changed["strong_points"] == 15
    assert control["branch_weak_points_on_bay_strong_mask"] == 15
    assert changed["branch_weak_points_on_bay_strong_mask"] == 0
