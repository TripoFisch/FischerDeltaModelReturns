"""Read-only retained-capture comparison; writes only a fresh diagnostic result."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import time

import numpy as np

PHYSICAL = ('free', 'once_initialized', 'native_cadence')
BASELINES = ('persistence', 'previous_24h_repeat', 'preceding_25h_mean')
WESTERN = ('PCT', 'CSE', 'EMM')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def load_capture(folder, expected_sha, times, sites):
    if sha(folder / 'complete.json') != expected_sha:
        raise ValueError('capture completion hash differs')
    complete = read(folder / 'complete.json')
    attempt = folder / complete['attempt']
    if attempt.parent != folder:
        raise ValueError('unsafe attempt path')
    for name, digest in complete['manifest'].items():
        path = attempt / name
        if path.parent != attempt or sha(path) != digest:
            raise ValueError('capture member changed: ' + name)
    receipt = read(attempt / 'receipt.json')
    if not receipt['origin'] < receipt['cutoff'] <= receipt['received_at'] <= time.time():
        raise ValueError('unelapsed or invalid receipt clock')
    with np.load(attempt / 'support.npz', allow_pickle=False) as archive:
        support = {name: archive[name] for name in archive.files}
    if not np.array_equal(support['times'], times) or support['sites'].tolist() != sites:
        raise ValueError('capture station/time support differs')
    if np.any(np.isfinite(support['observed']) & (times[:, None] > receipt['cutoff'])):
        raise ValueError('capture contains unelapsed observations')
    return {'complete': complete, 'receipt': receipt, 'support': support,
            'normalized': read(attempt / 'normalized.json')}


def masks(older, newer, times, old_cutoff):
    older, newer = np.asarray(older, bool), np.asarray(newer, bool)
    if older.shape != newer.shape or older.shape[0] != len(times):
        raise ValueError('mask shapes differ')
    new_cells = newer & ~older
    previous_site = older.any(axis=0)[None, :]
    old_time = (np.asarray(times) <= old_cutoff)[:, None]
    result = {'old_full': older, 'fixed_intersection': older & newer, 'lost': older & ~newer,
              'new_full': newer, 'additions': new_cells}
    for site_name, site_mask in (('previous_sites', previous_site), ('new_sites', ~previous_site)):
        for time_name, time_mask in (('already_elapsed', old_time), ('newly_elapsed', ~old_time)):
            result[site_name + ':' + time_name] = new_cells & site_mask & time_mask
    partition = [v for k, v in result.items() if ':' in k]
    if not np.array_equal(np.sum(partition, axis=0), new_cells.astype(int)):
        raise AssertionError('addition partition is not exact')
    return result


def metric(observed, prediction, mask):
    if not mask.any():
        return None
    if not np.all(np.isfinite(observed[mask])) or not np.all(np.isfinite(prediction[mask])):
        raise ValueError('nonfinite metric cell')
    error = prediction[mask] - observed[mask]
    return {'n': int(mask.sum()), 'mae': float(np.mean(abs(error))),
            'rmse': float(np.sqrt(np.mean(error**2))), 'bias': float(np.mean(error)),
            'absolute_error_sum': float(np.sum(abs(error)))}


def panel(observed, predictions, mask, times, sites):
    scores = {name: metric(observed, values, mask) for name, values in predictions.items()} if mask.any() else {}
    harms = [{'branch': name, 'control': control, 'mae_increase': scores[name]['mae'] - scores[control]['mae']}
             for name in scores for control in (*BASELINES, 'free')
             if name != control and scores[name]['mae'] > scores[control]['mae']]
    return {'pairs': int(mask.sum()), 'mask_sha256': hashlib.sha256(mask.astype('u1').tobytes()).hexdigest(),
            'station_pairs': {s: int(mask[:, j].sum()) for j, s in enumerate(sites)},
            'first_time': int(times[np.where(mask)[0]].min()) if mask.any() else None,
            'last_time': int(times[np.where(mask)[0]].max()) if mask.any() else None,
            'scores': scores, 'ranking': sorted(scores, key=lambda k: (scores[k]['mae'], k)), 'harms': harms}


def normalized_changes(older, newer):
    def indexed(rows):
        output = {}
        for row in rows:
            key = (row['site'], row['t'])
            value = {k: row[k] for k in ('value', 'flag', 'obsDate', 'decision')}
            if value not in output.setdefault(key, []):
                output[key].append(value)
        return output
    a, b = indexed(older), indexed(newer)
    return [{'site': key[0], 't': key[1], 'older': a.get(key), 'newer': b.get(key),
             'kind': 'added_row' if key not in a else 'withdrawn_row' if key not in b else 'changed_row'}
            for key in sorted(a.keys() | b.keys()) if a.get(key) != b.get(key)]


def compare_version(old_obs, new_obs, predictions, old_mask, new_mask, times, sites, old_cutoff):
    partition = masks(old_mask, new_mask, times, old_cutoff)
    groups = {'all': np.ones((1, len(sites)), bool),
              'western': np.array([[s in WESTERN for s in sites]]),
              'interior': np.array([[s not in WESTERN for s in sites]])}
    groups.update({'station:' + site: np.array([[s == site for s in sites]]) for site in sites})
    panels = {}
    for name, mask in partition.items():
        vintage = old_obs if name in ('old_full', 'lost') else new_obs
        panels[name] = {group: panel(vintage, predictions, mask & region, times, sites) for group, region in groups.items()}
    panels['fixed_intersection_old_observations'] = {
        group: panel(old_obs, predictions, partition['fixed_intersection'] & region, times, sites)
        for group, region in groups.items()}
    attribution = {}
    for name, prediction in predictions.items():
        a = metric(old_obs, prediction, old_mask)
        b = metric(old_obs, prediction, partition['fixed_intersection'])
        c = metric(new_obs, prediction, partition['fixed_intersection'])
        d = metric(new_obs, prediction, new_mask)
        if all(v is not None for v in (a, b, c, d)):
            values = {'old_mae': a['mae'], 'new_mae': d['mae'], 'total_change': d['mae'] - a['mae'],
                      'support_loss_effect': b['mae'] - a['mae'], 'accepted_value_revision_effect': c['mae'] - b['mae'],
                      'support_expansion_effect': d['mae'] - c['mae']}
            if not np.isclose(values['total_change'], sum(values[k] for k in ('support_loss_effect', 'accepted_value_revision_effect', 'support_expansion_effect')), atol=1e-10, rtol=1e-12):
                raise AssertionError('MAE attribution does not close')
            attribution[name] = values
    cells = []
    for i, j in zip(*np.where(old_mask | new_mask)):
        key = 'fixed_intersection' if old_mask[i, j] and new_mask[i, j] else 'lost' if old_mask[i, j] else next(k for k in partition if ':' in k and partition[k][i, j])
        before = float(old_obs[i, j]) if np.isfinite(old_obs[i, j]) else None
        after = float(new_obs[i, j]) if np.isfinite(new_obs[i, j]) else None
        cells.append({'site': sites[j], 't': int(times[i]), 'partition': key, 'older_observation': before,
                      'newer_observation': after, 'accepted_value_changed': key == 'fixed_intersection' and before != after,
                      'predictions': {name: float(values[i, j]) for name, values in predictions.items()}})
    return {'panels': panels, 'mae_change_attribution': attribution, 'cells': cells,
            'accepted_value_revisions_on_intersection': sum(c['accepted_value_changed'] for c in cells)}


def execute(root, frozen, out, plan_path=None):
    plan_path = plan_path or root / 'plan.json'
    plan = read(plan_path)
    inputs = root / 'evidence/inputs'
    if sha(inputs / 'deployment.json') != plan['deployment_sha256']:
        raise ValueError('deployment receipt changed')
    deployment = read(inputs / 'deployment.json')
    if deployment['source_commit'] != plan['installed_source_commit'] or deployment['initial_capture'] != 'success':
        raise ValueError('unexpected deployed source')
    paths = {'prediction_sha256': frozen / 'prospective-results-s5/retrospective.npz',
             'baseline_sha256': frozen / 'baseline-primary-s6/baselines.npz'}
    for key, path in paths.items():
        if sha(path) != plan[key]:
            raise ValueError('frozen prediction/baseline changed')
    with np.load(paths['prediction_sha256'], allow_pickle=False) as archive:
        data = {k: archive[k] for k in ('times', 'station_sites', *PHYSICAL, *BASELINES)}
    with np.load(paths['baseline_sha256'], allow_pickle=False) as archive:
        extra = {k: archive[k] for k in ('times', 'sites', *BASELINES)}
    times, sites = data['times'], data['station_sites'].tolist()
    if not np.array_equal(extra['times'], times) or extra['sites'].tolist() != sites:
        raise ValueError('baseline support differs')
    older = load_capture(inputs / plan['older_capture'], plan['older_complete_sha256'], times, sites)
    newer = load_capture(inputs / plan['newer_capture'], plan['newer_complete_sha256'], times, sites)
    if not older['receipt']['received_at'] < newer['receipt']['received_at'] or older['receipt']['cutoff'] > newer['receipt']['cutoff']:
        raise ValueError('observation vintages not ordered')
    for capture in (older, newer):
        if capture['complete']['identity']['qa_version'] != plan['qa_version']:
            raise ValueError('QA versions differ; cannot attribute to observation/support alone')
        if capture['complete']['summary']['prediction_sha256'] != plan['prediction_sha256']:
            raise ValueError('capture prediction identity differs')
    if newer['complete']['identity']['code_sha256'] != plan['installed_source_sha256']:
        raise ValueError('deployed capture source differs')
    for key in ('plan_sha256', 'methods_sha256'):
        if older['complete']['identity'][key] != newer['complete']['identity'][key]:
            raise ValueError('verification contract changed: ' + key)
    result = {'classification': plan['scope'], 'plan_sha256': sha(plan_path), 'analysis_source_sha256': sha(Path(__file__)),
              'prediction_sha256': plan['prediction_sha256'], 'baseline_sha256': plan['baseline_sha256'],
              'qa_version': plan['qa_version'], 'older_receipt': older['receipt'], 'newer_receipt': newer['receipt'],
              'installed_source_commit': plan['installed_source_commit'], 'installed_source_sha256': plan['installed_source_sha256'],
              'normalized_changes': normalized_changes(older['normalized'], newer['normalized']), 'versions': {}}
    for version in plan['baseline_versions']:
        predictions = {k: data[k] for k in (*PHYSICAL, *BASELINES)}
        if version == 'supplemental_preorigin_primary_s6':
            predictions.update({k: extra[k] for k in BASELINES})
        for capture in (older, newer):
            expected = np.isfinite(capture['support']['observed']) & (capture['support']['observed'] >= 0) & (times[:, None] > capture['receipt']['origin']) & (times[:, None] <= capture['receipt']['cutoff'])
            for values in predictions.values():
                expected &= np.isfinite(values) & (values >= 0)
            if not np.array_equal(expected, capture['support'][version]):
                raise ValueError('saved common mask differs')
        result['versions'][version] = compare_version(older['support']['observed'], newer['support']['observed'], predictions,
            older['support'][version], newer['support'][version], times, sites, older['receipt']['cutoff'])
    result['pending_target_times_at_new_capture'] = int(np.count_nonzero(times > newer['receipt']['cutoff']))
    result['elapsed_possible_station_times'] = int(np.count_nonzero(times <= newer['receipt']['cutoff']) * len(sites))
    result['accepted_observations_new'] = int(np.isfinite(newer['support']['observed']).sum())
    for key, path in paths.items():
        if sha(path) != plan[key]:
            raise ValueError('frozen input changed during analysis')
    out.mkdir(parents=True, exist_ok=False)
    (out / 'comparison.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).parent)
    parser.add_argument('--frozen', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--plan', type=Path, help='Explicit later receipt-pair plan; default keeps the original comparison.')
    args = parser.parse_args()
    result = execute(args.root, args.frozen, args.out, args.plan)
    print(json.dumps({version: {'old_pairs': r['panels']['old_full']['all']['pairs'],
          'new_pairs': r['panels']['new_full']['all']['pairs'], 'revised_accepted_pairs': r['accepted_value_revisions_on_intersection'],
          'attribution': r['mae_change_attribution']} for version, r in result['versions'].items()}))
