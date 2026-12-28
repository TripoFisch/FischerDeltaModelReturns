"""Check scale, phase, missed hours and minimum coverage."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from salt_clock import H,M2,pair


def test_phase():
    t=np.arange(400)*H
    t=t[(t//H)%10!=0]
    signal=lambda lag:np.sin(2*np.pi*(t/H-lag)/M2)
    p=pair(t,200+350*signal(0),.2*signal(.75))
    assert p['supported'] and p['aligned']
    assert p['change_count']==320
    np.testing.assert_allclose(p['lag_h'],.75,atol=1e-9)


def test_short():
    t=np.arange(150)*H
    assert not pair(t,t,t)['supported']


def test_noise_free_constant():
    t=np.arange(400)*H
    assert not pair(t,np.ones_like(t),t)['supported']
