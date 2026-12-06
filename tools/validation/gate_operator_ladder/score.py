"""All fixed cell, view-support and harm panels; no correction fitting."""
import csv
import gzip
import json
import sys
from pathlib import Path

import numpy as np

METHODS = ('native', 'uniform_native', 'physical_first_patch', 'sigma_first_patch')
DEPTHS = ('0-2 m', '2-10 m', '10-30 m', '30-60 m', '60+ m')
CASES = {'prior_native_uniform': (0, 1), 'physical_common': (0, 1, 2), 'sigma_common': (0, 1, 3), 'all_common': (0, 1, 2, 3)}


def load(out):
    inventory = json.loads((out / 'inventory.json').read_text())
    cell, view = [], []
    for t in inventory['transects']:
        with np.load(out / t['pair_file'], allow_pickle=False) as z:
            c = {k: z[k] for k in ('profile', 'depth', 'interval', 'obs', 'percent_good', 'predictions', 'status')}
            v = {k: z[k] for k in z.files if k.startswith('view_') or k == 'full_published_views'}
        c['transect'] = np.full(len(c['profile']), t['transect'], np.int16)
        v['transect'] = np.full(len(v['view_profile']), t['transect'], np.int16)
        cell.append(c)
        view.append(v)
    return ({k: np.concatenate([b[k] for b in blocks]) for k in blocks[0]} for blocks in (cell, view))


def balanced(mse, ids):
    count, sums = np.bincount(ids), np.bincount(ids, weights=mse)
    return float(np.sqrt(np.mean(sums[count > 0] / count[count > 0])))


def metrics(obs, pred, profiles, transects):
    error = pred - obs
    mse = np.sum(error ** 2, axis=1)
    return {'vector_rmse_m_s': float(np.sqrt(mse.mean())), 'east_bias_m_s': float(error[:, 0].mean()),
            'north_bias_m_s': float(error[:, 1].mean()), 'speed_bias_m_s': float((np.linalg.norm(pred, axis=1) - np.linalg.norm(obs, axis=1)).mean()),
            'equal_profile_rmse_m_s': balanced(mse, profiles), 'equal_transect_rmse_m_s': balanced(mse, transects)}


def panel(obs, predictions, profiles, transects, mask):
    result = {'pairs': int(mask.sum()), 'profiles': len(np.unique(profiles[mask])), 'transects': len(np.unique(transects[mask]))}
    if not result['pairs']:
        return result
    result['methods'] = {'zero': metrics(obs[mask], np.zeros_like(obs[mask]), profiles[mask], transects[mask])}
    for name, pred in predictions.items():
        result['methods'][name] = metrics(obs[mask], pred[mask], profiles[mask], transects[mask])
    result['vector_rmse_difference_from_zero_m_s'] = {k: v['vector_rmse_m_s'] - result['methods']['zero']['vector_rmse_m_s'] for k, v in result['methods'].items() if k != 'zero'}
    return result


def events(tid):
    return {'campaign': np.ones(len(tid), bool), 'third_1': tid < 11, 'third_2': (tid >= 11) & (tid < 22), 'third_3': tid >= 22,
            **{f'transect_{i:02d}': tid == i for i in range(32)}}


def cell_panels(data):
    groups = np.searchsorted([2, 10, 30, 60], data['depth'], side='right')
    output = {}
    for quality in ('all_finite', 'percent_good_100'):
        cases = {}
        for name, methods in CASES.items():
            common = np.isfinite(data['predictions'][:, methods, :]).all(axis=(1, 2))
            if quality == 'percent_good_100':
                common &= data['percent_good'] == 100
            prediction = {METHODS[b]: data['predictions'][:, b] for b in methods}
            panels = {}
            for event, event_mask in events(data['transect']).items():
                mask = common & event_mask
                panels[event] = {'all_depths': panel(data['obs'], prediction, data['profile'], data['transect'], mask),
                                 'depths': {label: panel(data['obs'], prediction, data['profile'], data['transect'], mask & (groups == i)) for i, label in enumerate(DEPTHS)}}
            cases[name] = panels
        output[quality] = cases
    return output


