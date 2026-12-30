"""Direction, gap and alignment stress checks on invented profiles."""

import current
import numpy as np
import vertical


def test_flood_positive_does_not_reverse_ebb():
    pair = np.array([[-0.1, -0.3], [0.15, 0.25], [np.nan, 1.0]])
    mask = np.ones(len(pair), dtype=bool)
    for sign, ratio in ((1, 0.75), (-1, 0.5)):
        x = current.measures(pair, mask, sign, 0.02)
        assert x["n"] == 1
        np.testing.assert_allclose(x["lower_over_mean"], ratio)


def test_no_direct_turns_across_gap_or_slack():
    pair = np.array([[0.2, 0.2], [0.2, 0.2], [-0.2, 0.2], [-0.2, -0.2], [-0.2, -0.2]])
    assert current.reversal(pair, -1)["lower_first_median_minutes"] == 15.0
    for value in (np.nan, -0.001):
        pair[2:, 0] = value
        assert current.reversal(pair, -1)["matched"] == 0


def test_exclude_incomplete_excursion_and_unsupported_month():
    pair = np.array([[-1.0, -1.0], [1.0, 1.0], [0.5, 0.1], [-0.1, -0.1]])
    assert current.displacements(pair, 1)["median_lower_m"] == 1350
    pair[-1, :] = np.nan
    assert current.displacements(pair, 1) == {"complete": 0}
    assert not current.describe(pair, pair)["eligible"]


def test_profile_classes_separate_perturbation_and_shift():
    ec = np.array(
        [[100, 120], [100, 120], [100, 108], [100, 108], [100, np.nan]], float
    )
    temp = np.array([[20, 19], [20, 20], [20, 19], [20, 20], [20, 20]], float)
    np.testing.assert_array_equal(vertical.classes(ec, temp), [0, 1, 2, 3, -1])
    assert vertical.classes(ec, temp, 1)[0] == -1
    assert vertical.classes(ec, temp, -1)[-1] == -1
    ssc = np.array([[10, 15], [10, 12], [10, 8], [10, 10], [10, 11]], float)
    result = vertical.observed(ec, temp, ssc, np.array([1, 1, -1, -1, 1]))
    assert result["matched"] == 4
    assert result["enter"]["all"]["positive_robust"] == 1
    assert result["leave"]["all"]["positive"] == 0


def test_contrast_sign_is_not_an_error_score():
    y = np.array([[100, 150], [1, 2], [3, 3]], float)
    z = np.array([[0, 50], [2, 1], [30, 30]], float)
    row = vertical.score(z, y)
    assert row["correct"] == 2
    np.testing.assert_allclose(row["mae"], 2 / 3)


def test_unlabelled_sensor_cannot_define_stratification():
    sensors = {
        "C": {
            "labels": {
                "A": {"sublocation_identifier": "LOWER-4 FT FROM BED"},
                "B": {"sublocation_identifier": None},
            }
        }
    }
    aligned, supported = current.vertical_contrast(
        sensors, "C", np.array([[100.0, 70.0]])
    )
    assert not supported
    assert np.isnan(aligned).all()
