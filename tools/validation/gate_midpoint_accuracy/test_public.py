"""Offline reproduction must not turn NaN or material changes into equality."""
import unittest

from reproduce import compare, compare_audit


class PublicIntegrity(unittest.TestCase):
    def test_nonfinite_values_refused(self):
        for actual, expected in ((float('nan'), 1.), (1., float('nan')), (float('inf'), 1.)):
            with self.subTest(actual=actual, expected=expected), self.assertRaises(AssertionError):
                compare({'nested': [actual]}, {'nested': [expected]})

    def test_changed_accuracy_decision_or_value_refused(self):
        with self.assertRaises(AssertionError):
            compare({'accuracy': False}, {'accuracy': True})
        with self.assertRaises(AssertionError):
            compare({'error': .1}, {'error': .01})

    def test_floor_ratio_is_recorded_but_decisions_and_threshold_still_enforced(self):
        def report(coarse, ratio, passed=True):
            return {'fixed_refinements': [{'id': 'null', 'comparisons': {'error': {'coarse': coarse, 'fine': 3e-12, 'ratio': ratio, 'pass': passed}}}]}
        expected = report(3.4e-12, 1.1)
        self.assertEqual(len(compare_audit(report(3.4e-12, 1.10001), expected)), 1)
        with self.assertRaises(AssertionError):
            compare_audit(report(2e-10, 1.1), expected)
        with self.assertRaises(AssertionError):
            compare_audit(report(3.4e-12, 1.1, False), expected)
        with self.assertRaises(AssertionError):
            compare_audit(report(3.4e-3, 1.10001), report(3.4e-3, 1.1))
        with self.assertRaises(AssertionError):
            compare_audit(report(3.5e-3, 1.1), report(3.4e-3, 1.1))


if __name__ == '__main__':
    unittest.main()
