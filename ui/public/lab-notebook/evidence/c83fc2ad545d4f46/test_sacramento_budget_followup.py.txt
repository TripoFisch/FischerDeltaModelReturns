import importlib.util
from pathlib import Path
import unittest

PATH=Path(__file__).resolve().parents[2]/'tools/validation/sacramento_budget_followup/model.py'
SPEC=importlib.util.spec_from_file_location('sac_followup_model',PATH)
m=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(m)

def series(times,values,gap=20):return {'times':times,'values':values,'max_gap_s':gap}

class FollowupTest(unittest.TestCase):
    def test_clipped_holds_use_native_endpoints(self):
        s=series([0,10],[0,10]);mask=[[2,8]]
        self.assertEqual(m.integrate(s,mask,'left'),[0])
        self.assertEqual(m.integrate(s,mask,'linear'),[30])
        self.assertEqual(m.integrate(s,mask,'right'),[60])

    def test_invalid_internal_knot_cannot_be_bridged(self):
        s=series([0,5,10],[2,None,2])
        for op in ('left','linear','right'):
            self.assertIsNone(m.total(m.integrate(s,[[0,10]],op)))

    def test_missing_interval_blocks_full_mask(self):
        s=series([0,10,20,30],[1,1,None,1])
        rows=m.integrate(s,[[0,10],[20,30]])
        self.assertEqual(rows,[10,None]);self.assertIsNone(m.total(rows))

    def test_large_gap_rejected_even_with_finite_endpoints(self):
        self.assertEqual(m.integrate(series([0,100],[1,1],20),[[10,15]]),[None])

    def test_signed_reversal_and_native_knot_partition(self):
        s=series([0,5,10],[-2,4,-2])
        self.assertEqual(m.total(m.integrate(s,[[0,10]])),10)
        self.assertEqual(m.total(m.integrate(s,[[0,2],[2,7],[7,10]])),10)

    def test_clock_shift_changes_support_without_trimming(self):
        s=series([0,10,20],[0,10,20])
        self.assertEqual(m.integrate(s,[[10,20]],shift=10),[50])
        self.assertEqual(m.integrate(s,[[0,10]],shift=10),[None])

    def test_masks_cannot_overlap_or_reverse(self):
        for mask in ([[0,10],[9,20]],[[10,0]],[[float('nan'),10]]):
            with self.assertRaises(ValueError):m.integrate(series([0,20],[1,1]),mask)

    def test_verona_internal_cancellation_retains_reverse_flux(self):
        v={k:100. for k in m.COEFFICIENTS};v.update(RCS=-20.,american=40.,**{'11447650':200.})
        first=m.residuals(v);v['11425500']+=30.;second=m.residuals(v)
        self.assertEqual(first['wilkins_freeport'],second['wilkins_freeport'])
        self.assertEqual(second['wilkins_verona'],first['wilkins_verona']-30.)
        self.assertEqual(second['verona_freeport'],first['verona_freeport']+30.)

    def test_gate_requires_all_ten_valid_channels_and_no_rounding(self):
        self.assertEqual(m.gate_state([0]*10),'all_ten_zero')
        self.assertEqual(m.gate_state([0]*9+[.0001]),'at_least_one_positive')
        for values in ([0]*9,[0]*9+[None],[0]*9+[101],[0]*9+[float('nan')]):
            self.assertEqual(m.gate_state(values),'unknown')

if __name__=='__main__':unittest.main()
