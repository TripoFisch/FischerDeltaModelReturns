"""Conditional gap intervals must be causal, ordered and conservative."""
import importlib.util
from pathlib import Path
import sys

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


support = load('test_river_interval_state', ROOT / 'tools/validation/river_support/interval_state.py')
model = load('test_support_exact_cascade', ROOT / 'tools/validation/river_causal/model.py')


def test_no_gap_matches_original_exact_storage_and_collapses_interval():
    t = np.arange(0, 50000, 100, dtype=float)
    components = {'main': 100 + 10 * np.sin(t / 3000), 'tributary': np.full(len(t), 5.)}
    expected, _ = model.cascade(t, np.column_stack(list(components.values())), [900, 600])
    out, _, _, _, report = support.propagate(t, components, {'main': 300., 'tributary': 20.},
        {'main': 0, 'tributary': 1}, [900, 600], model.cascade)
    for value in out.values():
        np.testing.assert_allclose(value, expected, rtol=0, atol=0, equal_nan=True)
    assert report['budgets']['point']['contiguous_blocks'] == 1


def test_missing_source_bounds_contain_known_truth_and_keep_state_memory():
    t = np.arange(0, 60000, 100, dtype=float)
    original = {'main': np.full(len(t), 100.), 'tributary': 5 + 2 * np.sin(t / 3000)}
    truth, _ = model.cascade(t, np.column_stack(list(original.values())), [900, 600])
    missing = {n: v.copy() for n, v in original.items()}
    missing['tributary'][200:240] = np.nan
    out, _, _, _, report = support.propagate(t, missing, {'main': 300., 'tributary': 20.},
        {'main': 0, 'tributary': 1}, [900, 600], model.cascade)
    finite = np.isfinite(truth)
    assert np.all(out['lower'][finite] <= truth[finite] + 1e-9)
    assert np.all(truth[finite] <= out['upper'][finite] + 1e-9)
    assert out['upper'][240, -1] - out['lower'][240, -1] > 1
    assert out['upper'][-1, -1] - out['lower'][-1, -1] < 1e-8
    for budget in report['budgets'].values():
        assert budget['contiguous_blocks'] == 1
        assert budget['max_exterior_interval_conservation_error_m3'] < 1e-7


def test_gap_history_is_prefix_causal_and_does_not_replace_known_high_flow():
    observed = {'source': np.array([3., np.nan, 9., np.nan, 20.])}
    fields, _, _, first = support.histories(observed, {'source': 5.}, {'source': 0}, 1)
    assert first == 0
    np.testing.assert_equal(fields['point'][:, 0], [3., 3., 9., 9., 20.])
    np.testing.assert_equal(fields['upper'][:, 0], [3., 5., 9., 9., 20.])
    changed = {'source': np.array([3., np.nan, 900., np.nan, 2000.])}
    other, _, _, _ = support.histories(changed, {'source': 5.}, {'source': 0}, 1)
    for name in fields:
        np.testing.assert_equal(fields[name][:2], other[name][:2])
    with pytest.raises(ValueError, match='nonnegative'):
        support.histories({'source': np.array([-1., 2.])}, {'source': 5.}, {'source': 0}, 1)


def test_no_complete_initialization_stays_unknown_and_forcing_ledger_aggregates_once():
    fields, _, _, first = support.histories({'a': [np.nan, 2.], 'b': [3., np.nan]},
        {'a': 10., 'b': 20.}, {'a': 0, 'b': 0}, 1)
    assert first is None and all(np.isnan(v).all() for v in fields.values())
    fields, _, _, _ = support.histories({'a': [2., np.nan], 'b': [3., 4.]},
        {'a': 10., 'b': 20.}, {'a': 0, 'b': 0}, 1)
    assert fields['lower'][1, 0] == 4
    assert fields['point'][1, 0] == 6
    assert fields['upper'][1, 0] == 14
