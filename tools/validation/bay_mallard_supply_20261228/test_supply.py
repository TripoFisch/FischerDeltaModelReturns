"""Test both sides of the supply junction without running the solver."""
from pathlib import Path
import sys
import numpy as np
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parent))
from path_start import correction


def test_taper():
    original=np.full(4,1.e3)
    v=np.ones(4)
    y=correction(491,"short",10.,-10.,original,v)
    np.testing.assert_allclose(y,original+.9*np.array([-7.5,-2.5,2.5,7.5]))
    long=correction(491,"long",10.,-10.,original,v)
    np.testing.assert_array_equal(long,np.full(4,991.))
    a=correction(522,"short",10.,-10.,original,v)
    b=correction(522,"long",10.,-10.,original,v)
    np.testing.assert_allclose(a+b,2*original)
    assert (np.diff(a)<0).all() and (np.diff(b)>0).all()


def test_limits():
    y=correction(491,"long",0.,-1000.,np.array([3.,3.]),np.array([1.,0.]))
    np.testing.assert_allclose(y,[1.,3.])
    with pytest.raises(ValueError):
        correction(489,"short",1.,1.,y,y)
