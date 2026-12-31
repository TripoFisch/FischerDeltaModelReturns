"""Boundary time and fallback controls."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from extension import continuation, window, DAY, STEP


def test_never_override_provider_or_missing_history():
    data = [(-300, 2.), (0, 2.), (300, 2.), (600, 2.)]
    assert continuation(data,0,(600,2.),DAY)==[]
    levels = [(t,1.) for t in range(-15*DAY,1,STEP)]
    assert not continuation(levels[:-100],0,(600,2.),DAY)
    tail = continuation(levels,0,(600,2.),DAY)
    assert tail[0][0]>600 and tail[-1][0]>=DAY
    assert 1 < tail[-1][1] < tail[0][1] < 2


def test_no_fitted_astronomy_and_common_limit():
    levels = [(t,1.) for t in range(-15*DAY,1,STEP)]
    def series(source,site,k,t0,t1):
        if k=='water_level':
            return levels
        return [(STEP,1.),(DAY*(2 if site=='a' else 3),1.)]
    stages=[dict(forecast_from=dict(source="x",site=i,quantity="tide_prediction")) for i in "ab"]
    end,read,notes=window(stages,series,0,harmonic=True)
    assert end==2*DAY and not notes
    assert read('x','a','tide_prediction',0,4*DAY)==series('x','a','tide_prediction',0,4*DAY)


def test_real_forecast_clock_and_tail_join():
    control = [(t,2+np.cos(t/8000)) for t in range(-20*DAY,1,STEP)]
    forecast=[(t,1.) for t in range(0,2*DAY+1,STEP)]
    def series(source,site,k,t0,t1):
        return [(t,v) for t,v in (control if k=='water_level' else forecast) if t0<=t<=t1]
    key=("x","a","water_level_forecast")
    stages=[dict(source="x",site="a",forecast=True)]
    end,read,notes=window(stages,series,0,harmonic=True)
    assert end==15*DAY and notes
    assert read(*key,0,2*DAY)==forecast
    assert read(*key,0,end)[-1][0]==end
    assert read('x','a','water_level',0,end)==[(0,3.)]
