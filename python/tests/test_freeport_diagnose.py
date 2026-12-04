import importlib.util
from pathlib import Path

import numpy as np
import pytest


def module():
    path = Path(__file__).resolve().parents[2] / 'tools/validation/river_budget/freeport_diagnose.py'
    spec = importlib.util.spec_from_file_location('freeport_diagnose_test', path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def test_local_gauge_offset_and_mainstem_delay_are_distinct_and_gap_safe():
    m = module()
    t = np.arange(10.)
    v = m.base.ledger.Series(t, t * 10, 1.5)
    a = m.base.ledger.Series(t, t, 1.5)
    means = {'11425500': 10, 'american': 1}
    c = {'mainstem_factor': 1, 'american_extra_factor': 1, 'anchored': True}
    got = m.local_prediction([4., 5.], 100, v, a, means, 2, 1, 2, c)
    np.testing.assert_equal(got, [110, 121])
    c['anchored'] = False
    np.testing.assert_equal(m.local_prediction([4.], 100, v, a, means, 2, 1, 2, c), [21])
    missing = m.base.ledger.Series([0, 1, 3, 4], [0, 1, 3, 4], 1.5)
    assert np.isnan(m.local_prediction([5.], 100, v, missing, means, 2, 1, 2, c)[0])


def test_adjacent_budgets_cancel_internal_gauge_on_exact_common_support():
    m = module()
    t = np.arange(6.) * 900
    q = {'11390500': 10, 'feather_below_yuba': 3, 'bear': 1, '11425500': 12, 'american': 2, '11447650': 13}
    s = {k: m.base.ledger.Series(t, np.full(6, v), 1350) for k, v in q.items()}
    s['11425500'] = m.base.ledger.Series(t, [12, 12, np.nan, 12, 12, 12], 1350)
    result = m.overlapping_budget(s, 0, 4500)
    assert result['covered_hours'] == .75
    assert result['mean_residual_m3s'] == {'wilkins_verona': 2, 'verona_freeport': 1, 'wilkins_freeport': 3}
    assert result['internal_boundary_cancellation_error_m3'] == pytest.approx(0)
    assert 'measured_inflow_volume_covered_m3' not in result


def test_no_common_support_does_not_invent_zero_storage():
    m = module()
    s = {k: m.base.ledger.Series([0, 900], [np.nan, np.nan], 1350)
         for k in ('11390500', 'feather_below_yuba', 'bear', '11425500', 'american', '11447650')}
    result = m.overlapping_budget(s, 0, 900)
    assert result['covered_hours'] == 0
    assert all(x is None for x in result['residual_m3'].values())
