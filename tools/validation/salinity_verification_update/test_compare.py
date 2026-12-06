import importlib.util
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).parent
spec = importlib.util.spec_from_file_location('salinity_vintage_compare', HERE / 'compare.py')
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)


def test_support_partition_covers_additions_exactly_and_keeps_losses():
    times = np.array([1, 2, 3])
    old = np.array([[1, 0], [1, 0], [0, 0]], bool)
    new = np.array([[1, 1], [0, 1], [1, 1]], bool)
    result = c.masks(old, new, times, 2)
    assert result['fixed_intersection'].sum() == result['lost'].sum() == 1
    assert result['new_sites:already_elapsed'].sum() == 2
    assert result['new_sites:newly_elapsed'].sum() == 1
    assert result['previous_sites:newly_elapsed'].sum() == 1
    assert result['previous_sites:already_elapsed'].sum() == 0


def test_rank_change_from_support_is_not_revision_or_prediction_change():
    times = np.array([1, 2])
    old_obs = np.array([[10., np.nan], [np.nan, np.nan]])
    new_obs = np.array([[10., 100.], [10., 100.]])
    old = np.isfinite(old_obs)
    new = np.isfinite(new_obs)
    predictions = {k: np.zeros((2, 2)) for k in (*c.PHYSICAL, *c.BASELINES)}
    predictions['free'][:] = [[12, 101], [12, 101]]
    predictions['preceding_25h_mean'][:] = [[10, 0], [10, 0]]
    before = {k: v.copy() for k, v in predictions.items()}
    result = c.compare_version(old_obs, new_obs, predictions, old, new, times, ['OBI', 'PCT'], 1)
    assert result['accepted_value_revisions_on_intersection'] == 0
    attribution = result['mae_change_attribution']['preceding_25h_mean']
    assert attribution['old_mae'] == 0 and attribution['new_mae'] == 50
    assert attribution['accepted_value_revision_effect'] == attribution['support_loss_effect'] == 0
    assert attribution['support_expansion_effect'] == 50
    for k in predictions:
        np.testing.assert_array_equal(before[k], predictions[k])


def test_accepted_revision_and_loss_attribution_closes():
    old_obs = np.array([[10.], [30.], [np.nan]])
    new_obs = np.array([[12.], [np.nan], [50.]])
    predictions = {k: np.zeros((3, 1)) for k in (*c.PHYSICAL, *c.BASELINES)}
    result = c.compare_version(old_obs, new_obs, predictions, np.isfinite(old_obs), np.isfinite(new_obs), np.array([1, 2, 3]), ['OBI'], 2)
    a = result['mae_change_attribution']['free']
    assert a == {'old_mae': 20., 'new_mae': 31., 'total_change': 11., 'support_loss_effect': -10.,
                 'accepted_value_revision_effect': 2., 'support_expansion_effect': 19.}
    assert result['accepted_value_revisions_on_intersection'] == 1


def test_source_flag_qa_revision_is_separate_from_receipt_time():
    old = [{'site': 'PCT', 't': 1, 'value': -9999., 'flag': ' ', 'obsDate': 'date', 'decision': 'missing_or_out_of_range', 'received_at': 2}]
    new = [dict(old[0], value=100., decision='accepted', received_at=3)]
    changes = c.normalized_changes(old, new)
    assert len(changes) == 1 and changes[0]['kind'] == 'changed_row'
    assert changes[0]['older'][0]['value'] == -9999.
    assert not c.normalized_changes(new, [dict(new[0], received_at=4)])


def test_no_common_intersection_has_no_spurious_attribution():
    old_obs = np.array([[10.], [np.nan]])
    new_obs = np.array([[np.nan], [20.]])
    predictions = {k: np.zeros((2, 1)) for k in (*c.PHYSICAL, *c.BASELINES)}
    result = c.compare_version(old_obs, new_obs, predictions, np.isfinite(old_obs), np.isfinite(new_obs), np.array([1, 2]), ['OBI'], 1)
    assert result['mae_change_attribution'] == {}
    assert result['panels']['fixed_intersection']['all']['scores'] == {}
    with pytest.raises(ValueError, match='nonfinite'):
        c.metric(old_obs, predictions['free'], np.ones((2, 1), bool))
