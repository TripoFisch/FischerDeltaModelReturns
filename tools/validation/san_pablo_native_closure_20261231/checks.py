"""Small deterministic checks for the research-only closed-transport study."""
import unittest

import numpy as np

from fdmr_runner.native.mesh import Mesh

from audit import Limits
from closure import Patch
from radar_proxy import quadrature
from score_radar import ARMS, compare
from shear import Shear
from support import locate


def sample():
    mesh = Mesh.from_geometry(dict(x=[0, 100, 100, 0, 50], y=[0, 0, 100, 100, 50],
                                   depth_m=[2., 2., 2., 2., 2.],
                                   triangles=[[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]]))
    return Patch(mesh, np.arange(4))


class Physical(unittest.TestCase):
    def test_rotation(self):
        p = sample()
        psi = np.array([0., 0., 0., 0., 10.])
        flux, q = p.recover(psi)
        np.testing.assert_allclose(q, [[.2, 0.], [0., .2], [-.2, 0.], [0., -.2]], atol=1e-12)
        np.testing.assert_allclose(p.B @ flux, 0., atol=1e-12)
        np.testing.assert_allclose(p.p1(q, p.rest), psi, atol=1e-12)
        np.testing.assert_allclose(p.reconstruct(flux), q, atol=1e-12)
        np.testing.assert_allclose(p.pressure(flux, p.bed), flux, atol=1e-12)
        np.testing.assert_allclose(p.B @ p.pressure(np.arange(4.), p.bed), 0., atol=1e-12)
        psi[0] += 1.
        with self.assertRaises(ValueError):
            p.recover(psi)

    def test_salinity_budget(self):
        p = sample()
        flux, _ = p.recover(np.array([0., 0., 0., 0., 10.]))
        for direction in (1., -1.):
            leak, excursion, count = p.salt_test(p.area*p.rest, direction*flux, np.arange(4.))
            self.assertLess(leak, 1e-13)
            self.assertLess(excursion, 1e-13)
            self.assertGreater(count, 1)

    def test_limits(self):
        p = sample()
        values = np.column_stack([p.xy/100, p.bed, np.zeros(5)])
        check = Limits(p).assess(values)
        self.assertAlmostEqual(check["gradient_s_inv"], np.sqrt(2.)/100)
        self.assertAlmostEqual(check["speed_ratio"], 1.)
        self.assertEqual(check["jump_ratio"], 0.)
        values[-1, 3] = 10.
        check = Limits(p).assess(values)
        self.assertAlmostEqual(check["inner_jump_m_s"], np.sqrt(2.)*.1)
        self.assertAlmostEqual(check["outer_jump_m_s"], .1)
        self.assertAlmostEqual(check["outer_flux_m3s"], 0.)

    def test_shoals(self):
        p = sample()
        _, q = p.recover(np.array([0., 0., 0., 0., 10.]))
        s = Shear(p)
        flat = dict(s.solve(p.bed, q))
        self.assertAlmostEqual(flat["slope"][-1], 10.)
        self.assertLess(flat["face"][-1], 10.)
        np.testing.assert_allclose(flat["face"], flat["both"])
        bank = p.bed.copy()
        bank[0] = .2
        sloped = dict(s.solve(bank, q))
        self.assertLess(sloped["slope"][-1], 10.)
        self.assertLess(sloped["both"][-1], sloped["slope"][-1])
        bank[0] = .05
        with self.assertRaises(ValueError):
            list(s.solve(bank, q))


class Support(unittest.TestCase):
    def test_exact_sites(self):
        p = sample()
        ij = locate(p.xy[p.tri], np.array([[50., 10.], [50., -2.], [0., 0.]]))
        np.testing.assert_array_equal(ij, [0, -1, -1])
        q = quadrature()
        self.assertEqual(q.shape, (64, 3))
        np.testing.assert_allclose(q.mean(axis=0), np.ones(3)/3)
        np.testing.assert_allclose(q.sum(axis=1), 1.)

    def test_shared_hours(self):
        estimate = {k: dict(area=[3., 4.], point=[0., 1.]) for k in ARMS}
        obs = {t: {"u": 0., "v": 0.} for t in [0, 3600, 7200, 10801]}
        obs[7200]["v"] = None
        surface = dict(position=[1., 2.], hours=[dict(time=t, available=True, forecast=estimate)
                                                for t in range(0, 14400, 3600)])
        report = compare({"saved_at": 0}, surface, obs)
        self.assertEqual(report["paired"], 1)
        for arm in ARMS:
            self.assertEqual(report["vector_rmse_m_s"]["area"][arm], 5.)
            self.assertEqual(report["vector_rmse_m_s"]["point"][arm], 1.)
        self.assertIsNone(compare({"saved_at": 0}, surface, {})["vector_rmse_m_s"])


if __name__ == "__main__":
    unittest.main()
