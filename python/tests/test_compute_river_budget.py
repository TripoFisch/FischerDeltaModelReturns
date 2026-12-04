import copy
import json
import sqlite3

import numpy as np
import pytest

from fdmr_runner import compute_jobs as jobs
from fdmr_runner import compute_river_budget as budget


@pytest.fixture
def staged(tmp_path):
    region, data = tmp_path / "region", tmp_path / "data"
    region.mkdir()
    (region / "region.toml").write_text('id="test"\n')
    (region / "river.json").write_text('{}')
    for name in (*jobs.DATA_FILES, *budget.EXTRA_FILES):
        path = data / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if path.suffix == ".sqlite":
            with sqlite3.connect(path) as db:
                db.executescript('CREATE TABLE series(id,source,site,parameter); '
                    'CREATE TABLE obs(series_id,t,value,qualifier); '
                    'CREATE TABLE channel_measurements(source,site,t,flow,area,width,velocity);')
        else:
            path.write_text('{}' if path.suffix == '.json' else 'site,time_utc,qualifier\n')
    plan = tmp_path / 'plan.toml'
    plan.write_text('schema=1\nmeasurements_file="tributary_measurements.json"\n'
                    f'measurements_sha256="{jobs._sha(data / "tributary_measurements.json")}"\n')
    return region, data, plan


def prepare(tmp_path, staged, kind='river-budget'):
    region, data, plan = staged
    root = tmp_path / 'payload'
    job = jobs.prepare_payload(kind, root, region=region, data=data, transit_plan=plan)
    return job, root


def test_budget_snapshot_includes_raw_quality_and_hashed_plan(tmp_path, staged):
    job, root = prepare(tmp_path, staged)
    assert job['kind'] == 'river-budget'
    assert job['experiment'] == budget.EXPERIMENT
    for name in budget.EXTRA_FILES:
        assert (root / 'inputs/data' / name).read_bytes() == (staged[1] / name).read_bytes()
    assert (root / job['transit_plan']).read_bytes() == staged[2].read_bytes()
    jobs.validate_job(job, root)
    (root / 'inputs/data/tributary_measurements.json').write_text('{"changed":true}')
    with pytest.raises(ValueError, match='evidence hash'):
        jobs.validate_job(job, root)


def test_missing_plan_or_wrong_evidence_refused_before_copy(tmp_path, staged):
    region, data, plan = staged
    with pytest.raises(ValueError, match='transit-plan'):
        jobs.prepare_payload('river-budget', tmp_path / 'payload', region=region, data=data)
    (data / 'tributary_measurements.json').write_text('different')
    with pytest.raises(ValueError, match='evidence hash'):
        jobs.prepare_payload('river-budget', tmp_path / 'payload', region=region, data=data, transit_plan=plan)
    assert not (tmp_path / 'payload').exists()


def test_budget_job_cannot_select_an_arbitrary_plan_or_command(tmp_path, staged):
    job, root = prepare(tmp_path, staged)
    for change in ({'transit_plan': '../outside.toml'}, {'command': 'sh'}, {'experiment': 'another-event'}):
        altered = copy.deepcopy(job)
        altered.update(change)
        with pytest.raises(ValueError):
            jobs.validate_job(altered, root)
    code = tmp_path / 'code'
    for kind in ('river_operations', 'river_budget'):
        p = code / 'tools/validation' / kind / 'run.py'
        p.parent.mkdir(parents=True)
        p.write_text('# fixed trusted script\n')
    argv = jobs.command(job, root, tmp_path / 'out', code, '/python')
    assert argv[1] == str(code / 'tools/validation/river_budget/run.py')
    assert argv[-2:] == ['--transit-plan', str(root / 'inputs/transit_plan.toml')]


