from dataclasses import replace
import math

import pytest

from fdmr_geo.elevation import DatumTransform, Level, VerticalReference, difference, surface_slope, transform


REF = VerticalReference("national-height", "national", realization="survey-v1", epoch="2020", tide_system="zero")


def level(value=3.0, **kw):
    return replace(Level(value, "m", REF, 100, 100, "surveyed-section-A", "good", "raw-sha256:test", .1), **kw)


def test_lake_at_rest_reverse_slope_and_reference_covariance():
    assert surface_slope(level(), level(), 1000, path_evidence="survey")['slope'] == 0
    got = surface_slope(level(2), level(3), 1000, path_evidence="survey", covariance_m2=.01)
    assert got['slope'] == -.001
    assert got['sigma_slope'] == pytest.approx(0, abs=1e-10)
    independent = difference(level(), level(2), covariance_m2=0)
    assert independent['sigma_m'] == pytest.approx(math.sqrt(.02))
    assert difference(level(), level(2))['sigma_m'] is None


@pytest.mark.parametrize('change,reason', [
    ({'reference': None}, 'a:unknown_vertical_reference'),
    ({'reference': VerticalReference('local-MLLW', 'station-B')}, 'different_vertical_references'),
    ({'unit': 'ft'}, 'a:non_si_height'),
    ({'quantity': 'gauge_height'}, 'a:not_absolute_height'),
    ({'value': float('nan')}, 'a:missing_or_nonfinite_value'),
    ({'quality': 'unknown'}, 'a:ineligible_quality'),
    ({'quality': 'suspect'}, 'a:ineligible_quality'),
    ({'end_utc': 160}, 'different_time_support'),
    ({'start_utc': float('inf'), 'end_utc': float('inf')}, 'a:invalid_utc_support'),
    ({'start_utc': True}, 'a:invalid_utc_support'),
    ({'support': 'different-section'}, 'different_spatial_support'),
    ({'sigma_m': -.1}, 'a:invalid_uncertainty'),
])
def test_invalid_comparisons_are_not_silently_scored(change, reason):
    got = difference(level(**change), level())
    assert not got['eligible'] and got['difference_m'] is None
    assert reason in got['reasons']


def test_suspect_secondary_view_and_impossible_covariance():
    assert difference(level(quality='suspect'), level(), allow_suspect=True)['eligible']
    assert not difference(level(), level(), covariance_m2=.02)['eligible']
    assert not surface_slope(level(), level(), -100, path_evidence='survey')['eligible']
    assert not surface_slope(level(), level(), 100, path_evidence='')['eligible']


def test_transformation_is_local_dated_sourced_and_keeps_unknown_error_unknown():
    target = VerticalReference('target-height', 'national')
    tie = DatumTransform(REF, target, .5, .2, 'surveyed-section-A', 0, 200, 'surveyed-tie')
    out = transform(level(), tie)
    assert out.value == 3.5 and out.reference == target and out.sigma_m is None
    assert transform(level(), tie, covariance_m2=0).sigma_m == pytest.approx(math.sqrt(.05))
    for bad in (replace(tie, valid_to_utc=99), replace(tie, support='other'), replace(tie, evidence='')):
        with pytest.raises(ValueError):
            transform(level(), bad)


def test_identical_nominal_references_disclose_missing_realization():
    a = level(reference=VerticalReference('national-height', 'national'))
    got = difference(a, a)
    assert got['eligible'] and got['reference_attributes_unspecified'] == ['realization', 'epoch', 'tide_system']


@pytest.mark.parametrize('start,end', [
    (float('-inf'), float('inf')), (float('nan'), 200), (0, float('nan')),
    (0.5, 200), (0, 200.5), (0.0, 200), (False, 200), (0, True),
    ('0', 200), (0, None), (200, 0),
])
def test_transformation_requires_ordered_integer_utc_validity(start, end):
    tie = DatumTransform(REF, REF, .5, .2, 'surveyed-section-A', start, end, 'surveyed-tie')
    with pytest.raises(ValueError, match='UTC validity'):
        transform(level(), tie)


def test_transformation_accepts_exact_inclusive_integer_validity():
    tie = DatumTransform(REF, REF, .5, .2, 'surveyed-section-A', 100, 100, 'surveyed-tie')
    assert transform(level(), tie).value == 3.5
