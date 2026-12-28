"""Re-evaluate the seasonal comparisons, timing tests and Gridley heat estimates."""
from pathlib import Path
import json
import math
import sweep
import recovered
import duration
import feather
import path_sun
import double_day
import numpy as np

HERE=Path(__file__).resolve().parent


def same(a,b):
    if isinstance(a,dict):
        assert a.keys()==b.keys()
        for k in a:
            same(a[k],b[k])
    elif isinstance(a,list):
        for x,y in zip(a,b,strict=True):
            same(x,y)
    elif isinstance(a,float):
        assert math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-6),(a,b)
    else:
        assert a==b,(a,b)


if __name__=="__main__":
    a=np.array([[0.,7.,0.],[1.,6.,3.],[2.,8.,2.],[3.,7.,6.]])
    np.testing.assert_array_equal(sweep.available(a,2,True),a[2:,:2])
    np.testing.assert_array_equal(sweep.available(a,2,False),a[:,:2])
    x=np.arange(25,dtype=float)
    assert path_sun.slope(x,-x)==0. and path_sun.slope(x,2*x+5)==2.
    h=np.arange(-167.,1.)
    ahead=np.arange(1.,25.)
    def wave(t):
        return np.cos(2*np.pi*t/24)+.4*np.sin(2*np.pi*t/12)
    np.testing.assert_allclose(double_day.projection(h,10+.01*h+wave(h),ahead),10+wave(ahead))
    for module in (sweep,recovered,duration,feather,path_sun,double_day):
        same(json.loads((HERE/(module.__name__+".json")).read_bytes()),module.evaluate())
        print(module.__name__,"verified")