def view_panels(data):
    output = {}
    for suffix, quality in (('', 'all_finite'), ('100', 'percent_good_100')):
        views = {}
        for j, name in enumerate(('mean', 'surface', 'bed')):
            obs, model, native = (data['view_' + key + suffix][:, j] for key in ('obs', 'model', 'native'))
            cov = data['view_coverage' + suffix][:, j].min(axis=1)
            valid = np.isfinite(obs).all(axis=1) & np.isfinite(model).all(axis=1) & (cov > 1e-12)
            full = valid & (cov >= 1 - 1e-7)
            native_valid = valid & np.isfinite(native).all(axis=1)
            mass_group = np.searchsorted([.25, .5, .75], cov, side='left')
            detail = {'profile_rows_with_finite_observations': len(cov), 'positive_mass_profiles': int(valid.sum()),
                      'full_vertical_support_profiles': int(full.sum()), 'zero_mass_or_invalid_profiles': int((~valid).sum()),
                      'native_on_same_measured_kernel_profiles': int(native_valid.sum()),
                      'minimum_bracket_mass_quantiles_positive': dict(zip(('min', 'p25', 'median', 'p75', 'max'), np.quantile(cov[valid], [0, .25, .5, .75, 1]).tolist())) if valid.any() else {},
                      'events': {}}
            for event, event_mask in events(data['transect']).items():
                masks = {'measured_part': valid & event_mask, 'full_vertical_support': full & event_mask,
                         'native_common': native_valid & event_mask}
                masks.update({f'mass_{label}': valid & event_mask & (mass_group == i) for i, label in enumerate(('0_to_25pct', '25_to_50pct', '50_to_75pct', '75_to_100pct'))})
                detail['events'][event] = {label: panel(obs, {'coarsened_measured_part': model, **({'native_on_same_kernel': native} if label == 'native_common' else {})},
                                                        data['view_profile'], data['transect'], mask) for label, mask in masks.items()}
            views[name] = detail
        output[quality] = views
    return output


def decompositions(data):
    common = np.isfinite(data['predictions']).all(axis=(1, 2))
    pids, starts, sizes = np.unique(data['profile'][common], return_index=True, return_counts=True)
    obs, pred, depth, tid = (data[k][common] for k in ('obs', 'predictions', 'depth', 'transect'))
    rows, contrasts = [], []
    for pid, start, size in zip(pids, starts, sizes):
        sl = slice(start, start + size)
        observed, prediction = obs[sl], pred[sl]
        row = {'profile': int(pid), 'transect': int(tid[start]), 'pairs': int(size)}
        for j, name in enumerate(METHODS):
            error = prediction[:, j] - observed
            bulk = error.mean(axis=0)
            row[name + '_mse'] = float(np.mean(np.sum(error ** 2, axis=1)))
            row[name + '_bulk_mse'] = float(bulk @ bulk)
            row[name + '_shape_mse'] = float(np.mean(np.sum((error - bulk) ** 2, axis=1)))
        rows.append(row)
        shallow, deep = (depth[sl] >= 2) & (depth[sl] < 10), (depth[sl] >= 30) & (depth[sl] < 60)
        if shallow.any() and deep.any():
            c = {'profile': int(pid), 'transect': int(tid[start])}
            for name, values in [('observed', observed), *[(name, prediction[:, j]) for j, name in enumerate(METHODS)]]:
                contrast = values[deep].mean(axis=0) - values[shallow].mean(axis=0)
                c[name + '_east'] = float(contrast[0])
                c[name + '_north'] = float(contrast[1])
            contrasts.append(c)
    summary = {'common_profiles': len(rows), 'common_cells': int(common.sum()), 'deep_shallow_profiles': len(contrasts), 'methods': {}}
    for name in METHODS:
        summary['methods'][name] = {weight + '_' + term: float(np.average([r[name + '_' + term] for r in rows], weights=None if weight == 'equal_profile' else [r['pairs'] for r in rows]))
                                     for weight in ('equal_profile', 'cell_weighted') for term in ('mse', 'bulk_mse', 'shape_mse')}
        if contrasts:
            errors = np.array([[r[name + '_east'] - r['observed_east'], r[name + '_north'] - r['observed_north']] for r in contrasts])
            summary['methods'][name]['contrast_vector_rmse_m_s'] = float(np.sqrt(np.mean(np.sum(errors ** 2, axis=1))))
    return rows, contrasts, summary


def run(root):
    out = root / 'evidence'
    cells, views = load(out)
    result = {'scope': 'Conditional same-data operator ladder; partial-view means are separately normalized at each bracket before time interpolation. No historical corrected score or forecast-gain claim.',
              'cell_panels': cell_panels(cells), 'view_panels': view_panels(views)}
    rows, contrasts, summary = decompositions(cells)
    for filename, data in (('profile-decomposition.csv.gz', rows), ('deep-shallow-contrasts.csv.gz', contrasts)):
        with gzip.open(out / filename, 'wt', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(data[0]))
            writer.writeheader()
            writer.writerows(data)
    result['all_common_profile_diagnostics'] = summary
    (out / 'results.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
    print(json.dumps({'cell_campaigns': {case: panels['campaign']['all_depths'] for case, panels in result['cell_panels']['all_finite'].items()},
                      'view_support': {name: {k: v for k, v in panel.items() if k != 'events'} for name, panel in result['view_panels']['all_finite'].items()},
                      'shape': summary}, indent=2))


if __name__ == '__main__':
    run(Path(sys.argv[1]))
