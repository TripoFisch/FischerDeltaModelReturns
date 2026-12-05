import hashlib
import json
from pathlib import Path
import numpy as np

root = Path(__file__).resolve().parent / 'martinez-filtering'
results = json.loads((root / 'results.json').read_text())
plan = json.loads((root / 'declaration.json').read_text())['plan']
support = np.load(root / 'shared-support.npz')
assert hashlib.sha256((root / 'shared-support.npz').read_bytes()).hexdigest() == results['support_sha256']
checks = rows = days = 0

def equal(actual, expected):
    global checks
    assert np.isclose(actual, expected, rtol=1e-11, atol=1e-8), (actual, expected)
    checks += 1

for event, report in results['events'].items():
    data = np.load(root / (event + '.npz'))
    assert np.array_equal(data['times'], support[event + '_times'])
    for panel, candidates in {'model_only': plan['branches'] + ['raw_qual', 'archive_prescribed'], 'causal_baselines': plan['branches'] + ['raw_qual', 'archive_prescribed', 'persistence', 'preceding_25h_mean', 'previous_24h_repeat']}.items():
        mask = np.isfinite(data['observed']) & (data['observed'] >= 0)
        for branch in candidates:
            mask &= np.isfinite(data[branch]) & (data[branch] >= 0)
        assert np.array_equal(mask, support[event + '_' + panel + '_mask'])
        for index, station in enumerate(plan['stations']):
            score = report['panels'][panel]['stations'][station]
            keep = mask[:, index]
            equal(keep.sum(), score['common_samples'])
            for branch in candidates:
                observed = data['observed'][keep, index]
                predicted = data[branch][keep, index]
                error = predicted - observed
                recorded = score['branches'][branch]
                for metric, actual in [('mae', np.abs(error).mean()), ('rmse', np.sqrt(np.mean(error**2))), ('bias', error.mean()), ('centered_rmse', np.std(error))]:
                    equal(actual, recorded[metric])
                rows += 1
                daily_observed, daily_predicted = [], []
                for day in range(14):
                    selected = keep[day*96:(day+1)*96]
                    row = score['days'][day]
                    equal(selected.sum(), row['common_samples'])
                    assert row['accepted'] == (selected.sum() >= 48)
                    if selected.sum() >= 48:
                        obs = data['observed'][day*96:(day+1)*96, index][selected].mean()
                        pred = data[branch][day*96:(day+1)*96, index][selected].mean()
                        equal(obs, row['observed'])
                        equal(pred, row['means'][branch])
                        daily_observed.append(obs)
                        daily_predicted.append(pred)
                        days += 1
                errors = np.asarray(daily_predicted) - np.asarray(daily_observed)
                equal(np.abs(errors).mean(), score['daily'][branch]['daily_mean']['mae'])

aggregate_panels = budget_rows = 0
water_sum_rounding = {}
for event, report in results['events'].items():
    data = np.load(root / (event + '.npz'))
    for panel, detail in report['panels'].items():
        mask = support[event + '_' + panel + '_mask']
        groups = {'all_stations': plan['stations'], **plan['fixed_groups']}
        for group, stations in groups.items():
            recorded = detail['all_stations'] if group == 'all_stations' else detail['regions'][group]
            for branch in recorded:
                observed, predicted = [], []
                for station in stations:
                    j = plan['stations'].index(station)
                    for day in range(14):
                        sl = slice(day * 96, (day + 1) * 96)
                        keep = mask[sl, j]
                        if keep.sum() >= 48:
                            observed.append(data['observed'][sl, j][keep].mean())
                            predicted.append(data[branch][sl, j][keep].mean())
                obs, pred = np.asarray(observed), np.asarray(predicted)
                err = pred - obs
                for metric, actual in [('n', len(err)), ('mae', abs(err).mean()), ('rmse', np.sqrt(np.mean(err**2))), ('bias', err.mean()), ('centered_rmse', err.std())]:
                    equal(actual, recorded[branch]['daily_mean'][metric])
                positive = obs > 0
                equal(np.mean(abs(err[positive]) / obs[positive]), recorded[branch]['relative_daily_mae'])
                equal(positive.sum(), recorded[branch]['relative_n'])
                aggregate_panels += 1
        for contrast in detail['contrasts']:
            station_delta, day_delta = [], []
            a, b = contrast['baseline'], contrast['candidate']
            for station in plan['stations']:
                row = detail['stations'][station]
                station_delta.append(row['daily'][b]['daily_mean']['mae'] - row['daily'][a]['daily_mean']['mae'])
                for day in row['days']:
                    if day['accepted']:
                        day_delta.append(abs(day['means'][b] - day['observed']) - abs(day['means'][a] - day['observed']))
            for label, predicate in [('improved', lambda x: x < 0), ('worse', lambda x: x > 0), ('tied', lambda x: x == 0)]:
                equal(sum(predicate(x) for x in station_delta), contrast['station_counts'][label])
                equal(sum(predicate(x) for x in day_delta), contrast['daily_counts'][label])
    reference = report['budgets']['frozen_control']
    for branch in plan['branches']:
        row = report['budgets'][branch]
        expected_in = sum(float(q) * float(c) * 300.0 for q, c in zip(data['martinez_qin_m3s'], data[branch + '_boundary_5min']))
        equal(expected_in, row['martinez_incoming_EC_volume'])
        water64 = sum(float(q) for q in data['martinez_qin_m3s']) * 300.0
        reported_water = row['martinez_incoming_water_m3']
        relative_rounding = abs(water64 - reported_water) / max(1.0, abs(water64))
        assert relative_rounding <= 5 * np.finfo(np.float32).eps
        checks += 1
        water_sum_rounding[event] = {'saved_Q_float64_integral_m3': water64, 'reported_float32_integral_m3': reported_water, 'relative_rounding': relative_rounding}
        check = row['check']
        residual = check['mass_end'] - check['mass_start'] - check['in'] + check['out']
        equal(residual, check['unaccounted'])
        equal(abs(residual) / (abs(check['mass_start']) + abs(check['in']) + abs(check['out'])), row['normalized_residual'])
        equal(check['mass_start'], reference['check']['mass_start'])
        budget_rows += 1

receipt = {'signature': results['signature'], 'station_branch_panels': rows,
           'accepted_daily_branch_rows': days, 'numeric_checks': checks, 'discrepancies': 0,
           'aggregate_region_branch_panels': aggregate_panels, 'budget_rows': budget_rows,
           'water_integral_precision': {'note': 'Executed water-only integral accumulates float32 Q; independently summing saved Q in float64 reveals the rounding below. Accepted within explicit 5*float32 epsilon relative tolerance; no model or score changes. All other equal checks use rtol=1e-11, atol=1e-8.', 'events': water_sum_rounding},
           'scope': 'Independent NumPy recomputation of shared masks, sample counts, quarter-hour MAE/RMSE/bias/centered RMSE, daily means/MAE, overall/regional daily metrics and relative MAE, all contrast harm counts, saved Martinez incoming EC-volume integrals and raw inventory residuals; no research metric imports.'}
(root / 'independent-audit.json').write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps(receipt))

