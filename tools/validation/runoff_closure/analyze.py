"""Recompute archived scores and quantify the declared state-continuity difference."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def analyze(results_path, arrays_path, prior_arrays_path, plan_path):
    report = json.loads(results_path.read_bytes())
    plan = json.loads(plan_path.read_bytes())
    arrays, prior = np.load(arrays_path), np.load(prior_arrays_path)
    count, parity = 0, 0
    windows = {}
    for name, w in report['windows'].items():
        prefix = name + '__'
        obs = arrays[prefix + 'observed']
        times = arrays[prefix + 'time']
        for key in plan['comparators'] + ['observed', 'time']:
            np.testing.assert_array_equal(arrays[prefix + key], prior[prefix + key])
            parity += 1
        for cohort_name in ('hourly', 'nwm_raw_matched', 'nwm_storm_matched'):
            cohort = w[cohort_name]
            if not cohort['models']:
                assert cohort['matched_hours'] == 0
                continue
            mask = np.isfinite(obs)
            for model in cohort['models']:
                mask &= np.isfinite(arrays[prefix + model])
            assert list(times[mask]) == cohort['matched_hour_starts']
            observed = obs[mask]
            for model, metrics in cohort['models'].items():
                pred = arrays[prefix + model][mask]
                errors = pred - observed
                derived = {'rmse_m3s': np.sqrt(np.mean(errors ** 2)), 'mae_m3s': np.mean(abs(errors)),
                    'bias_m3s': np.mean(errors), 'covered_total_volume_m3': pred.sum() * 3600,
                    'covered_peak_m3s': pred.max(),
                    'covered_storm_excess_volume_m3': np.maximum(pred - w['preorigin_baseline_m3s'], 0).sum() * 3600}
                for key, value in derived.items():
                    np.testing.assert_allclose(value, metrics[key], rtol=1e-12, atol=1e-7)
                    count += 1
        daily = w['daily']
        starts = daily['matched_day_starts']
        first = w['start'] + ((daily['day_start_utc_seconds_mod_day'] - w['start']) % 86400)
        expected_days = []
        for day in range(first, w['end'] - 86400 + 1, 86400):
            offset = (day - w['start']) // 3600
            if (np.isfinite(obs[offset:offset + 24]).all()
                    and all(np.isfinite(arrays[prefix + model][offset:offset + 24]).all() for model in daily['models'])):
                expected_days.append(day)
        assert starts == expected_days
        daily_obs = np.array([obs[(t - w['start']) // 3600:(t - w['start']) // 3600 + 24].mean() for t in starts])
        assert np.isfinite(daily_obs).all()
        for model, metrics in daily['models'].items():
            pred = arrays[prefix + model]
            daily_pred = np.array([pred[(t - w['start']) // 3600:(t - w['start']) // 3600 + 24].mean() for t in starts])
            error = daily_pred - daily_obs
            derived = {'rmse_m3s': np.sqrt(np.mean(error ** 2)), 'mae_m3s': np.mean(abs(error)),
                'bias_m3s': error.mean(), 'covered_volume_m3': daily_pred.sum() * 86400,
                'covered_daily_peak_m3s': daily_pred.max()}
            for key, value in derived.items():
                np.testing.assert_allclose(value, metrics[key], rtol=1e-12, atol=1e-7)
                count += 1
        windows[name] = {'matched_hours': w['hourly']['matched_hours'], 'matched_days': daily['matched_days'],
            'observed_covered_volume_m3': w['hourly']['observed_covered_total_volume_m3'],
            'hourly_models': w['hourly']['models'], 'daily_models': daily['models'],
            'timing_limitation': w['hourly']['observed_timing']['status']}
    winter = report['continuous_series']['winter2026']
    for name in ('january2026', 'nov18_stage_iv'):
        np.testing.assert_array_equal(arrays[name + '__continuous_return_first_origin'],
                                      arrays[name + '__drain_representative_return_k095_cn'])
    feb = report['windows']['february2026']
    boundary = (feb['start'] - winter['spin_start']) // 3600
    carried = float(arrays['winter2026__continuous_return_first_origin_groundwater_mm'][boundary - 1])
    tau = -24 / np.log(plan['daily_recession_k'])
    reset = feb['preorigin_baseline_m3s'] * tau * 3600 / (plan['area_km2'] * 1000)
    old_name = 'drain_representative_return_k095_cn'
    new_name = 'continuous_return_first_origin'
    old, new = (feb['hourly']['models'][key] for key in (old_name, new_name))
    full_extra = (carried - reset) * plan['area_km2'] * 1000
    returned_extra = new['covered_total_volume_m3'] - old['covered_total_volume_m3']
    leftover = full_extra * np.exp(-len(arrays['february2026__time']) / tau)
    np.testing.assert_allclose(returned_extra + leftover, full_extra, rtol=1e-12, atol=1e-7)
    budgets = {name: s['budgets'] for name, s in report['continuous_series'].items()}
    result = {'schema': 1, 'source_results_sha256': sha(results_path), 'trajectories_sha256': sha(arrays_path),
        'previous_trajectories_sha256': sha(prior_arrays_path), 'plan_sha256': sha(plan_path),
        'verified_metric_values': count, 'pointwise_identical_old_arrays': parity,
        'windows': windows, 'continuous_water_budgets': budgets,
        'february_initialization_difference': {'carried_groundwater_mm': carried,
            'prior_independent_initialization_mm': reset, 'storage_difference_m3': full_extra,
            'additional_february_outflow_m3': returned_extra, 'remaining_march1_storage_difference_m3': leftover,
            'rmse_change_percent': 100 * (new['rmse_m3s'] / old['rmse_m3s'] - 1),
            'carried_volume_error_percent': 100 * (new['covered_total_volume_m3'] / feb['hourly']['observed_covered_total_volume_m3'] - 1),
            'interpretation': 'The old January/February experiments explicitly initialized independently. Joining them as if continuous would discard this modeled water; this finding is not evidence of a production state-reset bug.'},
        'operations': {'period_control_volumes': sum(len(x) for x in report['operations'].values()),
            'complete_observed_budgets': sum(v['residual_m3'] is not None for p in report['operations'].values() for v in p.values()),
            'interpretation': 'Unavailable event storage, inflow, import, release, diversion, return and exchange data prevent observed closure. No missing term is inferred from outlet residuals.'},
        'recommendation': ['Retain conservative continuous storage and routing accounting as reusable research behavior.',
            'Do not promote all-return k=.95 or zero-initial-state scenarios: volume/November errors worsen despite exact water bookkeeping.',
            'Obtain operator records and independently partition upstream/residual catchment inputs before applying a reservoir correction.',
            'Daily cohorts contain only2 or3 full November days; smaller daily errors cannot validate missed storm peaks.',
            'Only February has identified complete-window peak/recession timing; its uniformly daily weather does not establish subdaily forecast skill.']}
    arrays.close()
    prior.close()
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('results', 'arrays', 'prior_arrays', 'plan', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    result = analyze(args.results, args.arrays, args.prior_arrays, args.plan)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + '\n', newline='\n')
    print(json.dumps({'verified_metric_values': result['verified_metric_values'],
                      'pointwise_identical_old_arrays': result['pointwise_identical_old_arrays']}))
