"""Failures that could create false budget closure must be explicit."""
import importlib.util
from pathlib import Path
import unittest

PATH = Path(__file__).resolve().parents[2]/'tools/validation/sacramento_budget_closure/model.py'
spec = importlib.util.spec_from_file_location('sacramento_budget_closure',PATH)
model = importlib.util.module_from_spec(spec)
spec.loader.exec_module(model)
spec_ops = importlib.util.spec_from_file_location('sacramento_budget_operations',PATH.with_name('operations_inventory.py'))
operations = importlib.util.module_from_spec(spec_ops)
spec_ops.loader.exec_module(operations)


class ClosureTests(unittest.TestCase):
    def test_release_reduces_deficit_gain_increases_it(self):
        self.assertEqual(model.translate_scenarios(-100,-20,1000,[.05])['residual_m3'],-80)
        self.assertEqual(model.translate_scenarios(-100,20,1000,[.05])['residual_m3'],-120)

    def test_uncertainty_is_translated_not_added_as_flow(self):
        row=model.translate_scenarios(-100,-20,1000,[.05])['scenarios'][0]
        self.assertEqual((row['lower_m3'],row['upper_m3']),(-130,-30))
        self.assertFalse(row['includes_zero'])

    def test_missing_is_not_zero(self):
        with self.assertRaises(ValueError):
            model.translate_scenarios(-100,float('nan'),1000,[.05])

    def test_reversals_cannot_cancel_error_exposure(self):
        with self.assertRaises(ValueError):
            model.translate_scenarios(-100,0,99,[.05])

    def test_equal_hours_do_not_mean_equal_masks(self):
        a,b=[[0.,10.]],[[10.,20.]]
        self.assertEqual(model.validate_mask(a),model.validate_mask(b))
        with self.assertRaisesRegex(ValueError,'Exact interval'):
            model.join_window({'covered_intervals_utc_seconds':a},
                {'storage':{'covered_intervals_utc_seconds':b}},[],[],{})

    def test_mask_holes_preserved_and_overlap_rejected(self):
        self.assertEqual(model.validate_mask([[0,10],[20,30]]),20)
        for mask in ([],[[0,10],[9,20]],[[0,float('inf')]],[[4,4]]):
            with self.assertRaises(ValueError):
                model.validate_mask(mask)

    def test_rate_and_totalizer_columns_are_distinct(self):
        rows,rejected=operations.parse_rows('1/1/26 12:00 AM 2 1000 3 2000 4 3000',3)
        self.assertFalse(rejected)
        self.assertEqual(rows[0]['cfs'],[2,3,4])
        self.assertEqual(rows[0]['totalizer_acre_feet'],[1000,2000,3000])

    def test_duplicate_civil_labels_are_preserved(self):
        rows,_=operations.parse_rows('11/1/26 1:00 AM 2 1000\n11/1/26 1:00 AM 3 1001',1)
        self.assertEqual(len(rows),2)
        self.assertEqual(rows[0]['local_label'],rows[1]['local_label'])

    def test_incomplete_or_nonfinite_meters_do_not_zero_fill(self):
        rows,rejected=operations.parse_rows('1/1/26 12:00 AM 2\n1/1/26 1:00 AM nan 1000',1)
        self.assertFalse(rows)
        self.assertEqual(len(rejected),2)


if __name__ == '__main__':
    unittest.main()
