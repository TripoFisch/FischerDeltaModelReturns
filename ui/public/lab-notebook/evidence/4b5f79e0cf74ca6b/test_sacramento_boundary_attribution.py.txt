"""Conservation regressions for structural boundary attribution."""
import importlib.util
from pathlib import Path
import unittest

P=Path(__file__).resolve().parents[2]/'tools/validation/sacramento_boundary_attribution/model.py'
if not P.exists():P=Path(__file__).resolve().parent.parent/'source/model.py'
S=importlib.util.spec_from_file_location('sac_boundary_model',P);M=importlib.util.module_from_spec(S);S.loader.exec_module(M)

class BoundaryAttributionTests(unittest.TestCase):
    def test_internal_edges_cancel_expanded_cut(self):
        c=M.cut(M.UPPER)
        for k in ('KLG','feather_mouth','bear_mouth','sacramento_slough','sutter_feather_exchange','internal_Sac_Colusa_transfer_unknown'):self.assertNotIn(k,c)
        self.assertEqual(c['bear'],1);self.assertEqual(c['RCS'],-1)
    def test_restricting_colusa_changes_cut_not_addition(self):
        c=M.cut(M.UPPER-{'colusa_lower'})
        self.assertEqual(c['KLG'],1);self.assertNotIn('CDR',c);self.assertNotIn('RCS',c)
    def test_internal_outlet_rejected_as_external_observation(self):
        with self.assertRaises(ValueError):M.verify_observation_cut(['CDR','RCS','KLG'],M.UPPER)
    def test_alias_duplicate_rejected(self):
        with self.assertRaises(ValueError):M.verify_observation_cut(['feather_below_yuba','bear'],M.UPPER,{'feather_below_yuba':'same','bear':'same'})
    def test_reverse_flow_preserves_sign(self):
        v={k:0. for k in M.MEASURED};v['RCS']=-12
        self.assertEqual(M.measured_residual(v,M.UPPER),12)
    def test_verona_error_cannot_change_exterior(self):
        res={'wilkins_verona':-10.,'verona_freeport':2.,'wilkins_freeport':-8.}
        q=M.required_change(res,'11425500',100,100,1)
        self.assertEqual(q['required_source_change_m3'],-10)
        self.assertEqual(q['diagnostic_residual_after_requirement_m3s']['verona_freeport'],-8)
        self.assertEqual(q['diagnostic_residual_after_requirement_m3s']['wilkins_freeport'],-8)
        self.assertEqual(q['lower_absolute_harm_m3s'],6);self.assertFalse(q['applied'])
    def test_opposite_signed_residuals_are_required_for_shared_error(self):
        self.assertTrue(M.shared_internal_test(-10,10,2)['can_close_both_algebraically'])
        self.assertFalse(M.shared_internal_test(-10,2,2)['can_close_both_algebraically'])
        self.assertEqual(M.shared_internal_test(-10,2,2)['any_internal_change_max_absolute_reach_residual_lower_bound_m3s'],2)
    def test_zero_source_has_no_relative_error_scale(self):
        r={'wilkins_verona':-10.,'verona_freeport':0.,'wilkins_freeport':-10.}
        q=M.required_change(r,'FWB',0,0,2)
        self.assertIsNone(q['required_change_over_signed_volume']);self.assertEqual(q['implied_source_mean_m3s'],-5)
    def test_absolute_volume_not_net_for_reversing_source(self):
        r={'wilkins_verona':-10.,'verona_freeport':0.,'wilkins_freeport':-10.}
        q=M.required_change(r,'RCS',1,20,1)
        self.assertEqual(q['required_change_over_signed_volume'],-10);self.assertEqual(q['required_change_over_absolute_volume'],-.5)
    def test_no_nonfinite_or_empty_support(self):
        with self.assertRaises(ValueError):M.shared_internal_test(1,2,0)
        v={k:0. for k in M.MEASURED};v['bear']=None
        with self.assertRaises((TypeError,ValueError)):M.measured_residual(v,M.UPPER)

if __name__=='__main__':unittest.main()
