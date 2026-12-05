"""Independent event selection, gap-safe tidal diagnostics and fixed attribution."""
import importlib.util
from pathlib import Path
import sys

import numpy as np
import pytest

HERE=Path(__file__).resolve().parents[2]/'tools/validation/river_independent'
sys.path.insert(0,str(HERE))
try:
    def load(name,path):
        spec=importlib.util.spec_from_file_location(name,path)
        module=importlib.util.module_from_spec(spec)
        sys.modules[name]=module
        spec.loader.exec_module(module)
        return module
    selection=load('test_independent_selection',HERE/'select_events.py')
    run=load('test_independent_scoring',HERE/'run.py')
finally:
    sys.path.pop(0)


def fixture():
    origin=15*86400
    t=np.arange(0,35*86400,900,dtype=float)
    q=np.full(len(t),100.)
    # A closed upstream pulse, independent of any target amplitude.
    days=(t-origin)/86400
    q+=np.maximum(0,1-np.abs(days-4)/3)*100
    series={'11425500':q,'american':np.full(len(t),10.),'11447650':np.full(len(t),115.)}
    plan={'step_s':900,'score_days':14,'history_days':14,'filter_padding_days':2,
          'minimum_primary_coverage':.98,'pulse_minimum_m3s':20,'pulse_minimum_fraction':.1,
          'strata':[{'name':'test','first_origin_utc':'1970-01-16T00:00:00Z','last_origin_utc':'1970-01-18T00:00:00Z'}]}
    return t,series,plan


def test_selection_is_invariant_to_target_values_and_has_a_closed_upstream_pulse():
    t,s,p=fixture()
    a=selection.choose(t,s,p)
    s['11447650']=np.sin(t)*1e6
    b=selection.choose(t,s,p)
    assert a==b
    assert a[0]['selection_status']=='closed_upstream_pulse'
    assert len(a[0]['candidates'])==3


def test_no_excitation_and_no_support_are_retained_not_fabricated():
    t,s,p=fixture()
    s['11425500'][:]=100
    control=selection.choose(t,s,p)[0]
    assert control['selection_status']=='non_pulse_coverage_control'
    s['11447650'][:]=np.nan
    missing=selection.choose(t,s,p)[0]
    assert missing['selection_status']=='no_support' and missing['selected'] is None


def test_godin_constant_and_symmetric_time_support():
    t=np.arange(0,10*86400,900,dtype=float)
    ft,q=run.godin(t,np.full(len(t),123.))
    assert ft[0]==35*3600 and ft[-1]==t[::4][-36]
    np.testing.assert_allclose(q,123.,rtol=0,atol=1e-12)


def test_godin_does_not_hide_missing_nonhourly_native_knots():
    t=np.arange(0,10*86400,900,dtype=float)
    q=np.ones(len(t)); q[401]=np.nan
    ft,filtered=run.godin(t,q)
    assert np.isnan(filtered[(ft>=66*3600)&(ft<=136*3600)]).all()
    assert np.isfinite(filtered[ft>137*3600]).all()


def test_same_support_scores_keep_signed_volume_and_censor_gapped_timing():
    t=np.arange(8,dtype=float)*900
    observed=np.arange(8,dtype=float)*10
    predictions={'a':observed+1,'b':observed.copy()};predictions['b'][3]=np.nan
    result=run.scores(t,observed,predictions,0,7200,0,900)
    assert result['common_samples']==7
    assert all(x['pairs']==7 for x in result['scores'].values())
    assert result['scores']['a']['signed_volume_error_covered_m3']==pytest.approx(4500.)
    assert result['scores']['a']['peak_error_hours'] is None


def test_attribution_changes_only_declared_anchor():
    original={'persistence':np.array([1.]),'existing_zero_transit_anchored':np.array([2.]),
        'existing_central_transit_anchored':np.array([3.]),'upstream_translation_absolute':np.array([4.]),
        'upstream_storage_absolute':np.array([5.])}
    out=run.alternatives(original,7.)
    assert len(out)==8
    assert out['old_central_transit_absolute'][0]==-4
    assert out['new_translation_anchored'][0]==11
    assert out['new_storage_anchored'][0]==12


def test_apparent_wave_lag_is_not_filled_when_peak_is_censored():
    t=np.arange(14*24,dtype=float)*3600
    up=100+50*np.exp(-((t/3600-100)/20)**2)
    down=100+50*np.exp(-((t/3600-112)/20)**2)
    a=run.apparent_wave_lag(t,up,down,0,14*86400,100,100)
    assert a['apparent_peak_lag_hours']==12
    down[50]=np.nan
    b=run.apparent_wave_lag(t,up,down,0,14*86400,100,100)
    assert b['apparent_peak_lag_hours'] is None
