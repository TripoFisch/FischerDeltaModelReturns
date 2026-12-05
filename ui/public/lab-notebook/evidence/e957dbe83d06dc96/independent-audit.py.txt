"""Independent array arithmetic, without importing research scoring modules."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

parser = argparse.ArgumentParser()
parser.add_argument('folder', type=Path)
parser.add_argument('--reference', type=Path, default=Path(__file__).resolve().parents[1] / 'budget-salinity-d/salinity-matched-reference')
args = parser.parse_args()
root = args.folder
reference = args.reference
report = json.loads((root / 'results.json').read_text())
plan = report['plan']
support = np.load(root / 'shared-support.npz')
assert hashlib.sha256((root / 'shared-support.npz').read_bytes()).hexdigest() == report['support_sha256']
branches = {name: np.load(root / name / 'arrays.npz') for name in plan['branches']}
checks = panels = daily_rows = tidal_fits = intervals = 0


def equal(actual, expected, atol=1e-8):
    global checks
    assert np.allclose(actual, expected, rtol=1e-11, atol=atol), (actual, expected)
    checks += np.asarray(actual).size


def metrics(observed, predicted, saved):
    delta = predicted - observed
    for key, value in [('n', len(delta)), ('mae', abs(delta).mean()), ('rmse', np.sqrt(np.mean(delta**2))), ('bias', delta.mean()), ('centered_rmse', delta.std())]:
        equal(value, saved[key])


for name, arrays in branches.items():
    receipt = report['branch_receipts'][name]
    assert hashlib.sha256((root / name / 'arrays.npz').read_bytes()).hexdigest() == receipt['arrays_sha256']
    values = arrays['interval_diagnostics']
    columns = {key: values[:, i] for i, key in enumerate(receipt['interval_column_names'])}
    raw = columns['mass_end'] - columns['mass_start'] - columns['incoming'] + columns['outgoing']
    equal(raw, columns['inventory_residual'])
    unexplained = raw - columns['prescribed_junction_water_imbalance_term'] - columns['existing_volume_floor_term']
    equal(unexplained, columns['unexplained_inventory_residual'])
    scale = np.maximum(1., abs(columns['mass_start']) + abs(columns['incoming']) + abs(columns['outgoing']))
    equal(abs(raw) / scale, columns['normalized_inventory_residual'])
    equal(abs(unexplained) / scale, columns['normalized_unexplained_inventory_residual'])
    assert (abs(unexplained) / scale <= 1e-8).all()
    equal((abs(raw) / scale > 1e-8).sum(), receipt['raw_interval_inventory_gate_failures'])
    equal((abs(raw) / scale).max(), receipt['maximum_interval_normalized_residual'])
    equal((abs(unexplained) / scale).max(), receipt['maximum_interval_normalized_unexplained_residual'])
    intervals += len(values)

for event, detail in report['events'].items():
    old = np.load(reference / (event + '.npz'))
    times, observed = old['times'], old['observed']
    equal(times, support[event + '_times'])
    mask = np.isfinite(observed) & (observed >= 0)
    assert np.array_equal(mask, support[event + '_mask'])
    for panel, field in [('node_output', 'samples'), ('channel_end_cell_diagnostic', 'adjacent')]:
        values = {'raw_qual': old['raw_qual']}
        for name, arrays in branches.items():
            select = np.searchsorted(arrays['times'], times)
            assert np.array_equal(arrays['times'][select], times)
            values[name] = arrays[field][select]
        assert all(np.isfinite(a).all() and (a >= 0).all() for a in values.values())
        records = detail['panels'][panel]
        all_daily = {name: ([], []) for name in values}
        for j, station in enumerate(plan['stations']):
            row = records['stations'][station]
            keep = mask[:, j]
            equal(keep.sum(), row['common_samples'])
            for name, data in values.items():
                obs, pred = observed[keep, j], data[keep, j]
                metrics(obs, pred, row['branches'][name])
                panels += 1
                daily_obs, daily_pred = [], []
                for day in range(14):
                    sl = slice(day * 96, (day + 1) * 96)
                    selected = keep[sl]
                    record = row['days'][day]
                    equal(selected.sum(), record['common_samples'])
                    assert record['accepted'] == (selected.sum() >= 48)
                    if record['accepted']:
                        o, p = observed[sl, j][selected].mean(), data[sl, j][selected].mean()
                        equal(o, record['observed'])
                        equal(p, record['means'][name])
                        daily_obs.append(o)
                        daily_pred.append(p)
                        daily_rows += 1
                metrics(np.array(daily_obs), np.array(daily_pred), row['daily'][name]['daily_mean'])
                all_daily[name][0].extend(daily_obs)
                all_daily[name][1].extend(daily_pred)
                tide = row['branches'][name]['tidal']
                if tide.get('interpretable'):
                    h = (times[keep] - times[keep].mean()) / 3600.
                    omega = 28.9841042 * np.pi / 180.
                    basis = np.column_stack([np.ones(len(h)), h / np.ptp(h), np.cos(omega*h), np.sin(omega*h), np.cos(2*np.pi*h/24), np.sin(2*np.pi*h/24)])
                    # Solve model and observation independently rather than as a combined RHS.
                    pfit = np.linalg.lstsq(basis, pred, rcond=None)[0]
                    ofit = np.linalg.lstsq(basis, obs, rcond=None)[0]
                    pa, oa = np.hypot(*pfit[2:4]), np.hypot(*ofit[2:4])
                    equal(pa / oa, tide['amplitude_ratio'])
                    lag = ((np.arctan2(pfit[3], pfit[2]) - np.arctan2(ofit[3], ofit[2]) + np.pi) % (2*np.pi) - np.pi) / omega
                    equal(lag, tide['peak_lag_hours_model_late_positive'])
                    tidal_fits += 1
        for name, (obs, pred) in all_daily.items():
            obs, pred = np.array(obs), np.array(pred)
            aggregate = records['all_stations'][name]
            metrics(obs, pred, aggregate['daily_mean'])
            use = obs > 0
            equal(np.mean(abs(pred[use] - obs[use]) / obs[use]), aggregate['relative_daily_mae'])
        for contrast in records['comparisons']:
            a, b = contrast['baseline'], contrast['candidate']
            changes, days = [], []
            for row in records['stations'].values():
                changes.append(row['daily'][b]['daily_mean']['mae'] - row['daily'][a]['daily_mean']['mae'])
                days.extend(abs(d['means'][b] - d['observed']) - abs(d['means'][a] - d['observed']) for d in row['days'] if d['accepted'])
            for label, predicate in [('improved', lambda x: x < 0), ('worse', lambda x: x > 0), ('tied', lambda x: x == 0)]:
                equal(sum(predicate(x) for x in changes), contrast['station_counts'][label])
                equal(sum(predicate(x) for x in days), contrast['daily_counts'][label])

receipt = {'signature': report['signature'], 'station_branch_panels': panels, 'accepted_daily_branch_rows': daily_rows, 'tidal_fits': tidal_fits, 'transport_intervals': intervals, 'numeric_checks': checks, 'discrepancies': 0, 'scope': 'Independent NumPy arithmetic using saved traces and the earlier matched observation arrays: masks, station/daily/aggregate error, harmonic amplitudes/lags, harm counts, per-interval raw and explained inventory ledgers. No research scoring imports. Does not independently reconstruct each underlying hydraulic flux or establish forecast independence.'}
(root / 'independent-audit.json').write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps(receipt))
