"""Independently recompute all published error/volume scores from trajectories."""
from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path

import numpy as np


def analyze(results, trajectories, data, output):
    report = json.loads(results.read_bytes())
    inputs = json.loads(data.read_bytes())
    primary = report['primary_case']
    source_hours = defaultdict(dict)
    for row in inputs['gauge_rows_cfs']:
        if row.get('qualifier') not in (None, '', []) or row['value'] in (None, ''):
            continue
        value = float(row['value'])
        if not np.isfinite(value) or value < 0 or row['t'] % 900:
            continue
        hour = row['t'] // 3600 * 3600
        assert row['t'] not in source_hours[hour]
        source_hours[hour][row['t']] = value * .028316846592
    gauge = {t: sum(rows.values()) / 4 for t, rows in source_hours.items()
             if set(rows) == {t + i * 900 for i in range(4)}}
    review = {'schema': 1, 'primary_case': primary, 'artifacts_sha256': {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (results, trajectories, data)},
        'independent_checks': {'scores_recomputed': 0, 'raw_quality_hourly_observations_match': True},
        'windows': {}, 'production_gate': 'failed; research only',
        'interpretation': [
            'All 27 fixed soil sensitivities improve January RMSE over CN and persistence; this is one temporal-transfer month, not cross-catchment validation.',
            'The frozen primary still loses to persistence on both November events and available raw NWM on the second event.',
            'Most primary predicted storm volume comes from unchanged CN on the 21.46% unsupported soil area. Better scores do not validate the mapped-soil physics.',
            'January primary volume and covered peak remain too low; a constant base-flow boundary and no groundwater return are incomplete physics.',
            'Neither gaps nor tied observed peaks permit a validated peak/recession timing claim.',
            'Observed forcing and revised source data diagnose response, not as-issued forecast skill. No probabilistic calibration claim.']}
    arrays = np.load(trajectories)
    for name, window in report['windows'].items():
        time = arrays[name + '__time']
        obs = arrays[name + '__observed']
        truth = np.array([gauge.get(int(t), np.nan) for t in time])
        np.testing.assert_allclose(obs, truth, atol=1e-14, rtol=0, equal_nan=True)
        for cohort in window['cohorts'].values():
            if not cohort['matched_hours']:
                continue
            support = np.isfinite(obs)
            for key in cohort['models']:
                support &= np.isfinite(arrays[name + '__' + key])
            assert int(support.sum()) == cohort['matched_hours']
            assert time[support].tolist() == cohort['matched_hour_starts']
            for key, saved in cohort['models'].items():
                pred = arrays[name + '__' + key][support]
                error = pred - obs[support]
                metrics = {'rmse_m3s': np.sqrt(np.mean(error ** 2)), 'mae_m3s': np.mean(np.abs(error)),
                           'bias_m3s': np.mean(error), 'covered_total_volume_m3': pred.sum() * 3600,
                           'covered_storm_excess_volume_m3': np.maximum(0, pred - window['preorigin_baseline_m3s']).sum() * 3600,
                           'covered_peak_m3s': pred.max()}
                for metric, value in metrics.items():
                    np.testing.assert_allclose(value, saved[metric], rtol=1e-12, atol=1e-8)
                review['independent_checks']['scores_recomputed'] += 1
        main = window['cohorts']['all_models']
        models = main['models']
        variants = [v['rmse_m3s'] for k, v in models.items() if k.startswith('soil_')]
        scores = {key: models[key] for key in ('current_cn', primary, 'persistence')}
        unknown = inputs['soils']['unsupported_fraction'] * models['current_cn']['covered_storm_excess_volume_m3']
        total = models[primary]['covered_storm_excess_volume_m3']
        soil_max = max(abs(v['supported_soils']['residual_mm']) for k, v in window['water_accounting'].items() if k.startswith('soil_'))
        route_max = max(abs(v['routing']['routing_residual_m3']) for k, v in window['water_accounting'].items() if k.startswith('soil_'))
        review['windows'][name] = {'classification': window['classification'], 'matched_hours': main['matched_hours'],
            'total_hours': main['total_hours'], 'forcing_tail_excluded_hours': window['forcing_tail_excluded_hours'],
            'observed_covered_total_volume_m3': main['observed_covered_total_volume_m3'],
            'observed_covered_peak_m3s': main['observed_covered_peak_m3s'], 'observed_timing': main['observed_timing'],
            'primary_and_baselines': scores, 'primary_rmse_reduction_vs_cn_percent': 100 * (1 - models[primary]['rmse_m3s'] / models['current_cn']['rmse_m3s']),
            'all27_rmse_range_m3s': [min(variants), max(variants)],
            'all27_number_beating_cn_rmse': sum(v < models['current_cn']['rmse_m3s'] for v in variants),
            'all27_number_beating_persistence_rmse': sum(v < models['persistence']['rmse_m3s'] for v in variants),
            'primary_covered_storm_volume_from_unsupported_cn_fraction': unknown / total if total else None,
            'primary_covered_storm_volume_from_supported_soils_m3': total - unknown,
            'maximum_abs_soil_budget_residual_mm_all27': soil_max,
            'maximum_abs_routing_residual_m3_all27': route_max,
            'nwm_cohorts': {k: {n: v for n, v in c.items() if n != 'matched_hour_starts'}
                            for k, c in window['cohorts'].items() if k != 'all_models'}}
    output.write_text(json.dumps(review, indent=2, allow_nan=False) + '\n', newline='\n')
    print(json.dumps(review['independent_checks']))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('results', 'trajectories', 'data', 'output'):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    analyze(args.results, args.trajectories, args.data, args.output)
