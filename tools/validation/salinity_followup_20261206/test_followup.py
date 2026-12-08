"""Adversarial checks for support, provenance, exact harm rows and omitted panels."""
import copy
from pathlib import Path
import sys
import tempfile
import time
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from followup_common import NAMES, VERSIONS, sha, sources, write
from followup_dependencies import extract_prior
import partition_audit
import partition_panels

ROOT = Path(__file__).resolve().parent
MODULES = sources(ROOT)


def fixture():
    origin = 100000
    times = origin + np.arange(1, 7) * 900
    sites = np.array(['CSE', 'ANH'])
    data = {'times': times, 'station_sites': sites}
    for k, name in enumerate(NAMES):
        data[name] = np.full((6, 2), 10.0 + k)
        if name in NAMES[3:]:
            data[name][:, 0] = np.nan
    extra = {name: np.full((6, 2), 10.0 + k) for k, name in enumerate(NAMES[3:], 3)}
    old_obs, new_obs = np.full((6, 2), np.nan), np.full((6, 2), 9.0)
    old_obs[:3] = 8.0
    new_obs[1, 0] = np.nan
    new_obs[0, 1] = 8.5

    def capture(observed, cutoff):
        support = {'observed': observed}
        support[VERSIONS[1]] = np.isfinite(observed)
        support[VERSIONS[0]] = support[VERSIONS[1]].copy()
        support[VERSIONS[0]][:, 0] = False
        return {'receipt': {'origin': origin, 'cutoff': cutoff}, 'support': support}
    return capture(old_obs, int(times[2])), capture(new_obs, int(times[-1])), data, extra


class FollowupTests(unittest.TestCase):
    def setUp(self):
        self.old, self.new, self.data, self.extra = fixture()
        self.result = partition_panels.build(self.old, self.new, self.data, self.extra, MODULES['compare'], MODULES['methods'])

    def audit(self, result):
        return partition_audit.audit(result, self.old, self.new, self.data, self.extra, MODULES['full_audit_v2'].verify_harms)

    def test_full_partition_audit_with_losses_revisions_and_additions(self):
        result = self.audit(self.result)
        self.assertTrue(result['passed'])
        self.assertEqual(result['panels'], 2 * 10 * 5 * 18)

    def test_missing_empty_panel_or_partition_is_refused(self):
        for kind in ('panel', 'partition'):
            changed = copy.deepcopy(self.result)
            if kind == 'panel':
                changed['versions'][VERSIONS[0]]['lost']['score']['panels'].pop()
            else:
                del changed['versions'][VERSIONS[0]]['lost']
            with self.subTest(kind=kind), self.assertRaises(AssertionError):
                self.audit(changed)

    def test_material_metric_and_harm_tampering_are_refused(self):
        for kind in ('metric', 'harm', 'duplicate_harm'):
            changed = copy.deepcopy(self.result)
            score = changed['versions'][VERSIONS[1]]['new_full']['score']
            if kind == 'metric':
                score['panels'][0]['scores']['free']['mae'] += 0.001
            elif kind == 'harm':
                score['harms'].pop()
            else:
                score['harms'].append(score['harms'][0])
            with self.subTest(kind=kind), self.assertRaises(AssertionError):
                self.audit(changed)

    def test_tiny_positive_harm_is_retained_and_nonfinite_refused(self):
        verify = MODULES['full_audit_v2'].verify_harms
        tiny = 2.2737367544323206e-13
        decision = [('all', 'all', 'native_cadence', 'free', 0.0, tiny)]
        row = {'group': 'all', 'lead': 'all', 'branch': 'native_cadence', 'control': 'free', 'mae_increase': tiny}
        self.assertEqual(len(verify(decision, [row])), 1)
        with self.assertRaises(AssertionError):
            verify(decision, [])
        with self.assertRaises(AssertionError):
            verify([('all', 'all', 'native_cadence', 'free', float('inf'), float('inf'))], [])

    def test_missing_windows_complete_and_duplicate_refused(self):
        record = partition_panels.missing(self.new, self.data['times'], self.data['station_sites'].tolist())
        self.assertTrue(partition_audit.audit_missing(record, self.new, self.data['times'], self.data['station_sites'].tolist())['passed'])
        record['stations']['CSE']['missing_accepted_observation_windows'] *= 2
        with self.assertRaises(AssertionError):
            partition_audit.audit_missing(record, self.new, self.data['times'], self.data['station_sites'].tolist())

    def test_future_observation_and_capture_member_tamper_refused(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            attempt = root / 'attempt-001'
            attempt.mkdir()
            observed = np.ones((6, 2))
            np.savez_compressed(attempt / 'support.npz', times=self.data['times'], sites=self.data['station_sites'], observed=observed)
            write(attempt / 'receipt.json', {'origin': 100000, 'cutoff': int(self.data['times'][2]), 'received_at': int(time.time()) - 1})
            write(attempt / 'normalized.json', [])
            write(root / 'complete.json', {'attempt': 'attempt-001', 'manifest': {p.name: sha(p) for p in attempt.iterdir()}})
            with self.assertRaisesRegex(ValueError, 'unelapsed'):
                MODULES['compare'].load_capture(root, sha(root / 'complete.json'), self.data['times'], self.data['station_sites'].tolist())
            (attempt / 'normalized.json').write_text('[1]')
            with self.assertRaisesRegex(ValueError, 'member changed'):
                MODULES['compare'].load_capture(root, sha(root / 'complete.json'), self.data['times'], self.data['station_sites'].tolist())

    def test_wrong_prior_archive_refused_before_extraction(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            wrong = root / 'wrong.tar.gz'
            wrong.write_bytes(b'wrong archive')
            with self.assertRaisesRegex(ValueError, 'wrong prior archive'):
                extract_prior(wrong, ROOT / 'prerequisites.json', root / 'output')


if __name__ == '__main__':
    unittest.main()
