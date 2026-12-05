"""Conservative diagnostic support and independently checked energy constraints."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parents[2] / 'tools/validation/river_budget_attribution'
spec=importlib.util.spec_from_file_location('attribution_diagnostics_test',HERE/'diagnostics.py')
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


def test_specific_energy_capacity_is_upper_envelope_over_all_depths():
    energy,width=2.,10.
    depths=np.linspace(.001,energy,10001)
    possible=width*depths*np.sqrt(2*m.G*(energy-depths))
    limit=m.open_notch_envelope(energy,width)
    assert np.max(possible)<=limit
    assert limit-np.max(possible)<1e-5
    assert m.required_notch_head(limit,width)==pytest.approx(energy)
    assert m.open_notch_envelope(-1,width)==0


def test_stage_gaps_cannot_be_bridged_or_compared_on_different_support():
    s=m.bypass.ledger.Series(np.array([0.,450.,900.,1350.,1800.]),np.array([3.,np.nan,2.,1.5,1.]),1350.)
    report=m.matched_stages([[0.,900.],[900.,1800.]],{'stage':s})['stage']
    assert report['covered_hours']==.25
    assert report['signed_stage_change_on_ledger_mask_m'] is None
    assert report['signed_stage_change_on_available_subset_m']==-1


def test_mask_identity_rejects_equal_duration_but_different_time_intervals():
    row={'covered_intervals_utc_seconds':[[0,900]],'covered_hours':.25}
    event={'budget':{'all_cases_matched_to_bsl':{'sutter_upstream_boundary':row,'colusa_big_notch':row}}}
    old={'covered_intervals_utc_seconds':[[900,1800]],'covered_hours':.25}
    with pytest.raises(ValueError,match='Identical'):
        m.combine_storage(event,old)
