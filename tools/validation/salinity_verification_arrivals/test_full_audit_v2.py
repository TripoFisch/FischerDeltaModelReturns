import importlib.util
from pathlib import Path
import unittest

P = Path(__file__).with_name('full_audit_v2.py')
spec = importlib.util.spec_from_file_location('full_v2', P)
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class Decisions(unittest.TestCase):
    def row(self, value):
        return {'group': 'all', 'lead': 'all', 'branch': 'native_cadence', 'control': 'free', 'mae_increase': value}

    def decision(self, independent, published):
        return [('all', 'all', 'native_cadence', 'free', independent, published)]

    def test_retains_tiny_positive_row_and_records_tie(self):
        tiny = 2.2737367544323206e-13
        ties = audit.verify_harms(self.decision(0.0, tiny), [self.row(tiny)])
        self.assertEqual(ties[0]['independent_increase'], 0.0)
        self.assertEqual(ties[0]['published_increase'], tiny)

    def test_missing_positive_even_tiny_is_refused(self):
        for value in [2.2737367544323206e-13, 1.0]:
            with self.subTest(value=value), self.assertRaises(AssertionError):
                audit.verify_harms(self.decision(value, value), [])

    def test_invented_nonpositive_row_is_refused(self):
        with self.assertRaises(AssertionError):
            audit.verify_harms(self.decision(0.0, 0.0), [self.row(0.0)])

    def test_wrong_mapping_and_magnitude_are_refused(self):
        for patch in [{'branch': 'free'}, {'mae_increase': 1.01}]:
            with self.subTest(patch=patch), self.assertRaises(AssertionError):
                audit.verify_harms(self.decision(1.0, 1.0), [self.row(1.0) | patch])

    def test_nonfinite_decisions_are_refused(self):
        for value in [float('inf'), float('-inf'), float('nan')]:
            with self.subTest(value=value), self.assertRaises(AssertionError):
                audit.verify_harms(self.decision(value, value), [])

    def test_material_independent_disagreement_is_refused(self):
        with self.assertRaises(AssertionError):
            audit.verify_harms(self.decision(0.0, 1e-6), [self.row(1e-6)])


if __name__ == '__main__':
    unittest.main()
