import numpy as np

from tools.validation.coastal_flux_e3.method import interpolate_psi
from tools.validation.coastal_flux_e3.test_method import rectangle
from tools.validation.coastal_flux_e4.method import Correction as EnergyCorrection
from tools.validation.coastal_join_followup.global_method import Correction


def test_uniform_transport_and_zero_mismatch_are_preserved():
    xy, tri, join, opened = rectangle()
    model = Correction(xy, tri, np.ones(len(xy))*3, join, opened)
    zero = model.solve(np.zeros(len(join)), np.zeros(len(join)))
    np.testing.assert_array_equal(zero, 0)
    psi = model.solve(np.full(len(join), -2.), np.zeros(len(join)))
    np.testing.assert_allclose(model.transport_vertices(psi), np.tile([2., 0.], (len(tri), 3, 1)), atol=1e-12)


def test_constant_depth_tangent_velocity_has_zero_added_penalty():
    xy, tri, join, opened = rectangle()
    h = 2+xy[:, 0]
    energy = EnergyCorrection(xy, tri, h, join, opened)
    model = Correction(xy, tri, h, join, opened)
    points = np.vstack([xy, xy[model.edges].mean(axis=1)])
    # psi=-(2x+x²/2), q=(0,2+x), q/H=(0,1): no gradient penalty.
    psi = -(2*points[:, 0]+.5*points[:, 0]**2)
    penalty = model.stiffness-energy.stiffness
    assert abs(psi@penalty@psi) < 1e-10
    eigenvalues = np.linalg.eigvalsh(penalty.toarray())
    assert eigenvalues.min() > -1e-11
    rng = np.random.default_rng(20261205)
    noisy = rng.normal(size=len(psi))
    assert noisy@penalty@noisy > 0


def test_quadrature_and_quadratic_time_remain_consistent():
    xy, tri, join, opened = rectangle()
    model = Correction(xy, tri, 2+xy[:, 0], join, opened)
    assert np.linalg.norm((model.assemble(8)-model.stiffness).toarray())/np.linalg.norm(model.stiffness.toarray()) < 1e-9
    def solve(t):
        return model.solve(np.full(len(join), -2+t+t*t), np.full(len(join), .1*t-.2*t*t))
    left, middle, right = [solve(t) for t in (0., .5, 1.)]
    bubble = middle-.5*(left+right)
    for fraction in (.25, .75):
        np.testing.assert_allclose(interpolate_psi(left, right, bubble, fraction), solve(fraction), atol=1e-11)
