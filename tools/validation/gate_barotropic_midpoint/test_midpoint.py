"""Small analytic and refusal contracts, distinct from the frozen case outcomes."""
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from audit import audit_case, audit_oscillator, exact_state
from midpoint import Graph
from run import execute


class MidpointContracts(unittest.TestCase):
    def graph(self):
        return Graph(np.array([2., 3.]), np.array([4.]), np.array([5.]), np.array([[0, 1]]), np.array([40., 40.]))

    def test_closed_two_owner_analytic(self):
        graph = self.graph()
        eta, velocity = np.array([.001, -.001]), np.array([.002])
        before = .5*(9.81*np.sum(graph.storage*eta**2)+np.sum(graph.area*graph.distance*velocity**2))
        new, u, amount, residual = graph.midpoint(eta, velocity, 1.9)
        after = .5*(9.81*np.sum(graph.storage*new**2)+np.sum(graph.area*graph.distance*u**2))
        self.assertAlmostEqual(before, after, places=15)
        np.testing.assert_allclose(graph.storage*(new-eta), [-amount[0], amount[0]], atol=1e-15)
        self.assertLess(residual, 1e-14)

    def test_one_prescribed_port_source_work(self):
        graph = Graph(np.array([7.]), np.array([3.]), np.array([2.]), np.array([[1, 0]]), np.array([40.]), 1)
        old, velocity, head, source, h = .001, .002, .003, .0004, 5.
        denominator = 7 + h*h*9.81/4*3/2
        rhs = 7*old+h/2*(3*velocity+source)+h*h*9.81/4*3/2*head
        middle = rhs/denominator
        new, u, amount, _ = graph.midpoint([old], [velocity], h, [head], [source])
        self.assertAlmostEqual(new[0], 2*middle-old, places=16)
        work = h*9.81*(velocity+u[0])/2*3*head+h*9.81*middle*source
        change = .5*9.81*7*(new[0]**2-old**2)+.5*3*2*(u[0]**2-velocity**2)
        self.assertAlmostEqual(change, work, places=14)
        self.assertAlmostEqual(7*(new[0]-old), amount[0]+h*source, places=14)

    def test_invalid_inputs_leave_state_exact(self):
        graph = self.graph()
        eta, velocity = np.array([0., 0.]), np.array([0.])
        for h in (0., -1., np.nan, np.inf):
            with self.subTest(h=h), self.assertRaises(ValueError):
                graph.midpoint(eta, velocity, h)
            np.testing.assert_array_equal(eta, [0., 0.])
            np.testing.assert_array_equal(velocity, [0.])
        with self.assertRaises(ValueError):
            graph.midpoint(eta, velocity, 1., source=[np.nan, 0.])
        with self.assertRaises(ValueError):
            graph.midpoint(eta, velocity, 1., source=[1.])

    def test_dry_candidate_refuses_without_clipping(self):
        graph = self.graph()
        eta, velocity = np.array([0., 0.]), np.array([0.])
        with self.assertRaises(ValueError):
            graph.midpoint(eta, velocity, .001, source=[-1e8, -1e8])
        np.testing.assert_array_equal(eta, [0., 0.])
        np.testing.assert_array_equal(velocity, [0.])

    def test_bad_geometry(self):
        for area, edge in (([0.], [[0, 1]]), ([np.nan], [[0, 1]]), ([4.], [[0, 0]]), ([4.], [[0., 1.]]), ([4.], [[0, 2]])):
            with self.subTest(area=area, edge=edge), self.assertRaises(ValueError):
                Graph(np.array([2., 3.]), np.array(area), np.array([5.]), np.array(edge), np.array([40., 40.]))

    def test_independent_exact_null_mode(self):
        eta, velocity = exact_state(np.array([2., 3.]), np.array([4.]), np.array([5.]), np.array([[-1., 1.]]),
                                    9.81, np.array([.001, .001]), np.array([0.]), 117.)
        np.testing.assert_allclose(eta, [.001, .001], atol=1e-15)
        np.testing.assert_allclose(velocity, [0.], atol=1e-15)

    def test_auditor_rejects_nonfinite_and_reports_mass_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            execute('small', self.graph(), np.array([.001, -.001]), np.array([.002]), np.array([.5, .7]), 'midpoint', root)
            folder = root/'small'
            report = audit_case(folder)
            self.assertTrue(all(report['checks'].values()))
            json.dumps(report, allow_nan=False)
            with np.load(folder/'witness.npz') as file:
                raw = {k: file[k] for k in file.files}
            raw['face_amount_m3'][0, 0] += 1
            np.savez_compressed(folder/'witness.npz', **raw)
            self.assertFalse(audit_case(folder)['checks']['water'])
            raw['eta_m'][1, 0] = np.nan
            np.savez_compressed(folder/'witness.npz', **raw)
            with self.assertRaises(ValueError):
                audit_case(folder)

    def test_auditor_rejects_false_completion(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            execute('small', self.graph(), np.array([.001, -.001]), np.array([.002]), np.array([.5]), 'midpoint', root)
            path = root/'small/declaration.json'
            dec = json.loads(path.read_text()); dec['duration_s'] = 1.
            path.write_text(json.dumps(dec))
            with self.assertRaises(ValueError):
                audit_case(root/'small')

    def test_oscillator_damping_cannot_hide_behind_initial_norm(self):
        damped = np.column_stack((np.exp(-np.arange(201)*.01), np.zeros(201)))
        result = audit_oscillator({'step_s': np.array([1., 1.9]*100), 'midpoint': damped, 'kick_drift': damped})
        self.assertEqual(result['midpoint']['max_norm2'], 1.)
        self.assertGreater(result['midpoint']['max_abs_norm2_error'], .9)
        self.assertFalse(result['midpoint']['pass'])
        json.dumps(result, allow_nan=False)


if __name__ == '__main__':
    unittest.main()
