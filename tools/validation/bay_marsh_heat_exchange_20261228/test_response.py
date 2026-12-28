"""Heat response and missing data checks."""
from pathlib import Path
import sys
import numpy as np
# The historic harness imports a top-level thermometers.py. Restore aliases
# so the independent harbor suite can import its own local driver.
modules=("thermometers","cycles","weather_check","response","extract_air","habitat","thermal_phase","cooling","outlook","cold","fish_inputs","salt_clock")
saved={name:sys.modules.pop(name)for name in modules if name in sys.modules}
paths=sys.path.copy()
try:
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from response import advance,fit,daily,H
finally:
    sys.path[:]=paths
    for name in modules:
        sys.modules.pop(name,None)
    sys.modules.update(saved)


def test_step():
    q=dict(k=.25,offset=.5)
    a=np.arange(14)+5.
    w=np.r_[18.,advance(q,18.,a[1:])]
    model=fit(w,a)
    np.testing.assert_allclose([model["k"],model["offset"]],[.25,.5])
    np.testing.assert_allclose(advance(model,20.,np.full(14,18.)),20.)


def test_gaps():
    a=np.arange(-335,2)
    day=daily(np.column_stack((a*H,a)),0)
    assert day[-1]==-11.5
    assert "skipped"in fit(day,day)
    day[:5]=np.nan
    assert fit(day,day)["skipped"]=="prior coverage"
