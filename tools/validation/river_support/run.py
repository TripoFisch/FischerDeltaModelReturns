"""Carry explicitly bounded missing forcing through conservative river state."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time

import numpy as np

import interval_state

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
INDEPENDENT = HERE.parent / 'river_independent'
sys.path.insert(0, str(INDEPENDENT))
try:
    spec = importlib.util.spec_from_file_location('support_independent_runner', INDEPENDENT / 'run.py')
    independent = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = independent
    spec.loader.exec_module(independent)
finally:
    sys.path.pop(0)
causal, DAY = independent.causal, 86400


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def interval_metrics(t, observed, lo, hi, start, end):
    mask = (t >= start) & (t < end) & np.isfinite(observed) & np.isfinite(lo) & np.isfinite(hi)
    widths = hi[mask] - lo[mask]
    return {'pairs': int(mask.sum()),
        'fraction_inside_forcing_only_interval': float(np.mean((observed[mask] >= lo[mask] - 1e-8) &
            (observed[mask] <= hi[mask] + 1e-8))) if mask.any() else None,
        'mean_width_m3s': float(np.mean(widths)) if len(widths) else None,
        'maximum_width_m3s': float(np.max(widths)) if len(widths) else None,
        'meaning': 'Descriptive forcing-scenario interval; not probabilistic coverage and not a bound on structural or observational error.'}


def prepare(april, sources, origin, primary, positions, fits, transit):
    means = {n: causal.base.baseline(s, origin=origin) for n, s in sources.items()}
    old = causal.existing_lags(primary, positions, means)
    pars = causal.parameters(fits, positions, means, transit['fits'], old, local=False)
    maxima = {}
    for name in ('11390500', 'feather_below_yuba', 'bear'):
        s = sources[name]
        mask = (s.times >= origin - 3 * DAY) & (s.times < origin) & np.isfinite(s.values)
        if not mask.any():
            raise ValueError('No pre-origin source support for cap: ' + name)
        maxima[name] = float(np.max(s.values[mask]))
    return {'origin': origin, 'means': means, 'parameters': pars, 'preorigin72h_native_maxima_m3s': maxima}


def aligned_sources(series, grid, pars):
    return {n: causal.model.sample(series[n], grid, pars['tributary_lag_s'].get(n, 0.))
        for n in ('11390500', 'feather_below_yuba', 'bear')}


def stage_inputs(components):
    return np.column_stack((components['11390500'], components['feather_below_yuba'] + components['bear']))


def run(april, observations, output, plan_path=HERE / 'plan.json'):
    april, observations, output, plan_path = map(Path, (april, observations, output, plan_path))
    if output.exists():
        raise FileExistsError('Preserve previous result; use a new directory')
    plan = read(plan_path)
    source_plan = (HERE / plan['source_plan']).resolve()
    if sha(source_plan) != plan['source_plan_sha256']:
        raise ValueError('Original source plan changed')
    series, quality, closure = independent.sources(observations, source_plan)
    oldplan = read(HERE.parent / 'river_causal/plan.json')
    april_series, _, april_hashes = causal.bypass.original_april(april)
    april_means = {n: causal.base.baseline(s, origin=causal.bypass.epoch(oldplan['periods']['april']['origin_utc']))
        for n, s in april_series.items()}
    transit = causal.transit.load_plan(HERE.parent / 'river_budget/transit_plan.toml', april,
        {n: april_means[n] for n in ('feather_below_yuba', 'bear', 'american')})
    fits = causal.historical_fits(april, oldplan)
    positions = read(april / 'river_geometry.json')['gauges_m']
    primary = read(HERE.parent / 'river_budget/results/primary.json')
    prepared = {name: prepare(april, series, causal.bypass.epoch(plan[key]['origin_utc']), primary,
        positions, fits, transit) for name, key in [('artificial', 'artificial_control'), ('real', 'real_case')]}
    paths = [Path(__file__), HERE / 'interval_state.py', plan_path, INDEPENDENT / 'run.py', INDEPENDENT / 'common.py',
        HERE.parent / 'river_causal/model.py', HERE.parent / 'river_causal/run.py',
        ROOT / 'python/fdmr_plugins/river_routing/causal.py']
    code = {str(p.relative_to(ROOT)): sha(p) for p in paths}
    declaration = {'schema': 1, 'declared_before_new_scores_utc': datetime.now(timezone.utc).isoformat(),
        'plan': plan, 'plan_sha256': sha(plan_path), 'source_closure': closure, 'april_source_sha256': april_hashes,
        'prepared': prepared, 'code_sha256': code}
    output.mkdir(parents=True)
    (output / 'declaration.json').write_text(json.dumps(declaration, indent=2, allow_nan=False) + '\n')
    started = time.process_time()
    report = {'schema': 1, 'declaration_sha256': sha(output / 'declaration.json'), 'source_quality': quality,
        'artificial': [], 'real': {}, 'limitations': [
            'Conditional forcing-only scenarios, not probabilities or calibrated forecast intervals.',
            'The artificial July control was already scored; its unmasked model trajectory is numerical truth, not observed river truth.',
            'June17 was chosen from an already screened source-support/pulse cluster before new candidate scoring; no untouched all-development holdout claim.',
            'No target gap is filled and no target post-origin value enters a predicted upper route.',
            'Intervals omit initial-state, parameter, geometry, observation and unknown lateral uncertainties.',
            'Known inflows are never capped. Missing-input cap assumptions can fail; violations remain in the report.',
            'Original strict-reset results and earlier no-support gates remain unchanged.',
            'Crest timing remains censored when actual target/filter support is insufficient.']}
    arrays = {}
    for kind, event in prepared.items():
        origin, pars = event['origin'], event['parameters']
        end = origin + plan['score_days'] * DAY
        grid = np.arange(origin - plan['history_days'] * DAY, end + plan['filter_padding_days'] * DAY, plan['step_s'], dtype=float)
        original = aligned_sources(series, grid, pars)
        ks = [pars['storage_segment_k_s'][n] for n in ('wilkins_feather', 'feather_verona')]
        truth, truth_budget = causal.model.cascade(grid, stage_inputs(original), ks)
        arrays[kind + '_times'] = grid
        arrays[kind + '_strict_storage'] = truth[:, -1]
        if kind == 'artificial':
            in_window = (grid >= origin) & (grid < end)
            if not all(np.isfinite(v[in_window]).all() for v in original.values()):
                raise ValueError('Declared numerical control has missing forcing inside its score window')
            for hours in plan['artificial_control']['gap_durations_hours']:
                gap_start = origin + plan['artificial_control']['gap_start_hours_after_origin'] * 3600
                gap_end = gap_start + hours * 3600
                mask = (grid >= gap_start) & (grid < gap_end)
                hidden = {n: q.copy() for n, q in original.items()}
                name = plan['artificial_control']['component']
                hidden[name][mask] = np.nan
                strict, strict_budget = causal.model.cascade(grid, stage_inputs(hidden), ks)
                arrays[f'artificial_{hours}h_strict'] = strict[:, -1]
                for factor in plan['forcing_upper_multipliers']:
                    caps = {n: max(plan['minimum_upper_m3s'], factor * q) for n, q in event['preorigin72h_native_maxima_m3s'].items()}
                    q, _incoming, bounds, _, diagnosis = interval_state.propagate(grid, hidden, caps,
                        plan['component_stage'], ks, causal.model.cascade)
                    selected = in_window & np.isfinite(truth[:, -1]) & np.isfinite(q['point'][:, -1])
                    widths = q['upper'][:, -1] - q['lower'][:, -1]
                    recovered = np.flatnonzero((grid >= gap_end) & np.isfinite(widths) & (widths <= .01 * event['means']['11425500']))
                    known_truth = original[name][mask]
                    low, high = bounds[name]['lower'][mask], bounds[name]['upper'][mask]
                    row = {'gap_hours': hours, 'upper_multiplier': factor,
                        'source_truth_outside_assumed_bounds': int(np.count_nonzero((known_truth < low) | (known_truth > high))),
                        'model_truth_interval': interval_metrics(grid, truth[:, -1], q['lower'][:, -1], q['upper'][:, -1], origin, end),
                        'point_rmse_against_unmasked_model_m3s': float(np.sqrt(np.mean((q['point'][selected, -1] - truth[selected, -1]) ** 2))) if selected.any() else None,
                        'strict_available_samples': int(np.count_nonzero(in_window & np.isfinite(strict[:, -1]))),
                        'persistent_available_samples': int(np.count_nonzero(in_window & np.isfinite(q['point'][:, -1]))),
                        'unmasked_available_samples': int(np.count_nonzero(in_window & np.isfinite(truth[:, -1]))),
                        'first_post_gap_width_below_1pct_preorigin_verona_hours': float((grid[recovered[0]] - gap_end) / 3600) if len(recovered) else None,
                        'strict_budget': strict_budget, 'unmasked_budget': truth_budget, 'interval_diagnostic': diagnosis}
                    report['artificial'].append(row)
                    for scenario, value in q.items():
                        arrays[f'artificial_{hours}h_cap{factor}_{scenario}'] = value[:, -1]
            print(json.dumps({'completed': kind, 'rows': len(report['artificial'])}), flush=True)
        else:
            old, _ = causal.model.predict(grid, series, event['means'], pars, local=False)
            anchor = event['means']['11425500'] - sum(event['means'][n] for n in plan['components'])
            candidates = independent.alternatives(old['verona'], anchor)
            observed = causal.model.sample(series['11425500'], grid)
            arrays['real_observed_verona'] = observed
            report['real']['interval_scenarios'] = {}
            for factor in plan['forcing_upper_multipliers']:
                caps = {n: max(plan['minimum_upper_m3s'], factor * q) for n, q in event['preorigin72h_native_maxima_m3s'].items()}
                q, _incoming, _bounds, _, diagnosis = interval_state.propagate(grid, original, caps,
                    plan['component_stage'], ks, causal.model.cascade)
                candidates['persistent_state_held_input_absolute'] = q['point'][:, -1]
                report['real']['interval_scenarios'][str(factor)] = {
                    'diagnostic': diagnosis,
                    'native_forcing_only_observation_comparison': interval_metrics(grid, observed, q['lower'][:, -1], q['upper'][:, -1], origin, end)}
                for scenario, value in q.items():
                    arrays[f'real_cap{factor}_{scenario}'] = value[:, -1]
            ft, fo = independent.godin(grid, observed)
            filtered = {n: independent.godin(grid, q)[1] for n, q in candidates.items()}
            report['real']['matched_native'] = independent.scores(grid, observed, candidates, origin, end, event['means']['11425500'], plan['step_s'])
            report['real']['matched_godin_retrospective'] = independent.scores(ft, fo, filtered, origin, end, event['means']['11425500'], 3600)
            report['real']['own_support_native'] = {n: independent.scores(grid, observed, {n: q}, origin, end,
                event['means']['11425500'], plan['step_s']) for n, q in candidates.items()}
            report['real']['own_support_warning'] = 'Own-support scores use different samples and cannot be compared as candidate improvements.'
            for n, q in candidates.items():
                arrays['real_' + n] = q
            arrays['real_godin_times'], arrays['real_godin_observed'] = ft, fo
            for n, q in filtered.items():
                arrays['real_godin_' + n] = q
            print(json.dumps({'completed': kind}), flush=True)
    _, _, after = independent.sources(observations, source_plan)
    if after != closure or any(sha(ROOT / p) != h for p, h in code.items()):
        raise ValueError('Frozen source or implementation changed while scoring')
    np.savez_compressed(output / 'trajectories.npz', **arrays)
    report['trajectories_sha256'] = sha(output / 'trajectories.npz')
    report['cpu_seconds'] = time.process_time() - started
    (output / 'results.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('april', 'observations', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--plan', type=Path, default=HERE / 'plan.json')
    args = parser.parse_args()
    run(args.april, args.observations, args.output, args.plan)
