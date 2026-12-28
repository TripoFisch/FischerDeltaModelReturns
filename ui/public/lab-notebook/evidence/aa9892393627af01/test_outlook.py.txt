"""Station forecasts can use no observation later than their start."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from outlook import fit,H,sc
from fish_inputs import SPEC,classes,tomllib


def series():
    t=np.arange(-335,337)
    x=14+np.cos(t*2*np.pi/24)+np.sin(t*2*np.pi/sc.M2)
    return np.column_stack([t*H,x,t*H])


def test_future():
    a=series()
    p=fit(a,0,"water_temperature",True)
    for i in (2,3):
        np.testing.assert_allclose(p[:,i],a[a[:,0]>0,1],atol=1e-12)
    a[a[:,0]>0,1]=1e4
    np.testing.assert_array_equal(fit(a,0,"water_temperature",True),p)
    a[:,2]+=14*24*H
    assert fit(a,0,"water_temperature",True)is None


def test_gap_and_constant():
    a=series()
    a[:,1]=6.5
    np.testing.assert_allclose(fit(a,0,"salinity"),6.5)
    assert fit(a[(a[:,0]<-72*H)|(a[:,0]>-69*H)],0,"salinity")is None


def test_limits():
    x=classes(np.array([.5,10.,16.,32.2]),np.array([11.9,21.9,9.,24.]),tomllib.loads(SPEC.read_text('utf8')))
    assert x["white_salinity"].tolist()==[1,2,3,4]
    assert x["green_both"].tolist()==[True,True,False,False]
    assert x["white_temperature"].all()
