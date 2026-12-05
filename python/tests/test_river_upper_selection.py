"""Upper pulses must be selected by inflow, with strict source support/exclusion."""
import importlib.util
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parents[2] / 'tools/validation/river_independent'
sys.path.insert(0, str(HERE))
try:
    spec = importlib.util.spec_from_file_location('test_upper_selector', HERE / 'upper_select.py')
    upper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(upper)
finally:
    sys.path.pop(0)


def fixture():
    t = np.arange(0, 35 * 86400, 900, dtype=float)
    days = t / 86400 - 15
    flow = 100 + 100 * np.maximum(0, 1 - np.abs(days - 4) / 3)
    sampled = {'11390500': flow, 'feather_below_yuba': np.ones(len(t)),
               'bear': np.ones(len(t)), '11425500': np.ones(len(t))}
    cohort = {'name': 'test', 'first_origin_utc': '1970-01-16T00:00:00Z', 'last_origin_utc': '1970-01-18T00:00:00Z'}
    plan = {'step_s': 900, 'score_days': 14, 'coverage_history_days': 7, 'filter_padding_days': 2,
            'minimum_primary_coverage': 1.0, 'pulse_minimum_m3s': 20, 'pulse_minimum_fraction': .1,
            'upstream': '11390500', 'coverage_stations': list(sampled), 'excluded_score_intervals_utc': []}
    return t, sampled, plan, cohort


def test_upper_selection_ignores_target_amplitude_and_other_inflow_amplitudes():
    t, sampled, plan, cohort = fixture()
    first = upper.upper_choose(t, sampled, plan, cohort)
    for name in ('11425500', 'feather_below_yuba', 'bear'):
        sampled[name] = 1e9 * np.sin(t)
    assert upper.upper_choose(t, sampled, plan, cohort) == first
    assert first['counts']['eligible_closed_pulses'] == 3


def test_upper_selection_rejects_any_preorigin_source_gap_or_scored_overlap():
    t, sampled, plan, cohort = fixture()
    # A single missing tributary knot in the shared7-day prehistory invalidates all3.
    sampled['bear'][np.flatnonzero(t == 14 * 86400)[0]] = np.nan
    result = upper.upper_choose(t, sampled, plan, cohort)
    assert result['selected'] is None
    assert result['counts']['nonoverlapping_pulses_any_coverage'] == 3
    sampled['bear'][:] = 1
    plan['excluded_score_intervals_utc'] = [['1970-01-20T00:00:00Z', '1970-01-21T00:00:00Z']]
    result = upper.upper_choose(t, sampled, plan, cohort)
    assert result['selected'] is None and result['counts']['score_overlap_excluded'] == 3
    # Touching end/start is not overlap; no post-exclusion score knot is reused.
    plan['excluded_score_intervals_utc'] = [['1970-01-01T00:00:00Z', '1970-01-16T00:00:00Z']]
    assert upper.upper_choose(t, sampled, plan, cohort)['selected'] is not None
