"""Scientific invariants for measurement sensitivities, independent of a data fit."""
import importlib.util
from pathlib import Path
import pytest

path=Path(__file__).resolve().parents[2]/'tools/validation/river_measurement_audit/model.py'
spec=importlib.util.spec_from_file_location('measurement_audit_model',path)
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def test_reverse_flow_absolute_volume_and_knots():
    out=m.integrate([0,5,10],[2,-2,2],6,[(0,10)])[0]
    assert out['signed_m3']==pytest.approx(0)
    assert out['absolute_m3']==pytest.approx(10)
    split=m.integrate([0,5,10],[2,-2,2],6,[(0,5),(5,10)])
    assert sum(x['absolute_m3'] for x in split)==out['absolute_m3']


def test_gaps_never_become_supported_even_exact_endpoints():
    assert m.integrate([0,20],[1,1],10,[(0,20)])[0]['signed_m3'] is None
    assert m.integrate([0,5,10],[1,float('nan'),1],6,[(0,10)])[0]['signed_m3'] is None
    assert m.integrate([0,20],[1,1],10,[(5,10)])[0]['signed_m3'] is None


def test_clock_shift_direction_and_common_interval_identity():
    times=[0,5,10,15,20]
    values=[0,5,10,15,20]
    zero=m.integrate(times,values,6,[(5,10)])[0]['signed_m3']
    late=m.integrate(times,values,6,[(5,10)],shift=5)[0]['signed_m3']
    assert zero==pytest.approx(37.5)
    assert late==pytest.approx(12.5)


def test_signed_error_envelope_not_rss_or_residual_closing_fit():
    signed={'in':100,'out':150,'reverse':-10}
    absolute={'in':100,'out':150,'reverse':30}
    coefficients={'in':1,'out':-1,'reverse':1}
    x=m.error_envelopes(signed,absolute,coefficients,[.1])
    assert x['residual_m3']==-60
    assert x['cases'][0]['residual_lower_m3']==-88
    assert x['cases'][0]['residual_upper_m3']==-32
    assert x['single_source_multiplicative_change_needed_to_close']['out']==-.4
    assert x['single_source_nonnegative_multiplier_feasible']['out']
    assert not x['single_source_nonnegative_multiplier_feasible']['reverse']
    assert signed['out']==150
    with pytest.raises(ValueError):
        m.error_envelopes({'a':2},{'a':1},{'a':1},[.1])


def test_field_visit_requires_explicit_time_identity_and_quality():
    row={'monitoring_location_id':'USGS-1','parameter_code':'00060','reading_type':'Discharge',
         'unit_of_measure':'ft^3/s','qualifier':None,'time_of_day':'12:00:00',
         'field_visit_id':'visit','value':'3'}
    assert m.visit_gate(row,'1') is None
    assert m.visit_gate(row|{'time_of_day':None},'1')=='missing_clock_or_visit_identity'
    assert m.visit_gate(row|{'qualifier':'estimated'},'1')=='qualified_measurement'
    assert m.visit_gate(row|{'reading_type':'ReferencePrimary'},'1')=='not_discharge_measurement'


def test_repeated_visit_measurements_keep_explicit_times_without_averaging():
    a={'field_visit_id':'visit','time':'2026-04-23T19:16:20+00:00','parameter_code':'00060','reading_type':'Discharge'}
    b=a|{'time':'2026-04-23T19:56:32+00:00'}
    counts=m.discharge_identity_counts([a,b])
    assert counts['visit',a['time']]==counts['visit',b['time']]==1
    counts=m.discharge_identity_counts([a,a,b])
    assert counts['visit',a['time']]==2
    assert counts['visit',b['time']]==1
