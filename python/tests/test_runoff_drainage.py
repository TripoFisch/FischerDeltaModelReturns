"""Drainage and delayed return conserve water and use no scored future truth."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parents[2] / 'tools/validation/runoff_drainage'
spec = importlib.util.spec_from_file_location('test_drainage_model', HERE / 'model.py')
model = importlib.util.module_from_spec(spec)
spec.loader.exec_module(model)


def test_dry_soil_drains_above_field_capacity_but_tension_water_stays():
    end, flux = model.soil_step(np.array([80., 40.]), np.array([50., 50.]), np.array([100., 100.]),
                               np.array([10., 10.]), 0., 0.)
    assert end[0] == pytest.approx(50 + 30 * np.exp(-.2))
    assert end[1] == 40 and flux['drainage_mm'][1] == 0
    assert flux['drainage_mm'][0] == pytest.approx(80 - end[0])


def test_exact_solution_handles_saturation_and_exhausted_evaporation():
    end, flux = model.soil_step(np.array([0.]), np.array([0.]), np.array([100.]), np.array([10.]), 20., 0., dt=10.)
    assert end[0] == 100
    assert flux['runoff_mm'][0] == pytest.approx((10 - np.log(2) / .1) * 10)
    empty, dry = model.soil_step(np.array([0.]), np.array([50.]), np.array([100.]), np.array([10.]), 1., 10.)
    assert empty[0] == 0 and dry['et_mm'][0] == 1
    assert dry['drainage_mm'][0] == 0


@pytest.mark.parametrize('rain,pet', [(0., 0.), (0., 150.), (5., 10.), (50., 50.), (200., 0.)])
def test_exact_uniform_forcing_solution_is_invariant_to_time_subdivision(rain, pet):
    s = np.array([0., 25., 50., 75., 100.])
    f, c, k = np.full(5, 50.), np.full(5, 100.), np.array([0., 1., 10., 100., 1000.])
    end, flux = model.soil_step(s, f, c, k, rain, pet)
    split = s.copy()
    totals = {key: np.zeros(5) for key in flux}
    for _ in range(20):
        split, part = model.soil_step(split, f, c, k, rain, pet, dt=.05)
        for key in part:
            totals[key] += part[key]
    np.testing.assert_allclose(end, split, rtol=0, atol=1e-10)
    for key in flux:
        np.testing.assert_allclose(flux[key], totals[key], rtol=0, atol=1e-10)
        assert np.min(flux[key]) >= -1e-10


def test_groundwater_return_is_delayed_and_cannot_exceed_recharge_plus_initial_water():
    q, storage, budget = model.reservoir([10., 0., 0., 0.], 2., 12.)
    assert q[0] < 1 and q[1] > 0
    assert q.sum() + storage[-1] == pytest.approx(12.)
    assert budget['residual_mm'] == pytest.approx(0., abs=1e-12)
    q, _, _ = model.reservoir([0.] * 24, 10., -24 / np.log(.95))
    assert q.sum() == pytest.approx(.5)


def test_missing_forcing_and_invalid_soil_or_reservoir_are_rejected():
    for args in [([0.], [50.], [100.], [10.], np.nan, 1.), ([150.], [50.], [100.], [10.], 1., 1.)]:
        with pytest.raises(ValueError):
            model.soil_step(*args)
    with pytest.raises(ValueError):
        model.reservoir([0., np.nan], 0., 10.)


def test_future_observed_flow_cannot_choose_initial_storage_or_case_predictions(tmp_path):
    spec = importlib.util.spec_from_file_location('test_drainage_run', HERE / 'run.py')
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    plan = json.loads((HERE / 'plan.json').read_bytes())
    start = 24 * 3600
    profile = {'weight': .8, 'depth_mm': 1000., 'theta_wilting': .1, 'theta_field_capacity': .3,
               'theta_saturation': .5, 'k_low_mm_h': 1., 'k_representative_mm_h': 5., 'k_high_mm_h': 10.}
    data = {'plan_sha256': runner.sha(HERE / 'plan.json'), 'nwm_rows_m3s': [], 'nwm_source_vintage': 'none',
            'coverage_audit': {}, 'soils': {'profiles': [profile], 'unsupported_fraction': .2},
            'gauge_rows_cfs': [{'t': t, 'value': 1., 'qualifier': None} for t in range(0, start + 6 * 3600, 900)],
            'windows': [{'name': 'x', 'classification': 'test', 'start': start, 'spin_start': 0,
                         'end': start + 6 * 3600, 'requested_end': start + 6 * 3600,
                         'rain_mm': [0.] * 24 + [80.] * 6, 'pet_mm': [0.] * 30, 'forcing_tail_excluded_hours': 0}]}
    path = tmp_path / 'input.json'
    path.write_text(json.dumps(data))
    runner.run(path, HERE / 'plan.json', tmp_path / 'first')
    for row in data['gauge_rows_cfs']:
        if row['t'] >= start:
            row['value'] = 1000.
    path.write_text(json.dumps(data))
    runner.run(path, HERE / 'plan.json', tmp_path / 'second')
    with np.load(tmp_path / 'first/trajectories.npz') as first, np.load(tmp_path / 'second/trajectories.npz') as second:
        assert not np.array_equal(first['x__observed'], second['x__observed'])
        for key in first.files:
            if key != 'x__observed':
                np.testing.assert_array_equal(first[key], second[key])
    primary = json.loads((tmp_path / 'first/results.json').read_bytes())['windows']['x']
    groundwater = primary['water_accounting'][plan['primary_case']]['groundwater_evaluation']
    assert groundwater['initial_stored_mm'] == pytest.approx(.028316846592 * 3600 * groundwater['tau_hours'] / (842.9 * 1000))


def test_soil_audit_uses_unique_component_keys_when_names_repeat(tmp_path):
    spec = importlib.util.spec_from_file_location('test_drainage_prepare', HERE / 'prepare.py')
    prepare = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(prepare)
    source = tmp_path / 'ssurgo'
    source.mkdir()
    (source / 'components.json').write_text(json.dumps({'Table': [['mukey', 'cokey', 'compname', 'comppct_r'],
        ['m', 'missing', 'Same name', 20], ['m', 'supported', 'Same name', 80]]}))
    (source / 'horizons.json').write_text(json.dumps({'Table': [['cokey'], ['supported']]}))
    (source / 'summary.json').write_text(json.dumps({'point_count': 1, 'point_map_rows': [{'point_id': 0, 'mukey': 'm'}]}))
    data = {'soils': {'unsupported': [{'mukey': 'm', 'component': 'Same name', 'weight': .2}], 'profiles': []}}
    audit = prepare.audit(data, tmp_path)
    assert audit['unsupported_area_without_horizon_rows_fraction'] == pytest.approx(.2)
