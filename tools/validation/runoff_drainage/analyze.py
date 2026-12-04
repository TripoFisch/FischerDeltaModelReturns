"""Verify every score, unchanged legacy comparisons and explicit mass balances."""
from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path

import numpy as np


def analyze(results, trajectories, data, previous_trajectories, output):
    report, inputs = (json.loads(p.read_bytes()) for p in (results, data))
    arrays, previous = np.load(trajectories), np.load(previous_trajectories)
    grouped = defaultdict(dict)
    for row in inputs['gauge_rows_cfs']:
        if row.get('qualifier') not in (None, '', []) or row['value'] in (None, ''):
            continue
        value = float(row['value'])
        if not np.isfinite(value) or value < 0 or row['t'] % 900:
            continue
        hour = row['t'] // 3600 * 3600
        assert row['t'] not in grouped[hour]
        grouped[hour][row['t']] = value * .028316846592
    observed = {t: sum(v.values()) / 4 for t, v in grouped.items() if set(v) == {t + k * 900 for k in range(4)}}
    review = {'schema': 1, 'artifacts_sha256': {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
              for p in (results, trajectories, data, previous_trajectories)},
              'verified_metric_values': 0, 'previous_arrays_pointwise_identical': [],
              'coverage_audit': report['coverage_audit'], 'windows': {},
              'incorporation': {'research_kernel': 'retain: exact conservative gravity drainage and reservoir state are reusable verified components',
                               'production_runoff': 'do not switch: unobserved operations, recharge partition and unknown-area connectivity remain unresolved',
                               'forecast_skill': 'observed-forcing response diagnostics; not as-issued forecasts or calibrated ensemble probabilities'}}
    correction_path = Path(__file__).with_name('results') / 'coverage-audit-correction.json'
    if correction_path.exists():
        correction = json.loads(correction_path.read_bytes())
        if (hashlib.sha256(results.read_bytes()).hexdigest() == correction['applies_to_result_sha256']
                and hashlib.sha256(data.read_bytes()).hexdigest() == correction['applies_to_prepared_data_sha256']):
            review['coverage_audit_as_recorded'] = dict(review['coverage_audit'])
            review['coverage_audit'] = {**review['coverage_audit'],
                'unsupported_area_without_horizon_rows_fraction': correction['correct_value']}
            review['metadata_correction'] = correction
    primary = report['primary_case']
    for name, window in report['windows'].items():
        time, obs = arrays[name + '__time'], arrays[name + '__observed']
        np.testing.assert_allclose(obs, [observed.get(int(t), np.nan) for t in time], rtol=0, atol=1e-14, equal_nan=True)
        if name != 'february2026':
            for new, old in [('current_cn', 'current_cn'), ('static_storage', 'soil_representative_field_capacity_cn'),
                             ('persistence', 'persistence'), ('time', 'time'), ('observed', 'observed')]:
                np.testing.assert_array_equal(arrays[name + '__' + new], previous[name + '__' + old])
            review['previous_arrays_pointwise_identical'].append(name)
        for cohort in window['cohorts'].values():
            if not cohort['matched_hours']:
                continue
            mask = np.isfinite(obs)
            for key in cohort['models']:
                mask &= np.isfinite(arrays[name + '__' + key])
            assert int(mask.sum()) == cohort['matched_hours']
            assert time[mask].tolist() == cohort['matched_hour_starts']
            for key, saved in cohort['models'].items():
                q = arrays[name + '__' + key][mask]
                error = q - obs[mask]
                calculated = {'rmse_m3s': np.sqrt(np.mean(error ** 2)), 'mae_m3s': np.mean(np.abs(error)),
                    'bias_m3s': np.mean(error), 'covered_peak_m3s': q.max(), 'covered_total_volume_m3': q.sum() * 3600,
                    'covered_storm_excess_volume_m3': np.maximum(q - window['preorigin_baseline_m3s'], 0).sum() * 3600}
                for metric, value in calculated.items():
                    np.testing.assert_allclose(value, saved[metric], rtol=1e-12, atol=1e-8)
                    review['verified_metric_values'] += 1
        main = window['cohorts']['all_models']
        models, budgets = main['models'], window['water_accounting']
        cases = [v for k, v in models.items() if k.startswith('drain_')]
        total = main['observed_covered_total_volume_m3']
        names = ['current_cn', 'static_storage', 'persistence', 'drain_representative_export_cn', primary,
                 'drain_representative_return_k08_cn', 'drain_representative_return_k09_cn', 'no_new_recharge_k095']
        review['windows'][name] = {'classification': window['classification'], 'matched_hours': main['matched_hours'],
            'total_hours': main['total_hours'], 'observed_covered_total_volume_m3': total,
            'observed_covered_peak_m3s': main['observed_covered_peak_m3s'], 'observed_timing': main['observed_timing'],
            'selected_fixed_cases': {k: models[k] for k in names},
            'all36_rmse_range_m3s': [min(v['rmse_m3s'] for v in cases), max(v['rmse_m3s'] for v in cases)],
            'all36_numbers_beating_rmse': {key: sum(v['rmse_m3s'] < models[key]['rmse_m3s'] for v in cases)
                                          for key in ['current_cn', 'static_storage', 'persistence']},
            'primary_rmse_reduction_vs_static_percent': 100 * (1 - models[primary]['rmse_m3s'] / models['static_storage']['rmse_m3s']),
            'primary_volume_error_percent': 100 * (models[primary]['covered_total_volume_m3'] / total - 1),
            'primary_evaluation_soil_budget': budgets[primary]['soil_evaluation'],
            'primary_evaluation_groundwater_budget': budgets[primary]['groundwater_evaluation'],
            'max_abs_coupled_balance_residual_mm': max(abs(v['coupled_soil_groundwater_evaluation_residual_mm'])
                for v in budgets.values() if 'coupled_soil_groundwater_evaluation_residual_mm' in v),
            'nwm_cohorts': {key: {k: v for k, v in value.items() if k != 'matched_hour_starts'}
                            for key, value in window['cohorts'].items() if key != 'all_models'}}
    output.write_text(json.dumps(review, indent=2, allow_nan=False) + '\n', newline='\n')
    print(json.dumps({'verified_metric_values': review['verified_metric_values'],
                      'unchanged_prior_windows': len(review['previous_arrays_pointwise_identical'])}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('results', 'trajectories', 'data', 'previous_trajectories', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    analyze(args.results, args.trajectories, args.data, args.previous_trajectories, args.output)
