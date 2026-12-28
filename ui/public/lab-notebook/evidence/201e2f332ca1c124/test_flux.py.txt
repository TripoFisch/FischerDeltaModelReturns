"""Test flow signs, distinct import concentration, and correction decay."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import balance


def test_end_units():
    f=np.array([[[2.,0.,8.,0.],[0.,1.,0.,3.]]]*12)
    x=balance.flow_band(20+5*np.arange(13),20+np.arange(13),f,0,1)
    assert x["up"]["in_ec"]==4 and x["down"]["out_ec"]==3
    assert x["up"]["out_ec"]is None and x["salt"]["worst"]==x["water"]["worst"]==0


def test_negative_with_return():
    m=-np.exp(-np.arange(3001)/12)
    f=np.zeros((3000,2,4))
    f[:,0,3]=-np.diff(m)
    result=balance.difference(m,f,-1.)
    assert result["half"]["hours"]==9/12 and result["tenth"]["hours"]==28/12
    assert result["all"]["residual_fraction"]<1e-10
    assert result["opposite_h"]is None
