"""Analytic accuracy and rejected-trial ledger contracts before matrix outcomes."""
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np

from audit import audit_case
from controlled import integrate
from reference import exact


DEC = {'storage_m2': [2., 3.], 'area_m2': [4.], 'distance_m': [5.], 'edges': [[0, 1]],
       'depth_m': [40., 40.], 'external_nodes': 0, 'gravity': 9.81, 'forcing': 'zero', 'duration_s': 1.}
INITIAL = (np.array([.001, -.001]), np.array([.002]))


class AccuracyContracts(unittest.TestCase):
    def test_rejected_trials_book_nothing(self):
        raw, report = integrate(DEC, INITIAL, np.array([0., 1.]), 'adaptive', budget=1e-14, max_trials=2)
        self.assertEqual(report['failure'], 'trial cap')
        self.assertEqual(report['solves'], 6)
        np.testing.assert_array_equal(raw['last_eta_m'], INITIAL[0])
        np.testing.assert_array_equal(raw['last_velocity_ms'], INITIAL[1])
        self.assertTrue(np.all(raw['last_face_amount_m3'] == 0))
        self.assertTrue(np.all(raw['last_source_amount_m3'] == 0))
        self.assertEqual(raw['last_work'], 0)
        self.assertTrue(np.all(raw['trials'][:, 4] == 0))

    def test_accepted_state_is_two_half_steps_and_has_accuracy(self):
        raw, report = integrate(DEC, INITIAL, np.array([0., .3, 1.]), 'adaptive', budget=.01)
        self.assertEqual(report['status'], 'complete')
        self.assertTrue(np.all(raw['trials'][raw['trials'][:, 4] == 1, 5] == 2))
        eta, u = exact(DEC, *INITIAL, raw['time_s'])
        error = np.sqrt(9.81*np.sum((eta-raw['eta_m'])**2*np.array(DEC['storage_m2']), axis=1)+20*np.sum((u-raw['velocity_ms'])**2, axis=1))
        self.assertLess(error.max()/report['fixed_norm_scale'], .025)

    def test_fixed_fractional_endpoints_no_tiny_tail(self):
        raw, report = integrate(DEC, INITIAL, np.array([0., .3, .9, 1.]), 'fixed-0.125')
        self.assertEqual(report['status'], 'complete')
        np.testing.assert_array_equal(raw['time_s'], [0., .3, .9, 1.])
        self.assertGreater(raw['trials'][:, 1].min(), .09)
        self.assertLessEqual(raw['trials'][:, 1].max(), .125*(1+1e-12))

    def test_deadline_and_output_cap_are_explicit(self):
        for options, reason in (({'deadline': 0}, 'overall 11:00 UTC cutoff'), ({'byte_allowance': 0}, 'raw output cap')):
            raw, report = integrate(DEC, INITIAL, np.array([0., 1.]), 'adaptive', **options)
            self.assertEqual(report['failure'], reason)
            self.assertEqual(len(raw['trials']), 0)
            np.testing.assert_array_equal(raw['last_eta_m'], INITIAL[0])

    def test_auditor_rejects_rejected_trial_work_and_nonfinite(self):
        raw, report = integrate(DEC, INITIAL, np.array([0., 1.]), 'adaptive', budget=1e-14, max_trials=2)
        report.update(intentional_cap=True, source_ids=['fixture'])
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            (folder/'declaration.json').write_text(json.dumps({'declaration': DEC, 'source_ids': ['fixture'], 'method': 'intentional-cap'}))
            (folder/'results.json').write_text(json.dumps(report))
            np.savez_compressed(folder/'witness.npz', **raw)
            self.assertTrue(all(audit_case(folder)['checks'].values()))
            raw['trials'][0, 8] = 1
            np.savez_compressed(folder/'witness.npz', **raw)
            with self.assertRaises(ValueError):
                audit_case(folder)
            raw['trials'][0, 8] = np.nan
            np.savez_compressed(folder/'witness.npz', **raw)
            with self.assertRaises(ValueError):
                audit_case(folder)

    def test_exact_reference_matches_scalar_two_node_mode(self):
        # Area1/distance1, two equal stores => omega=sqrt(2*g).
        dec = {**DEC, 'storage_m2': [1., 1.], 'area_m2': [1.], 'distance_m': [1.]}
        times = np.array([0., .17, 1.3])
        eta, u = exact(dec, np.array([.001, -.001]), np.array([0.]), times)
        omega = np.sqrt(2*9.81)
        np.testing.assert_allclose(eta[:, 0], .001*np.cos(omega*times), atol=1e-15)
        np.testing.assert_allclose(u[:, 0], .001*omega*np.sin(omega*times), atol=1e-15)

    def test_auditor_checks_retained_substep_summary(self):
        raw, report = integrate(DEC, INITIAL, np.array([0., 1.]), 'fixed-0.125')
        report.update(intentional_cap=False, source_ids=['fixture'])
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            (folder/'declaration.json').write_text(json.dumps({'declaration': DEC, 'source_ids': ['fixture'], 'method': 'fixed-0.125'}))
            (folder/'results.json').write_text(json.dumps(report))
            np.savez_compressed(folder/'witness.npz', **raw)
            self.assertTrue(all(audit_case(folder)['checks'].values()))
            raw['trials'][0, 12] = -1.
            np.savez_compressed(folder/'witness.npz', **raw)
            with self.assertRaises(ValueError):
                audit_case(folder)
            raw['trials'][0, 12] = 40.
            raw['trials'][0, 13] = 1.
            np.savez_compressed(folder/'witness.npz', **raw)
            self.assertFalse(audit_case(folder)['checks']['producer_local_water'])

    def test_forced_reference_initial_derivatives(self):
        dec = {'storage_m2': [62500.]*16, 'area_m2': [20000.]*17,
               'distance_m': [62.5]+[125.]*15+[62.5],
               'edges': [[16, 0]]+[[i, i+1] for i in range(15)]+[[15, 17]],
               'depth_m': [40.]*16, 'external_nodes': 2, 'gravity': 9.81, 'forcing': 'prescribed'}
        t = 1e-4
        eta, u = exact(dec, np.zeros(16), np.zeros(17), np.array([0., t]))
        self.assertAlmostEqual(eta[1, 7]/t, .01/62500, delta=1e-15)
        self.assertAlmostEqual(u[1, 0]/t**2, .5*9.81/62.5*1e-4*2*np.pi/300, delta=1e-15)


if __name__ == '__main__':
    unittest.main()
