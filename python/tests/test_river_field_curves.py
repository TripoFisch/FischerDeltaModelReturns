import importlib.util
from pathlib import Path

import numpy as np
import pytest


def module():
    path = Path(__file__).resolve().parents[2] / 'tools/validation/river_hydrograph/field_curves.py'
    spec = importlib.util.spec_from_file_location('river_field_curves_test', path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def test_piecewise_linear_sampler_preserves_triangle_without_point_mass_bias():
    m = module()
    samples = m.sample_curve([0, 1, 2], [0, 1, 0], 10000, 42)
    assert samples.mean() == pytest.approx(1, abs=.0001)
    np.testing.assert_allclose(m.curve_cdf([0, 1, 2], [0, 1, 0], [0, .5, 1, 1.5, 2]), [0, .125, .5, .875, 1])
    assert np.max(np.abs(m.curve_cdf([0, 1, 2], [0, 1, 0], samples) - np.arange(10000) / 10000)) < 1 / 10000


def test_curve_moments_integrate_between_samples_not_only_at_knots():
    m = module()
    mean, sd = m.curve_moments([0, 1, 2], [0, 1, 0])
    assert mean == pytest.approx(1)
    assert sd == pytest.approx(np.sqrt(1 / 6))
    mean, sd = m.curve_moments([100, 101, 103], [0, 1, 0])
    assert mean == pytest.approx(100 + 4 / 3)
    assert sd == pytest.approx(np.sqrt(7 / 18))


def test_outside_window_and_censored_mass_never_renormalized():
    m = module()
    report, (_, predicted, _) = m.full_mass_summary([0, 2, 3, 5, np.nan], [1, 2, 3, 4], [0, 1, 1, 0])
    assert report['mass_fractions'] == {'before_observed_window': .2, 'within_observed_window': .4,
                                      'after_observed_window': .2, 'horizon_censored': .2}
    assert predicted.sum() == pytest.approx(.8)
    assert report['full_released_mass_quantiles']['p95_hours_since_injection'] is None
    assert report['full_cdf_wasserstein_hours'] is None
    assert report['full_histogram_l1_distance'] is None
    assert report['centroid_error_hours'] is None


def test_full_mass_distance_detects_time_translation():
    m = module()
    samples = m.sample_curve([0, 1, 2], [0, 1, 0], 10000, 42)
    report, _ = m.full_mass_summary(samples + 3, [0, 1, 2], [0, 1, 0])
    assert report['full_cdf_wasserstein_hours'] == pytest.approx(3, abs=.001)
    assert report['mass_fractions']['after_observed_window'] == 1
    assert report['full_histogram_l1_distance'] == pytest.approx(2)


def test_invalid_density_is_not_silently_clipped():
    m = module()
    with pytest.raises(ValueError):
        m.sample_curve([0, 1], [0, -1], 10, 0)


def test_all_censored_has_no_invented_arrival_peak_or_quantile():
    m = module()
    report, _ = m.full_mass_summary([np.nan, np.nan], [0, 1, 2], [0, 1, 0])
    assert report['mass_fractions']['horizon_censored'] == 1
    assert report['predicted_peak_hour'] is None
    assert report['full_histogram_l1_distance'] is None
    assert report['arrived_subdistribution_histogram_l1_distance'] == pytest.approx(1)
    assert all(t is None for t in report['full_released_mass_quantiles'].values())


def test_routing_retains_censored_parcels_at_later_sites():
    m = module()

    class Engine:
        calls = 0

        @staticmethod
        def transverse_mixings(*args):
            return [1.]

        @staticmethod
        def shear_velocity(*args):
            return 1.

        def reach_arrivals(self, times, *args):
            self.calls += 1
            if self.calls == 1:
                assert len(times) == 3
                return [4000., np.nan, 5000.]
            assert len(times) == 2
            return [6000., 7000.]

    case = {'case': 1, 'sites': [{'site': k, 'time_hours': [0, 1, 2], 'conservative_ppb': [0, 1, 0],
                               'distance_miles': k, 'centroid_hours': k} for k in (1, 2, 3)]}
    hyd = [{'case': 1, 'site': k, 'slope': 1., 'measured': {'B': 10, 'D': 2, 'V': 1}} for k in (1, 2, 3)]
    result, _ = m.route(case, hyd, [1, 2, 3], 'measured_bridge_velocity', parcels=3,
                        dt_seconds=300, seed=1, horizon_days=1, engine=Engine())
    assert result[2].shape == result[3].shape == (3,)
    assert np.isnan(result[2][1]) and np.isnan(result[3][1])
    assert result[3][0] == 6000 / 3600
