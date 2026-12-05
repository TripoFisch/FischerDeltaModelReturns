"""Unknown managed water must not silently become zero or an inferred return."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

P = Path(__file__).resolve().parents[2]/'tools/validation/sacramento_storage_operations/model.py'
spec = importlib.util.spec_from_file_location('storage_operations_test_model', P)
model = importlib.util.module_from_spec(spec)
spec.loader.exec_module(model)


def row(value=10, flag=None, **kw):
    return {'stationId':'SBC','SENSOR_NUM':41,'durCode':'D','units':'CFS',
            'date':'2026-11-20 00:00','value':value,'dataFlag':flag,**kw}


def test_missing_and_conflict_are_unknown():
    values,quality = model.daily_series([row(-9999)],'SBC')
    t = next(iter(values))
    assert values[t] is None and quality['valid_days']==0
    out = model.allocate(values,[(t,t+86400)])
    assert not out['complete'] and out['totals'] is None
    assert out['known_day_totals_only']['upper_m3']==0
    values,quality = model.daily_series([row(10),row(11)],'SBC')
    assert values[t] is None and quality['conflicting_days']==1


def test_partial_day_bound_and_nonoverlap():
    t=8*3600
    out=model.allocate({t:240.},[(t,t+3600),(t+7200,t+10800)])
    assert out['totals']=={'lower_m3':0.,'upper_m3':240.,'uniform_m3':20.}
    with pytest.raises(ValueError,match='nonoverlapping'):
        model.allocate({t:240.},[(t,t+10),(t+5,t+15)])


def test_full_day_pieces_equal_volume():
    t=8*3600
    out=model.allocate({t:240.},[(t,t+3600),(t+3600,t+86400)])
    assert out['totals']=={'lower_m3':240.,'upper_m3':240.,'uniform_m3':240.}


def test_all_clock_cases_retained_and_unknown_delivery():
    t=8*3600
    result=model.capacity({'SBC':{t-86400:100.,t:200.,t+86400:300.}},[(t,t+86400)])
    assert result['source_allocation_envelope_m3']=={'minimum':100.,'maximum':300.}
    assert result['below_bsl_delivery_minimum_m3']==0.
    assert not result['below_bsl_delivery_measured']
    assert set(result['joint_cases'])=={'-1','0','1'}


def test_identity_flags_negative_and_clock_gates():
    for bad in (row(units='AF'),row(durCode='E'),row(date='2026-11-20 23:59')):
        with pytest.raises(ValueError):
            model.daily_series([bad],'SBC')
    for bad in (row(-1),row(10,'ESTIMATED')):
        values,_=model.daily_series([bad],'SBC')
        assert next(iter(values.values())) is None
    with pytest.raises(ValueError,match='fixed-PST'):
        model.allocate({0:1.},[(0,100)])


def test_known_subset_cannot_be_complete_total():
    t=8*3600
    out=model.allocate({t:100.},[(t,t+2*86400)])
    assert out['known_day_totals_only']['upper_m3']==100.
    assert out['totals'] is None and out['missing_days']==1


def storage_runner():
    spec = importlib.util.spec_from_file_location('storage_operations_test_run',P.with_name('run.py'))
    runner = importlib.util.module_from_spec(spec)
    previous = sys.modules.get('model')
    sys.modules['model'] = model
    try:
        spec.loader.exec_module(runner)
    finally:
        if previous is None:
            del sys.modules['model']
        else:
            sys.modules['model'] = previous
    return runner


def test_missing_stage_blocks_original_mask_instead_of_improving_support():
    runner=storage_runner()
    stages={site:runner.storage.ledger.Series(np.array([0.,900.,1800.]),
        np.array([1.,2.,np.nan]),1350.) for site in runner.storage.SITES}
    out=runner.storage_result([[0.,900.],[900.,1800.]],stages,{}, {}, {})
    assert not out['original_mask_retained'] and out['cases']=={}
    assert out['original_hours']==.5 and out['stage_supported_hours']==.25


def test_falling_mainstem_storage_correct_sign_and_exterior_cancellation():
    runner=storage_runner()
    stages={site:runner.storage.ledger.Series(np.array([0.,900.]),np.array([2.,1.]),1350.)
            for site in runner.storage.SITES}
    widths={'width_median':{site:10. for site in runner.storage.SITES}}
    lengths={reach:100. for reach in runner.storage.REACHES}
    old={'changed_residual_m3':{'wilkins_verona':-2000.,'verona_freeport':-3000.,'wilkins_freeport':-5000.}}
    out=runner.storage_result([[0.,900.]],stages,widths,lengths,old)
    case=out['cases']['width_median']
    assert case['storage_change_m3']['wilkins_verona']==pytest.approx(-1000.)
    assert case['unresolved_residual_m3']['wilkins_verona']==pytest.approx(-1000.)
    assert case['unresolved_residual_m3']['wilkins_freeport']==pytest.approx(-3000.)
    assert case['exterior_cancellation_error_m3']==pytest.approx(0.,abs=1e-9)
