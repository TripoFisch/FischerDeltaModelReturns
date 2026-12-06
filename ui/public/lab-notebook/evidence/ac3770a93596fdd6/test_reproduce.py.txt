import unittest
from reproduce import comparable


class ReproductionTamperTests(unittest.TestCase):
    def test_nonfinite_nested_metric_cannot_pass_float_tolerance(self):
        expected={'cases':[{'budget_residual':0.0}]}
        for value in (float('nan'),float('inf'),float('-inf')):
            with self.subTest(value=value),self.assertRaises(AssertionError):
                comparable({'cases':[{'budget_residual':value}]},expected)

    def test_nonfinite_expected_receipt_also_refused(self):
        with self.assertRaises(AssertionError):
            comparable({'metric':0.0},{'metric':float('nan')})

    def test_finite_roundoff_passes_but_real_change_fails(self):
        comparable({'metric':1.0+1e-12},{'metric':1.0})
        with self.assertRaises(AssertionError):
            comparable({'metric':1.01},{'metric':1.0})


if __name__=='__main__':unittest.main()
