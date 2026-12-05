"""Independent NumPy audit of saved traces; imports no experiment metrics."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def audit(folder):
    result = json.loads((folder / 'results.json').read_text())
    declaration = json.loads((folder / 'declaration.json').read_text())
    checked = 0
    panels = 0
    daily_rows = 0
    max_residual = 0.
    support = np.load(folder / 'common-support.npz')

    def same(actual, expected):
        nonlocal checked
        checked += 1
        if expected is None:
            assert actual is None
        else:
            assert np.isclose(actual, expected, rtol=2e-12, atol=2e-9), (actual, expected)

    def errors(actual, model, observed):
        same(actual['n'], len(model))
        if not len(model):
            return
        error = model-observed
        bias = error.mean()
        for key, value in {
            'mae': abs(error).mean(), 'rmse': np.sqrt(np.square(error).mean()),
            'bias': bias, 'centered_rmse': np.sqrt(np.square(error-bias).mean()),
            'mean_model': model.mean(), 'mean_observed': observed.mean(),
            'sd_model': model.std(), 'sd_observed': observed.std(),
        }.items():
            same(actual[key], value)

    case_summary = {}
    for case, event in result['events'].items():
        receipt = json.loads((folder / (case+'.json')).read_text())
        assert receipt['trace_sha256'] == sha(folder / (case+'.npz'))
        assert all(item['exact'] for item in receipt['parity'].values())
        arrays = np.load(folder / (case+'.npz'))
        times, observations = arrays['times'], arrays['observed']
        origin = int(times[0])-900
        assert np.array_equal(times, origin+np.arange(1, 1345)*900)
        assert np.array_equal(times, support[case+'_times'])
        for name, panel in event['panels'].items():
            names = list(panel['all_stations'])
            full_mask = np.isfinite(observations) & (observations >= 0)
            for branch in names:
                full_mask &= np.isfinite(arrays[branch]) & (arrays[branch] >= 0)
            assert np.array_equal(full_mask, support[case+'_'+name])
            station_days = {}
            for j, station in enumerate(declaration['plan']['stations']):
                row = panel['stations'][station]
                keep = full_mask[:, j]
                same(row['common_samples'], keep.sum())
                station_days[station] = []
                for day in range(14):
                    mask = keep & (times > origin+day*86400) & (times <= origin+(day+1)*86400)
                    actual = row['days'][day]
                    same(actual['common_samples'], mask.sum())
                    assert actual['accepted'] == (mask.sum() >= 48)
                    if mask.sum() >= 48:
                        observed = observations[mask, j].mean()
                        same(actual['observed'], observed)
                        means = {branch: arrays[branch][mask, j].mean() for branch in names}
                        for branch, value in means.items():
                            same(actual['means'][branch], value)
                            daily_rows += 1
                        station_days[station].append((observed, means))
                for branch in names:
                    panels += 1
                    errors(row['branches'][branch], arrays[branch][keep, j], observations[keep, j])
                regimes = {
                    'days_1_3': times <= origin+3*86400,
                    'days_4_7': (times > origin+3*86400) & (times <= origin+7*86400),
                    'days_8_14': times > origin+7*86400,
                    'positive_channel_flow': arrays['own_flow'][:, j] > 1.,
                    'negative_channel_flow': arrays['own_flow'][:, j] < -1.,
                    'slack_channel_flow': abs(arrays['own_flow'][:, j]) <= 1.,
                }
                for regime, mask in regimes.items():
                    mask &= keep
                    same(row['regimes'][regime]['common_samples'], mask.sum())
                    for branch in names:
                        errors(row['regimes'][regime]['branches'][branch], arrays[branch][mask, j], observations[mask, j])
            groups = {'all': declaration['plan']['stations'], **declaration['plan']['fixed_groups']}
            for group, stations in groups.items():
                target = panel['all_stations'] if group == 'all' else panel['regions'][group]
                days = [value for station in stations for value in station_days[station]]
                observed = np.array([value[0] for value in days])
                for branch in names:
                    model = np.array([value[1][branch] for value in days])
                    errors(target[branch]['daily_mean'], model, observed)
                    positive = observed > 0
                    same(target[branch]['relative_n'], positive.sum())
                    same(target[branch]['relative_daily_mae'], np.mean(abs(model[positive]-observed[positive])/observed[positive]) if positive.any() else None)
            for contrast in panel['contrasts']:
                old, new = contrast['baseline'], contrast['candidate']
                for station_change in contrast['station_changes']:
                    days = station_days[station_change['station']]
                    delta = np.mean([abs(row[1][new]-row[0])-abs(row[1][old]-row[0]) for row in days])
                    same(station_change['candidate_minus_baseline_daily_mae'], delta)
                for day_change in contrast['daily_changes']:
                    row = panel['stations'][day_change['station']]['days'][day_change['day']-1]
                    same(day_change['candidate_minus_baseline_absolute_error'], abs(row['means'][new]-row['observed'])-abs(row['means'][old]-row['observed']))
        for branch, budget in receipt['branches'].items():
            check = budget['check']
            normalization = max(1., abs(check['mass_start'])+abs(check['in'])+abs(check['out'])+abs(check.get('assimilated', 0.)))
            residual = abs(check['unaccounted'])/normalization
            same(budget['normalized_residual'], residual)
            assert residual <= 1e-6
            max_residual = max(max_residual, residual)
            # Check the signed whole-interval ledger independently, allowing sum-order roundoff.
            expected = check['mass_end']-check['mass_start']-check['in']+check['out']-check.get('assimilated', 0.)
            assert abs(expected-check['unaccounted']) <= 1e-12*normalization
            if 'analysis_inventory_increments_sum' in budget:
                same(budget['analysis_inventory_increments_sum'], sum(row['salt_added'] for row in budget['analysis']))
                same(budget['analysis_inventory_increments_sum'], budget['analysis_window_check'].get('assimilated', 0.))
        case_summary[case] = {'physical_common_samples': int(support[case+'_models'].sum()),
            'causal_baseline_common_samples': int(support[case+'_causal_baselines'].sum()),
            'physical_expected_samples': int(observations.size)}
    return {'passed': True, 'checks': checked, 'station_branch_panel_rows': panels,
        'accepted_daily_branch_rows': daily_rows, 'max_normalized_inventory_residual': max_residual,
        'case_support': case_summary, 'scope': 'No research metric imports. Exact saved masks, all daily and quarter-hour errors, regimes, regional aggregates, harms and analysis ledgers. Tidal least-squares implementation is reviewed separately, not independently reimplemented here.',
        'sha256': {str(path.name): sha(path) for path in folder.glob('*') if path.suffix in ('.json', '.npz') and path.name != 'independent-audit.json'},
        'auditor_sha256': sha(__file__)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    receipt = audit(args.out)
    (args.out/'independent-audit.json').write_text(json.dumps(receipt, indent=2)+'\n')
    print(json.dumps({key: value for key, value in receipt.items() if key not in ('sha256', 'case_support')}, indent=2))
