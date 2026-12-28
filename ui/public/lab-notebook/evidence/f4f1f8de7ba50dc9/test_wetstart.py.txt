"""Prior-only innovation, unit conversion and replacement accounting tests."""
from pathlib import Path
from types import SimpleNamespace
import sys
import numpy as np
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parent))
from initialize import history,inverse,from_conductance,replace_second,salt_restart


def test_conversion():
    values=np.array([.5,1.,6.,10.,16.,28.,34.])
    np.testing.assert_allclose(from_conductance(inverse(values)),values,atol=1e-8,rtol=0)
    with pytest.raises(ValueError):
        inverse([99.])


def test_clocks():
    t=np.arange(-25,37)*3600
    a=np.column_stack((t,np.full(t.size,6.),t))
    x=history(a,0,True,True)
    assert len(x)==25 and x[0][0]==-24*3600 and x[-1][0]==0
    a[t>0,1]=999.
    assert history(a,0,True)==x
    a[:,2]=3600
    assert not history(a,0,True,True)
    flags=salt_restart.innovation(t[:26],np.ones(26)*250.,x)
    assert "skipped"in flags


def test_replacement():
    grid=SimpleNamespace(channel_ids=[489,490],net=SimpleNamespace(first=[0,1],last=[0,3]))
    tr=SimpleNamespace(c=np.array([7.,7.,2.,1.]),v=np.array([4.,2.,1.,0.]),added=10.)
    initial=np.array([4.,4.,1.,1.])
    meta=dict(gauges=[dict(difference=4.)],added=10.)
    assert replace_second(grid,tr,initial,meta,{})==0
    change=replace_second(grid,tr,initial,meta,dict(difference=-20.))
    np.testing.assert_allclose(tr.c,[7.,4./3,1./3,1.])
    assert tr.added==meta["added"]==10+change
    assert abs(change-((4./3.-7)*2+1./3.-2))<1e-12
