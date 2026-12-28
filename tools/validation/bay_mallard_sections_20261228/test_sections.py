"""Future values cannot enter the baseline. Missing samples break wrong signs."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import sections
from gradient import envelope,agreement


def test_causal():
    t=np.arange(-196,30)*900
    truth=5+3*np.sin(2*np.pi*t/(sections.M2*3600))
    history=np.column_stack((t,truth))
    wanted=t[t>0]
    pred=sections.repeat(history,0,wanted)
    np.testing.assert_allclose(pred,truth[t>0],atol=1e-10)
    history[t>0,1]=1e5
    assert np.array_equal(pred,sections.repeat(history,0,wanted))
    assert sections.repeat(history[t>-100000],0,wanted) is None


def test_interval():
    x=np.array([[1,2],[4,3],[2,6],[1,1]])
    r=envelope(np.arange(4),np.array([3,2,5,np.nan]),x)
    assert r["below"]==r["above"]==1 and r["n"]==3
    np.testing.assert_allclose(r["bound"]["rms"],np.sqrt(2/3))


def test_gap():
    t=900*np.array([1,2,4,5,6,7])
    y=np.array([1,1,1,1,1,0])
    r=agreement(t,-y,y)
    assert r["wrong"]==5 and r["longest_quarters"]==3 and r["agreement"]==0
