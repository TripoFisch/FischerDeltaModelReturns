"""Declared panel metrics and error decomposition, without calibration."""
import csv
import gzip
import json
import sys
from pathlib import Path

import numpy as np
from acquire import save
from native_operator import BRANCHES, decompose

DEPTH_LABELS = ('0-2 m', '2-10 m', '10-30 m', '30-60 m', '60+ m')
CASES = {'primary': (0, 1), 'percent_good_100': (0, 1), 'phase_common': (0, 2, 3), 'position_common': (0, 4, 5, 6, 7)}


def load(out):
    inventory = json.loads((out / 'inventory.json').read_text())
    blocks = []
    for t in inventory['transects']:
        with np.load(out / t['pair_file'], allow_pickle=False) as z:
            row = {k: z[k] for k in z.files}
        row['transect'] = np.full(len(row['profile']), t['transect'], np.int16)
        blocks.append(row)
    data = {k: np.concatenate([b[k] for b in blocks]) for k in blocks[0]}
    with gzip.open(out / 'profiles.json.gz', 'rt') as stream:
        profiles = json.load(stream)
    return data, profiles, inventory


def balanced_mean(values, ids):
    count = np.bincount(ids)
    sums = np.bincount(ids, weights=values)
    return float(np.mean(sums[count > 0] / count[count > 0]))


def metrics(obs, predicted, pid, tid):
    err = predicted - obs
    mse = np.sum(err ** 2, axis=1)
    return {'vector_rmse_m_s': float(np.sqrt(np.mean(mse))),
            'east_bias_m_s': float(err[:, 0].mean()), 'north_bias_m_s': float(err[:, 1].mean()),
            'speed_bias_m_s': float(np.mean(np.linalg.norm(predicted, axis=1) - np.linalg.norm(obs, axis=1))),
            'equal_profile_rmse_m_s': float(np.sqrt(balanced_mean(mse, pid))),
            'equal_transect_rmse_m_s': float(np.sqrt(balanced_mean(mse, tid)))}


def panel(data, mask, branches):
    obs = data['obs'][mask]
    pid, tid = data['profile'][mask], data['transect'][mask]
    result = {'pairs': int(mask.sum()), 'profiles': len(np.unique(pid)), 'transects': len(np.unique(tid))}
    if not len(obs):
        return result
    result['methods'] = {'zero': metrics(obs, np.zeros_like(obs), pid, tid)}
    for i in branches:
        result['methods'][BRANCHES[i]] = metrics(obs, data['predictions'][mask, i], pid, tid)
    result['rmse_difference_from_zero_m_s'] = {name: val['vector_rmse_m_s'] - result['methods']['zero']['vector_rmse_m_s']
                                               for name, val in result['methods'].items() if name != 'zero'}
    if 'uniform' in result['methods']:
        result['native_minus_uniform_rmse_m_s'] = result['methods']['native']['vector_rmse_m_s'] - result['methods']['uniform']['vector_rmse_m_s']
    return result


def panels(data):
    depth = np.searchsorted([2, 10, 30, 60], data['depth'], side='right')
    tid = data['transect']
    events = {'campaign': np.ones(len(tid), bool), 'third_1': tid < 11, 'third_2': (tid >= 11) & (tid < 22), 'third_3': tid >= 22}
    events.update({f'transect_{i:02d}': tid == i for i in range(32)})
    result = {}
    for case, branches in CASES.items():
        support = np.all(np.isfinite(data['predictions'][:, branches, :]), axis=(1, 2))
        if case == 'percent_good_100':
            support &= data['percent_good'] == 100
        rows = {}
        for event, event_mask in events.items():
            mask = support & event_mask
            rows[event] = {'all_depths': panel(data, mask, branches),
                           'depths': {label: panel(data, mask & (depth == i), branches) for i, label in enumerate(DEPTH_LABELS)}}
        result[case] = rows
    return result


