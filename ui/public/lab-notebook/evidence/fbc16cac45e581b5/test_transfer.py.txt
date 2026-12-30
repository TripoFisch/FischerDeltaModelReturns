"""Independent controls for distributional and level updates."""

import numpy as np
import pytest

from level_shift import coincidence, decrease, front, apply as apply_level
from repeat_rank import aligned, apply as apply_rank, moving
from partition import fading
from grade_transfer import summary


def test_consensus_requires_the_same_direction():
    days = np.array([[2.0, -2.0, 1.0, -3.0], [3.0, -1.0, -1.0, 0.0]])
    np.testing.assert_array_equal(aligned(days), [2.0, -1.0, 0.0, 0.0])


def test_plateaus_and_tied_samples():
    pairs = [(np.arange(100.0), np.arange(100.0) ** 2)]
    np.testing.assert_array_equal(moving(pairs, np.ones(200)), 0.0)
    wave = np.tile([1.0, 3.0], 100)
    out = moving(pairs, wave)
    assert np.all(out[::2] == out[0]) and np.all(out[1::2] == out[1])


@pytest.mark.parametrize("fn", [apply_rank, apply_level])
def test_incomplete_newest_history_cannot_trigger_update(fn):
    y = np.full((673, 2), 20.0)
    y[-26:, 0] = np.nan
    y[-25:, 1] = np.nan
    raw = np.full((350, 2), 10.0)
    shift, valid = fading(y, raw)
    out, _ = fn(y, raw, shift, valid)
    for z in out.values():
        np.testing.assert_array_equal(z[:, 0], 0.0)
        np.testing.assert_array_equal(z[:, 1], 10.0)


def test_prior_missing_retains_uniform_shape():
    y = np.full((673, 1), np.nan)
    y[-100:, 0] = np.arange(100.0) * 2
    raw = np.arange(234.0)[:, None]
    out, _ = apply_rank(y, raw, *fading(y, raw))
    for v in out.values():
        np.testing.assert_array_equal(v, 49.5)


def test_reducing_a_mismatch_never_reverses_its_sign():
    assert front(-5.0, 3.0, 4.0) == -2.0
    assert front(-2.0, 3.0, 4.0) == 0.0
    assert front(-2.0, 3.0, -4.0) == -2.0
    assert front(1.0, 2.0, 3.0) == 1.0
    assert decrease(4.0, 7.0) == 0.0
    assert decrease(-8.0, 5.0) == -3.0


def test_identical_and_separated_distributions():
    z = np.arange(100.0)
    assert coincidence(z, z) == 1.0 and coincidence(z, z + 100.0) == 0.0
    assert coincidence(z * 0, z * 0) == 1.0


def test_drop_groups_before_averaging():
    out = summary(
        [
            dict(site=s, case=c, base=10.0, trial=y)
            for s, c, y in [("a", "x", 12.0), ("a", "y", 9.0), ("b", "y", 7.0)]
        ],
        ["trial"],
        "base",
    )
    assert out["trial"]["omit_site"] == [-3.0, 0.5]
    assert out["trial"]["omit_case"] == [-2.0, 2.0]
    assert out["trial"]["case_wins"] == 1
