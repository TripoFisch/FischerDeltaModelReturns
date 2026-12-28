"""An analytic trapezoid and a one-in two-out split with equal stages."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from energy import at_node
from reach import area


def test_area():
    sec=[[0,2,3],[2,4,4],[2,6,8]]
    np.testing.assert_allclose(area(sec,np.array([-1,0,1,2,2.5,4])),[0,0,2.5,6,8,14])


def test_node():
    q=np.array([[-6,4,2],[6,-4,-2],[0,0,0],[-5,4,2]],float)
    ok,y=at_node(q,np.tile([.02,.04,.01],(4,1)))
    assert list(ok)==[True,True,False,False]
    np.testing.assert_allclose(y[:2],[.01,-.01])
    assert np.isnan(y[2:]).all()
