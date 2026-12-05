"""Compare segmented resetting with the complete RiverTracer on frozen field curves."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import tempfile
import time
import tomllib

import numpy as np

import field_curves as field

HERE = Path(__file__).resolve().parent


def persistent(segments, releases, *, dt_seconds, seed, horizon, engine, scratch):
    """One continuous native river for each observation prefix, with no lateral reset.

    Prefix replays give intermediate station first passages without adding an
    alternative transport law. All elements within a prefix retain parcel state.
    """
    arrivals, budgets = {}, {}
    for count in range(1, len(segments) + 1):
        selected = segments[:count]
        ends = np.cumsum([s['length_m'] for s in selected]).tolist()
        starts = [0.0] + ends[:-1]
        tracer = engine.RiverParcels(starts, ends, [s['width_m'] for s in selected], 0.0, seed)
        fields = []
        for name, unit, values in (
            ('velocity', 'm/s', [s['velocity_m_s'] for s in selected]),
            ('volume', 'm3', [s['width_m'] * s['depth_m'] * s['length_m'] for s in selected]),
            ('dispersion', 'm2/s', [0.0] * count),
            ('lateral_mixing', 'm2/s', [s['lateral_mixing_m2s'] for s in selected]),
            ('storage_ratio', '1', [s['storage_ratio'] for s in selected]),
        ):
            fields.append((name, unit, False, values * 2))
        path = Path(scratch) / f'prefix-{count}.fdf'
        engine.write_field_file(str(path), 'river', 1, count, 1, 2, 0,
                                math.ceil(horizon), fields)
        tracer.load_day(str(path))
        tracer.add_hydrograph(0.0, releases.tolist(), [1.0 / len(releases)] * len(releases))
        outflow, t = [], 0.0
        while t < horizon:
            t = min(horizon, t + dt_seconds)
            tracer.step_to(t)
            outflow.extend(tracer.take_outflow())
            if len(outflow) == len(releases):
                break
        balance = tracer.mass_balance()
        total = sum(balance[k] for k in ('in_water', 'past_end', 'decayed', 'to_air', 'recovered'))
        residual = balance['released'] - total
        if abs(residual) > 1e-9 or abs(balance['released'] - 1.0) > 1e-9:
            raise ValueError('Native field replay mass budget failed')
        if len(outflow) > len(releases) or any(abs(m - 1 / len(releases)) > 1e-12 for _, m in outflow):
            raise ValueError('Parcel cardinality/mass changed in conservative replay')
        values = np.full(len(releases), np.nan)
        values[:len(outflow)] = sorted(t / 3600 for t, _ in outflow)
        site = selected[-1]['to_site']
        arrivals[site] = values
        budgets[site] = {'mass_balance': balance, 'residual': residual,
                         'outflow_mass': sum(m for _, m in outflow), 'final_engine_time': t}
    return arrivals, budgets


def run(output, plan_path=HERE / 'persistent_plan.json'):
    import fdmr_py

    output, plan_path = Path(output), Path(plan_path)
    if output.exists():
        raise FileExistsError('Use a new result directory')
    plan = json.loads(plan_path.read_text(encoding='utf-8'))
    source = field.SOURCE
    paths = [source / 'curves.json', source / 'hydraulics.toml']
    hashes = {p.name: field.sha(p) for p in paths}
    curves = {c['case']: c for c in json.loads(paths[0].read_text(encoding='utf-8'))['cases']}
    hydraulics = tomllib.loads(paths[1].read_text(encoding='utf-8'))['site']
    started = datetime.now(timezone.utc).isoformat()
    cpu, wall = time.process_time(), time.monotonic()
    rows, arrays = [], {}
    with tempfile.TemporaryDirectory() as scratch:
        for case_id in plan['cases']:
            case = curves[case_id]
            sites = {s['site']: s for s in case['sites']}
            first = sites[plan['sites'][0]]
            settings = [('primary', plan)] + [(f'check{i}', c) for i, c in enumerate(plan['checks'])
                                             if c['case'] == case_id]
            for label, setting in settings:
                n, dt, seed = (setting[k] for k in ('parcels', 'dt_seconds', 'seed'))
                releases = np.ceil(field.sample_curve(first['time_hours'], first['conservative_ppb'],
                                  n, seed) * 3600 / dt) * dt
                horizon = max(first['time_hours']) * 3600 + plan['horizon_days_after_last_input'] * 86400
                variants = plan['variants'] if label == 'primary' else plan['variants'][:1]
                for variant in variants:
                    reset, segments = field.route(case, hydraulics, plan['sites'], variant,
                        parcels=n, dt_seconds=dt, seed=seed,
                        horizon_days=plan['horizon_days_after_last_input'], engine=fdmr_py,
                        release_times_seconds=releases)
                    continuous, budgets = persistent(segments, releases, dt_seconds=dt, seed=seed,
                        horizon=horizon, engine=fdmr_py, scratch=scratch)
                    for engine_name, predicted in zip(plan['engines'], (reset, continuous), strict=True):
                        for site_id, times in predicted.items():
                            observed = sites[site_id]
                            metrics, histogram = field.full_mass_summary(times, observed['time_hours'],
                                                                         observed['conservative_ppb'])
                            key = f'{case_id}_{label}_{variant}_{engine_name}_{site_id}'
                            arrays[key + '_arrivals_h'] = times
                            arrays[key + '_bin_edges_h'], arrays[key + '_pred_per_h'], arrays[key + '_obs_per_h'] = histogram
                            rows.append({'case': case_id, 'river': case['river'], 'site': site_id,
                                'variant': variant, 'run': label, 'engine': engine_name,
                                'settings': {'parcels': n, 'dt_seconds': dt, 'seed': seed},
                                'segments': segments[:plan['sites'].index(site_id)], 'metrics': metrics,
                                'native_budget': budgets.get(site_id) if engine_name == plan['engines'][1] else None,
                                'source_report_recovery_ratio': observed['recovery']})
                    print(json.dumps({'case_completed': case_id, 'run': label, 'variant': variant}), flush=True)
    if hashes != {p.name: field.sha(p) for p in paths}:
        raise ValueError('Input sources changed during run')
    output.mkdir(parents=True)
    np.savez_compressed(output / 'curves.npz', **arrays)
    result = {'schema': 1, 'started_utc': started, 'completed_utc': datetime.now(timezone.utc).isoformat(),
        'cpu_seconds': time.process_time() - cpu, 'wall_seconds': time.monotonic() - wall,
        'plan': plan, 'plan_sha256': field.sha(plan_path), 'source_sha256': hashes,
        'code_sha256': {'persistent_curves.py': field.sha(__file__), 'field_curves.py': field.sha(field.__file__)},
        'native_module_sha256': field.sha(fdmr_py.__file__), 'curves_sha256': field.sha(output / 'curves.npz'),
        'results': rows,
        'limitations': [
            'Previously used Maryland data; no independent held-out or Sacramento skill claim.',
            'Bridge measurements remain sparse section proxies, not surveyed reach volumes.',
            'Dye-centroid variant conditions on observed travel and tests shape only.',
            'No storage, bend, or geometry coefficient fitted or selected from outcomes.',
            'First-site input times rounded up by less than one step in BOTH engines.',
            'Native engine differs in RNG ordering and crossing-step treatment as well as lateral persistence.',
            'The first downstream station has no internal join in either engine and is a numerical null control.',
            'Uniform initial lateral distribution is a shared unobserved assumption; continuity is not proof of the true transverse plume.',
            'Compare aggregate distributions only: native arrival arrays are sorted, not paired parcel identities across engines.',
            'Observed curve shape is conditional on measured support; unknown field tails are not assumed zero.',
            'Each station is a separate prefix replay; no station resets occur inside any replay.']}
    (output / 'results.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--plan', type=Path, default=HERE / 'persistent_plan.json')
    args = parser.parse_args()
    result = run(args.output, args.plan)
    print(json.dumps({'rows': len(result['results']), 'cpu_seconds': result['cpu_seconds'],
                      'plan_sha256': result['plan_sha256']}))