def shape_diagnostics(data, profiles):
    primary = np.all(np.isfinite(data['predictions'][:, :2, :]), axis=(1, 2))
    rows, contrast = [], []
    for pid in np.unique(data['profile'][primary]):
        mask = primary & (data['profile'] == pid)
        obs, prediction, depth = data['obs'][mask], data['predictions'][mask], data['depth'][mask]
        row = {'profile': int(pid), 'transect': profiles[pid]['transect'], 'pairs': len(obs)}
        for i, name in ((0, 'native'), (1, 'uniform')):
            total, bulk, shape = decompose(obs, prediction[:, i])
            row.update({f'{name}_mse': total, f'{name}_bulk_mse': bulk, f'{name}_shape_mse': shape})
        row['observed_depth_sd_m_s'] = float(np.sqrt(np.sum(np.var(obs, axis=0))))
        row['model_depth_sd_m_s'] = float(np.sqrt(np.sum(np.var(prediction[:, 0], axis=0))))
        rows.append(row)
        shallow, deep = (depth >= 2) & (depth < 10), (depth >= 30) & (depth < 60)
        if shallow.any() and deep.any():
            observed = obs[deep].mean(axis=0) - obs[shallow].mean(axis=0)
            model = prediction[deep, 0].mean(axis=0) - prediction[shallow, 0].mean(axis=0)
            contrast.append({'profile': int(pid), 'transect': profiles[pid]['transect'],
                             'shallow_pairs': int(shallow.sum()), 'deep_pairs': int(deep.sum()),
                             'obs_east': float(observed[0]), 'obs_north': float(observed[1]),
                             'model_east': float(model[0]), 'model_north': float(model[1])})
    summaries = {}
    events = {'campaign': lambda r: True, 'third_1': lambda r: r['transect'] < 11,
              'third_2': lambda r: 11 <= r['transect'] < 22, 'third_3': lambda r: r['transect'] >= 22}
    events.update({f'transect_{i:02d}': lambda r, i=i: r['transect'] == i for i in range(32)})
    for name, include in events.items():
        selected = [r for r in rows if include(r)]
        summary = {'profiles': len(selected)}
        if selected:
            for key in ('native_mse', 'native_bulk_mse', 'native_shape_mse', 'uniform_mse', 'uniform_bulk_mse', 'uniform_shape_mse',
                        'observed_depth_sd_m_s', 'model_depth_sd_m_s'):
                summary['equal_profile_' + key] = float(np.mean([r[key] for r in selected]))
                summary['bin_weighted_' + key] = float(np.average([r[key] for r in selected], weights=[r['pairs'] for r in selected]))
        c = [r for r in contrast if include(r)]
        summary['deep_shallow_contrast_profiles'] = len(c)
        if c:
            obs = np.array([[r['obs_east'], r['obs_north']] for r in c])
            pred = np.array([[r['model_east'], r['model_north']] for r in c])
            summary['deep_shallow_contrast'] = {'native_vector_rmse_m_s': float(np.sqrt(np.mean(np.sum((pred - obs) ** 2, axis=1)))),
                                               'uniform_zero_contrast_rmse_m_s': float(np.sqrt(np.mean(np.sum(obs ** 2, axis=1)))),
                                               'obs_mean_vector_m_s': obs.mean(axis=0).tolist(), 'model_mean_vector_m_s': pred.mean(axis=0).tolist(),
                                               'obs_mean_magnitude_m_s': float(np.linalg.norm(obs, axis=1).mean()),
                                               'model_mean_magnitude_m_s': float(np.linalg.norm(pred, axis=1).mean())}
        summaries[name] = summary
    return rows, contrast, summaries


def csv_gzip(path, rows):
    with gzip.open(path, 'wt', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def snapshot_comparison(rows):
    common = [r for r in rows if r['bracketed'] is not None and r['uniform'] is not None]
    obs = np.array([r['obs'] for r in common])
    pid = np.array([r['ensemble'] for r in common])
    tid = np.zeros(len(common), int)
    result = {'original_snapshot_pairs': len(rows), 'common_pairs': len(common), 'unsupported_at_new_brackets': len(rows) - len(common),
              'methods_on_common_support': {k: metrics(obs, np.array([r[k] for r in common]), pid, tid) for k in ('snapshot', 'bracketed', 'uniform')}}
    result['original_snapshot_full_support'] = metrics(np.array([r['obs'] for r in rows]), np.array([r['snapshot'] for r in rows]),
                                                     np.array([r['ensemble'] for r in rows]), np.zeros(len(rows), int))
    return result


def run(root):
    out = root / 'evidence'
    data, profiles, inventory = load(out)
    result = {'scope': 'Conditional retrospective nominal-time/profile diagnostic; no exact averaging support, geographic realization or forecast gain established.',
              'profile_count': len(profiles), 'first_clock_utc': min(p['clock_utc'] for p in profiles),
              'last_clock_utc': max(p['clock_utc'] for p in profiles), 'counts': inventory['counts'], 'panels': panels(data)}
    shape, contrast, summaries = shape_diagnostics(data, profiles)
    csv_gzip(out / 'profile-decomposition.csv.gz', shape)
    csv_gzip(out / 'deep-shallow-contrasts.csv.gz', contrast)
    result['vertical_diagnostics'] = summaries
    derivative = data['derivative5s'][np.isfinite(data['derivative5s'])]
    result['five_second_derivative_scale_m_s'] = dict(zip(('min', 'median', 'p90', 'p99', 'max'), np.quantile(derivative, [0, .5, .9, .99, 1]).tolist()))
    result['five_second_derivative_interpretation'] = 'Magnitude of hourly modeled derivative times 5 s; not a recovered acquisition duration or a certified bound.'
    old = json.loads((out / 'snapshot-overlap.json').read_text())
    result['previous_snapshot_exact_cohort'] = snapshot_comparison(old)
    save(out / 'results.json', result)
    print(json.dumps({k: result[k] for k in ('profile_count', 'first_clock_utc', 'last_clock_utc', 'five_second_derivative_scale_m_s')}))
    print(json.dumps(result['panels']['primary']['campaign'], indent=2))
    print(json.dumps(result['vertical_diagnostics']['campaign'], indent=2))


if __name__ == '__main__':
    run(Path(sys.argv[1]))
