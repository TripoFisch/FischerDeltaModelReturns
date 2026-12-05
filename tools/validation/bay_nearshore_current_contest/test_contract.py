"""Small analytical contracts, run before the observational score."""
import os
from pathlib import Path
import unittest
import numpy as np
from tools.validation.bay_nearshore_current_contest.evaluate import projection, module

ROOT=Path(os.environ.get('BAY_METHODS_ROOT', Path(__file__).resolve().parents[3]))
C=module(ROOT/'tools/validation/coastal_current_contest/controls.py')
M=C.METRICS._model


class Contracts(unittest.TestCase):
    def test_actual_triangle_containment_and_source_mapping(self):
        x,y=np.array([0.,10.,0.]),np.array([0.,0.,10.])
        found,w=M.containing_weights(x,y,[[0,1,2]],np.array([2.,12.]),np.array([3.,3.]))
        np.testing.assert_array_equal(found,[0,-1])
        np.testing.assert_allclose(w[0],[.5,.2,.3],rtol=0,atol=1e-15)
        source=np.array([9.,1.,8.,2.,7.,3.])
        used=np.array([1,3,5])
        self.assertAlmostEqual(float(M.sample(source[used],np.array([[0,1,2]]),w[:1])[0]),1.8)

    def test_repeat_uses_pre_window_day_and_no_gap_fill(self):
        t=np.arange(49)*3600.
        values=(np.arange(49)+1j*np.arange(49))[:,None]
        before=M.interpolate_previous(t,values)[24:]
        after=M.interpolate_previous(t[24:],values[24:])
        self.assertEqual(before[0,0],values[0,0])
        self.assertFalse(np.isfinite(after[0,0]))
        missing=M.interpolate_previous(np.delete(t,0),np.delete(values,0,axis=0))
        self.assertFalse(np.isfinite(missing[23,0]))

    def test_time_means_share_adjacent_support_and_exact_linear_weights(self):
        values=np.array([0.,2.,8.,14.,22.],complex)[:,None]
        mask=np.ones((5,1),bool)
        mask[1,0]=False
        data={'t':np.arange(5)*3600,'mask':mask,'model_demo':values}
        samples={k:C.common_time(data,k) for k in ['instantaneous','hour_centered','preceding_hour']}
        for value in samples.values():
            np.testing.assert_array_equal(value['mask'][:,0],[False,False,False,True,False])
        np.testing.assert_allclose(samples['hour_centered']['model_demo'][3],[(8+6*14+22)/8],rtol=0,atol=1e-14)
        np.testing.assert_allclose(samples['preceding_hour']['model_demo'][3],[(8+14)/2],rtol=0,atol=1e-14)

    def test_cubic_coordinate_contract_preserves_physical_point(self):
        lon,lat=np.meshgrid(np.linspace(-123.,-122.,6),np.linspace(37.,38.,6))
        lon,lat=lon.ravel(),lat.ravel()
        x=(lon+123)*90000+100*(lat-37)**2
        y=(lat-37)*110000+50*(lon+123)**3
        px,py,proof=projection(lon,lat,x,y,[-122.7],[37.4])
        np.testing.assert_allclose(px,[27000+100*.4**2],rtol=0,atol=1e-8)
        np.testing.assert_allclose(py,[44000+50*.3**3],rtol=0,atol=1e-8)
        self.assertLess(proof['max_source_node_residual_m'],1e-8)


if __name__=='__main__':
    unittest.main()