def result(output, *, components=False, poor=False):
    output.mkdir()
    arrays = {}
    gauges = {}
    cases = budget.COMPONENT_CASES if components else budget.CASES
    times = np.concatenate([start + np.arange(5) * 3600 for start, _ in budget.WINDOWS.values()])
    observed = np.tile([1., 2., 4., 7., 11.], 2)
    difference = 100. if poor else 0.
    for prefix in [*[site + '_' for site in budget.SITES], '11447650_filtered_']:
        arrays[prefix + 'times'] = times
        arrays[prefix + 'observed_m3s'] = observed
        for case in cases | budget.BASELINES:
            arrays[f'{prefix}{case}_m3s'] = observed + difference
        windows = {name: {'matched_pairs': 5,
            'hourly_or_quarter_hour': {case: {'pairs': 5, 'rmse_m3s': difference,
                'mae_m3s': difference, 'bias_m3s': difference,
                'nse': -100. if poor else 1., 'peak_error_hours': None,
                'recession_half_error_hours': None}
                for case in cases | budget.BASELINES}} for name in budget.WINDOWS}
        if prefix == '11447650_filtered_':
            gauges['11447650']['tidally_filtered'] = windows
        else:
            gauges[prefix[:-1]] = {'windows': windows}
    ledgers = {}
    for name in budget.REACHES:
        ledgers[name] = {'windows': {window: {
            'status': 'budget_unresolved', 'start': start, 'end': end,
            'covered_hours': 1., 'coverage_fraction': 3600. / (end - start),
            'covered_intervals': 1, 'covered_intervals_utc_seconds': [[start, start + 3600]],
            'boundary_volume_covered_m3': {'upstream': 3600., 'downstream': 7200.},
            'measured_inflow_volume_covered_m3': 3600., 'measured_outflow_volume_covered_m3': 7200.,
            'unresolved_storage_missing_flux_error_m3': -3600.,
            'unresolved_mean_m3s_on_covered_support': -1.}
            for window, (start, end) in budget.WINDOWS.items()}}
    delays = {'zero_transit': 0., 'historical_proxy_speed_half': 200.,
              'historical_proxy_speed_one': 100., 'historical_proxy_speed_double': 50.}
    lags = {name: {'source_lag_s': {source: delays[name]
        for source in ('feather_below_yuba', 'bear', 'american')}} for name in budget.CASES}
    if components:
        for name, basis in budget.COMPONENT_BASIS.items():
            lags[name] = {'component_basis': basis,
                'source_lag_s': {source: lags[parent]['source_lag_s'][source] for source, parent in basis.items()}}
    report = {'schema': 1, 'experiment': budget.RESULT_EXPERIMENT, 'origin': jobs.ORIGIN,
        'geometry_cutoff': jobs.GEOMETRY_CUTOFF, 'gauges': gauges, 'element_m': 1000.,
        'ledgers': ledgers, 'transit_cases': {'cases': lags}, 'windows': budget.WINDOWS,
        'source_sha256': {name: 'a' * 64 for name in budget.RESULT_FILES},
        'transit_plan_sha256': 'b' * 64, 'limitations': ['Conditional hindcast; unresolved budgets.']}
    if components:
        report['analysis_stage'] = 'exploratory_component_ablation_after_phase1'
        report['component_ablation'] = {'cases': budget.COMPONENT_BASIS,
            'primary_transit_plan_sha256': report['transit_plan_sha256']}
    np.savez_compressed(output / 'trajectories.npz', **arrays)
    (output / 'results.json').write_text(json.dumps(report))
    return report


def test_completion_requires_all_cases_and_identical_scoring_cohorts(tmp_path, staged):
    job, _ = prepare(tmp_path, staged)
    output = tmp_path / 'out'
    report = result(output)
    jobs.validate_result(job, output)
    report['gauges']['11425500']['windows']['release_pulse']['hourly_or_quarter_hour']['zero_transit']['pairs'] = 4
    (output / 'results.json').write_text(json.dumps(report))
    with pytest.raises(ValueError, match='identical comparison cohort'):
        jobs.validate_result(job, output)


def test_original_workload_rejects_transit_options(tmp_path, staged):
    region, data, plan = staged
    with pytest.raises(ValueError, match='do not apply'):
        jobs.prepare_payload('river-operations', tmp_path / 'payload', region=region, data=data, transit_plan=plan)


def test_component_kind_and_flag_are_bound_to_the_experiment(tmp_path, staged):
    job, root = prepare(tmp_path, staged, budget.COMPONENT_KIND)
    assert job['experiment'] == budget.COMPONENT_EXPERIMENT
    code = tmp_path / 'code'
    for name in ('river_operations', 'river_budget'):
        path = code / 'tools/validation' / name / 'run.py'
        path.parent.mkdir(parents=True)
        path.write_text('# trusted script\n')
    argv = jobs.command(job, root, tmp_path / 'out', code, '/python')
    assert argv[-1] == '--component-ablation'
    for change in ({'kind': budget.KIND}, {'experiment': budget.EXPERIMENT}):
        with pytest.raises(ValueError, match='identity'):
            jobs.validate_job({**job, **change}, root)


