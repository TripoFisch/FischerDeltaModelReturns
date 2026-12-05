"""Independent operator/metric controls for the declared radar comparison."""
import importlib.util
from pathlib import Path
import numpy as np
import pytest

p=Path(__file__).resolve().parents[2]/'tools/validation/coastal_currents/model.py'
s=importlib.util.spec_from_file_location('coastal_comparison',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)


def test_no_cross_land_nearest_substitution():
    ix,w=m.containing_weights([0,1,0],[0,0,1],[[0,1,2]],[.2,.8],[.2,.8])
    assert ix.tolist()==[0,-1]
    assert np.allclose(w[0],[.6,.2,.2])


def test_affine_field_exact_at_point():
    ix,w=m.containing_weights([0,2,0],[0,0,2],[[0,1,2]],[.5],[.5])
    assert ix[0]==0
    assert m.sample(np.array([1.,5.,7.]),np.array([[0,1,2]]),w)[0]==pytest.approx(3.5)


def test_rotation_is_not_perfect_vector_agreement():
    o=np.array([1,1j,-1,-1j]);r=m.vector_scores(o,1j*o)
    assert r['demeaned_complex_correlation_magnitude']==pytest.approx(1)
    assert r['demeaned_complex_correlation_angle_degrees']==pytest.approx(90)
    assert r['vector_rmse_mps']==pytest.approx(2**.5)


def test_zeros_remain_real_baseline_and_finite_mask_required():
    r=m.vector_scores(np.array([1.,2.]),np.zeros(2))
    assert r['vector_rmse_mps']==pytest.approx(2.5**.5)
    assert r['demeaned_complex_correlation_magnitude'] is None
    with pytest.raises(ValueError):m.vector_scores(np.array([1,np.nan]),np.array([1,2]))


def test_previous_day_requires_exact_timestamp():
    r=m.interpolate_previous([0,3600,86400,93600],np.array([1.,2.,3.,4.]))
    assert np.isnan(r[:2]).all()
    assert r[2]==1
    assert np.isnan(r[3])
