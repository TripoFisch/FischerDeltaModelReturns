"""The field harness must not reset lateral state when splitting a uniform river."""
import importlib.util
from pathlib import Path
import sys

import numpy as np
import pytest

fdmr = pytest.importorskip('fdmr_py')


def module():
    folder = Path(__file__).resolve().parents[2] / 'tools/validation/river_hydrograph'
    sys.path.insert(0, str(folder))
    try:
        spec = importlib.util.spec_from_file_location('persistent_curves', folder / 'persistent_curves.py')
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m
    finally:
        sys.path.pop(0)


def test_uniform_reach_subdivision_does_not_change_native_arrivals(tmp_path):
    common = {'velocity_m_s': 1.0, 'width_m': 20.0, 'depth_m': 2.0,
              'lateral_mixing_m2s': 0.5, 'storage_ratio': 0.0}
    split = [dict(common, length_m=500.0, to_site=2), dict(common, length_m=500.0, to_site=3)]
    whole = [dict(common, length_m=1000.0, to_site=3)]
    kwargs = dict(dt_seconds=20, seed=19, horizon=4000, engine=fdmr, scratch=tmp_path)
    releases = np.zeros(200)
    a, ba = module().persistent(split, releases, **kwargs)
    b, bb = module().persistent(whole, releases, **kwargs)
    np.testing.assert_array_equal(a[3], b[3])
    assert ba[3]['outflow_mass'] == pytest.approx(1.0)
    assert abs(ba[3]['residual']) < 1e-12


def test_native_replay_retains_censored_mass(tmp_path):
    segment = {'velocity_m_s': 0.1, 'width_m': 20.0, 'depth_m': 2.0,
               'lateral_mixing_m2s': 0.5, 'storage_ratio': 0.0, 'length_m': 10000.0, 'to_site': 2}
    arrival, budget = module().persistent([segment], np.zeros(20), dt_seconds=20, seed=19,
                                          horizon=200, engine=fdmr, scratch=tmp_path)
    assert np.isnan(arrival[2]).all()
    assert budget[2]['mass_balance']['in_water'] == pytest.approx(1.0)
    assert budget[2]['outflow_mass'] == 0.0