@pytest.mark.parametrize('components', [False, True])
def test_negative_scientific_results_and_censored_timing_are_complete(tmp_path, staged, components):
    job, _ = prepare(tmp_path, staged, budget.COMPONENT_KIND if components else budget.KIND)
    output = tmp_path / 'out'
    report = result(output, components=components, poor=True)
    # Missing shared flux support is reported as no budget, not invented zero flow.
    row = report['ledgers']['keswick_bend']['windows']['release_pulse']
    row.update(status='no_common_covered_interval', covered_hours=0., coverage_fraction=0.,
               covered_intervals=0, covered_intervals_utc_seconds=[])
    for key in ('measured_inflow_volume_covered_m3', 'measured_outflow_volume_covered_m3',
                'unresolved_storage_missing_flux_error_m3', 'unresolved_mean_m3s_on_covered_support'):
        row[key] = None
    row['boundary_volume_covered_m3'] = {'upstream': None, 'downstream': None}
    (output / 'results.json').write_text(json.dumps(report))
    jobs.validate_result(job, output)


@pytest.mark.parametrize('corruption', ['resolution', 'bounds', 'empty_ledger', 'filtered', 'empty_metrics',
                                      'false_metrics', 'schema_bool', 'provenance', 'coverage', 'cohort'])
def test_malformed_or_inconsistent_results_are_not_complete(tmp_path, staged, corruption):
    job, _ = prepare(tmp_path, staged)
    output = tmp_path / 'out'
    report = result(output)
    score = report['gauges']['11425500']['windows']['release_pulse']['hourly_or_quarter_hour']['zero_transit']
    if corruption == 'resolution':
        report['element_m'] = 2000.
    elif corruption == 'bounds':
        report['windows'] = {**report['windows'], 'release_pulse': [jobs.ORIGIN, jobs.ORIGIN + 60]}
    elif corruption == 'empty_ledger':
        report['ledgers']['keswick_bend'] = {}
    elif corruption == 'filtered':
        del report['gauges']['11447650']['tidally_filtered']
    elif corruption == 'empty_metrics':
        score.clear()
        score['pairs'] = 5
    elif corruption == 'false_metrics':
        score['rmse_m3s'] = 0.25
    elif corruption == 'schema_bool':
        report['schema'] = True
    elif corruption == 'provenance':
        report['source_sha256'] = {}
    elif corruption == 'coverage':
        report['ledgers']['keswick_bend']['windows']['release_pulse']['coverage_fraction'] = 1.
    else:
        # Equal claimed pair counts are insufficient if arrays have different support.
        with np.load(output / 'trajectories.npz') as archive:
            arrays = {name: archive[name] for name in archive.files}
        arrays['11425500_historical_proxy_speed_one_m3s'][1] = np.nan
        np.savez_compressed(output / 'trajectories.npz', **arrays)
    (output / 'results.json').write_text(json.dumps(report))
    with pytest.raises(ValueError):
        jobs.validate_result(job, output)


@pytest.mark.parametrize('corruption', ['stage', 'declaration', 'retuned_delay', 'nonzero_anchor', 'wrong_kind'])
def test_components_cannot_be_promoted_or_silently_retuned(tmp_path, staged, corruption):
    job, _ = prepare(tmp_path, staged, budget.COMPONENT_KIND)
    output = tmp_path / 'out'
    report = result(output, components=True)
    if corruption == 'stage':
        report['analysis_stage'] = 'preregistered_primary'
    elif corruption == 'declaration':
        report['component_ablation'] = {}
    elif corruption == 'retuned_delay':
        report['transit_cases']['cases']['central_american_only']['source_lag_s']['american'] += 1.
    elif corruption == 'nonzero_anchor':
        report['transit_cases']['cases']['zero_transit']['source_lag_s']['american'] = 1.
    else:
        job.update(kind=budget.KIND, experiment=budget.EXPERIMENT)
    (output / 'results.json').write_text(json.dumps(report))
    with pytest.raises(ValueError):
        jobs.validate_result(job, output)


def test_missing_filtered_array_is_not_complete(tmp_path, staged):
    job, _ = prepare(tmp_path, staged)
    output = tmp_path / 'out'
    result(output)
    with np.load(output / 'trajectories.npz') as archive:
        arrays = {name: archive[name] for name in archive.files if name != '11447650_filtered_zero_transit_m3s'}
    np.savez_compressed(output / 'trajectories.npz', **arrays)
    with pytest.raises(ValueError, match='filtered trajectory'):
        jobs.validate_result(job, output)
