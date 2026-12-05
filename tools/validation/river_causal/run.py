"""Bounded offline Sacramento causal-routing comparison on frozen public data."""
from __future__ import annotations

import argparse
import importlib.util
import json
import sqlite3
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'python'))


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    out = importlib.util.module_from_spec(spec)
    sys.modules[name] = out
    spec.loader.exec_module(out)
    return out


bypass = module('causal_bypass', HERE.parent / 'river_operations/bypass.py')
base, ledger = bypass.base, bypass.ledger
transit = module('causal_transit', HERE.parent / 'river_budget/transit.py')
model = module('causal_experiment_model', HERE / 'model.py')
STATIONS = ('11390500', '11425500', '11447650')
JOINS = {'feather': 353997.1, 'american': 385813.1}


def historical_fits(april, plan):
    start = bypass.epoch(plan['geometry_measurement_start_utc'])
    stop = bypass.epoch(plan['geometry_measurement_cutoff_utc'])
    fits = {}
    with sqlite3.connect((april / 'observations.sqlite').resolve().as_uri() + '?mode=ro&immutable=1', uri=True) as db:
        for site in STATIONS:
            rows = np.asarray(db.execute('SELECT t,flow,area,width,velocity FROM channel_measurements '
                "WHERE source='usgs' AND site=? AND t>=? AND t<? ORDER BY t", (site, start, stop)).fetchall(), float)
            valid = np.isfinite(rows).all(axis=1) & (rows[:, 1:] > 0).all(axis=1)
            fits[site] = transit.fit_area(rows[valid, :3])
            fits[site]['incomplete_or_nonpositive_rows_excluded'] = int((~valid).sum())
    return fits


def existing_lags(primary, positions, means):
    # Native fdmr_py is an import dependency of ChannelShape; the actual wave
    # rule is reused rather than copied or silently replaced by a new fit.
    from fdmr_plugins.river_routing import model as production
    from fdmr_plugins.river_routing.channel import ChannelShape
    first = positions[STATIONS[0]]
    records = [production.GaugeRecord(positions[s] - first,
        ChannelShape(**primary['channel_shapes'][s]), [means[s]]) for s in STATIONS]
    elements = production.elements_for(positions[STATIONS[-1]] - first, 1000.)
    _, _, _, travel = production._waves(elements, records, [[means[s]] for s in STATIONS], [1., 1.], [1., 1.])
    def at(x):
        return float(np.interp(x - first, [0, *[e.end for e in elements]], [0, *travel]))
    feather = at(JOINS['feather'])
    verona, freeport, american = at(positions['11425500']), at(positions['11447650']), at(JOINS['american'])
    return {
        'verona': {'11390500': verona, 'feather_below_yuba': verona - feather, 'bear': verona - feather},
        'freeport': {'11390500': freeport, 'feather_below_yuba': freeport - feather,
                     'bear': freeport - feather, 'american': freeport - american},
        'freeport_local': {'11425500': freeport - verona, 'american': freeport - american},
    }


def parameters(fits, positions, means, tributary_fits, existing, *, local=False):
    lengths = {'feather_fsb_to_bear': 14285.9, 'bear_gauge_to_feather': 19181.2,
               'feather_bear_to_sacramento': 19934.1, 'american_gauge_to_sacramento': 36349.9}
    specs = {'feather_fsb_to_bear': ('gridley_historical', means['feather_below_yuba']),
             'bear_gauge_to_feather': ('bear', means['bear']),
             'feather_bear_to_sacramento': ('gridley_historical', means['feather_below_yuba'] + means['bear']),
             'american_gauge_to_sacramento': ('american', means['american'])}
    td = {}
    for name, (site, flow) in specs.items():
        f = tributary_fits[site]
        td[name] = lengths[name] / (1.5 * flow / (f['area_a'] * flow**f['area_b']))
    trib = {'feather_below_yuba': td['feather_fsb_to_bear'] + td['feather_bear_to_sacramento'],
            'bear': td['bear_gauge_to_feather'] + td['feather_bear_to_sacramento'],
            'american': td['american_gauge_to_sacramento']}
    w, v, f = (positions[s] for s in STATIONS)
    jf = (JOINS['feather'] - w) / (v - w)
    ja = (JOINS['american'] - v) / (f - v)
    q0 = means['11390500']
    q1 = q0 + means['feather_below_yuba'] + means['bear']
    q2 = means['11425500'] if local else q1
    q3 = q2 + means['american']
    refs = {'wilkins_feather': q0, 'feather_verona': q1, 'verona_american': q2, 'american_freeport': q3}
    segments = {'wilkins_feather': (v - w, fits[STATIONS[0]], fits[STATIONS[1]], q0, 0, jf),
                'feather_verona': (v - w, fits[STATIONS[0]], fits[STATIONS[1]], q1, jf, 1),
                'verona_american': (f - v, fits[STATIONS[1]], fits[STATIONS[2]], q2, 0, ja),
                'american_freeport': (f - v, fits[STATIONS[1]], fits[STATIONS[2]], q3, ja, 1)}
    ks = {name: model.storage_time(*args) for name, args in segments.items()}
    up = {'11390500': ks['wilkins_feather'] + ks['feather_verona'],
          'feather_below_yuba': trib['feather_below_yuba'] + ks['feather_verona'],
          'bear': trib['bear'] + ks['feather_verona']}
    lower_k = ks['verona_american'] + ks['american_freeport']
    delays = {'verona': up, 'freeport': {**{n: d + lower_k for n, d in up.items()},
                                        'american': trib['american'] + ks['american_freeport']},
              'freeport_local': {'11425500': lower_k, 'american': trib['american'] + ks['american_freeport']}}
    outside = {}
    for name, args in segments.items():
        _, fit0, fit1, q, _, _ = args
        outside[name] = [not fit['measured_flow_min_m3s'] <= q <= fit['measured_flow_max_m3s'] for fit in (fit0, fit1)]
    return {'storage_segment_k_s': ks, 'segment_reference_flow_m3s': refs,
        'reference_flow_outside_endpoint_measurement_ranges': outside,
        'tributary_lag_s': trib, 'existing_delay_s': existing, 'translation_delay_s': delays,
        'geometry_fits': fits, 'local_observed_verona_boundary': local}


def raw_period(raw, name, start, end):
    series, quality = {}, {}
    for key, site in (('11390500', '11390500'), ('11425500', '11425500'), ('11447650', '11447650'),
                      ('bear', '11424000'), ('american', '11446500')):
        rows = [r for logical, rs in raw.items() if logical.startswith(name + ':' + site + ':') for r in rs]
        series[key], quality[key] = bypass.source_series(rows, 'usgs', site, start, end)
    series['feather_below_yuba'], quality['feather_below_yuba'] = bypass.source_series(
        raw.get(name + ':FSB', []), 'cdec', 'FSB', start, end)
    return series, quality


def refine_forcing(series, grid):
    """Quadrature of the same native linear curves, retaining every gap.

    Only outputs on the original900s grid are compared. Substep input endpoints
    must never contain information beyond an exposed output time; the native
    quarter-hour support and exact original-grid matches ensure this for the
    scored cohort. This is not an extra450s forecast product.
    """
    step = float(np.min(np.diff(grid)))
    for name, source in series.items():
        position = (source.times - grid[0]) / (2 * step)
        if not np.allclose(position, np.round(position), rtol=0, atol=1e-8):
            raise ValueError('Fine-step causality requires native knots aligned to exposed grid: ' + name)
    return {n: ledger.Series(grid, ledger.sample(s, grid), step * 1.5) for n, s in series.items()}


def run(april, observations, output, plan_path=HERE / 'plan.json'):
    april, observations, output, plan_path = map(Path, (april, observations, output, plan_path))
    if output.exists():
        raise FileExistsError('Keep previous evidence; choose a new result directory')
    plan = json.loads(plan_path.read_text())
    reference = HERE.parent / 'river_budget/results/primary.json'
    transit_path = HERE.parent / 'river_budget/transit_plan.toml'
    expected = {reference: plan['primary_result_sha256'], transit_path: plan['transit_plan_sha256'],
                observations / 'manifest.json': plan['bypass_manifest_sha256']}
    if any(base.sha(path) != digest for path, digest in expected.items()) or plan['schema'] != 1:
        raise ValueError('Frozen plan/reference/source manifest changed')
    primary = json.loads(reference.read_text())
    april_series, april_quality, hashes = bypass.original_april(april)
    raw, manifest = bypass.load_raw(observations)
    positions = json.loads((april / 'river_geometry.json').read_text())['gauges_m']
    fits = historical_fits(april, plan)
    # Validate frozen tributary evidence against its source SQLite databases.
    april_means = {n: base.baseline(s, origin=bypass.epoch(plan['periods']['april']['origin_utc']))
                   for n, s in april_series.items()}
    transit_report = transit.load_plan(transit_path, april,
        {n: april_means[n] for n in ('feather_below_yuba', 'bear', 'american')})
    prepared = {}
    for period, spec in plan['periods'].items():
        start, origin, end = map(bypass.epoch, (spec['start_utc'], spec['origin_utc'], spec['end_utc']))
        series, quality = (april_series, april_quality) if period == 'april' else raw_period(raw, period, start, end)
        means = {n: base.baseline(s, origin=origin) for n, s in series.items()}
        existing = existing_lags(primary, positions, means)
        pars = {mode: parameters(fits, positions, means, transit_report['fits'], existing, local=mode == 'local')
                for mode in ('through', 'local')}
        prepared[period] = {'start': start, 'origin': origin, 'end': end, 'series': series,
                            'quality': quality, 'means': means, 'parameters': pars}
    output.mkdir(parents=True)
    code = [HERE / 'model.py', HERE / 'run.py', HERE.parent / 'river_budget/run.py',
            HERE.parent / 'river_budget/transit.py', HERE.parent / 'river_budget/ledger.py',
            HERE.parent / 'river_operations/run.py', HERE.parent / 'river_operations/bypass.py',
            ROOT / 'python/fdmr_plugins/river_routing/causal.py', ROOT / 'python/fdmr_plugins/river_routing/model.py',
            ROOT / 'python/fdmr_plugins/river_routing/channel.py']
    declaration = {'plan': plan, 'plan_sha256': base.sha(plan_path), 'april_source_sha256': hashes,
        'raw_manifest': manifest, 'code_sha256': {str(p.relative_to(ROOT)): base.sha(p) for p in code},
        'parameters_frozen_before_scoring': {p: {'parameters': v['parameters'], 'pre_origin_means_m3s': v['means']}
                                             for p, v in prepared.items()}}
    (output / 'declaration.json').write_text(json.dumps(declaration, indent=2, allow_nan=False) + '\n')
    reports, arrays = {}, {}
    for period, data in prepared.items():
        grid = np.arange(data['start'], data['end'], plan['step_s'], dtype=float)
        predictions, diagnostics = {}, {}
        for mode in ('through', 'local'):
            pred, detail = model.predict(grid, data['series'], data['means'], data['parameters'][mode], local=mode == 'local')
            predictions.update(pred)
            diagnostics[mode] = detail
        fine_grid = np.arange(data['start'], data['end'], plan['step_s'] / 2, dtype=float)
        fine_sources = refine_forcing(data['series'], fine_grid)
        refined = {}
        for mode in ('through', 'local'):
            pred, _ = model.predict(fine_grid, fine_sources, data['means'], data['parameters'][mode], local=mode == 'local')
            refined.update({n: p['upstream_storage_absolute'][::2] for n, p in pred.items()})
        scores, budgets = {}, {}
        for target, pred in predictions.items():
            station = '11425500' if target == 'verona' else '11447650'
            observed = model.sample(data['series'][station], grid)
            scores[target] = {name: model.matched_metrics(grid, observed, pred, *map(bypass.epoch, bounds),
                data['means'][station], base.old.metrics) for name, bounds in plan['periods'][period]['windows'].items()}
            arrays[period + '_' + target + '_observed_m3s'] = observed
            arrays.update({period + '_' + target + '_' + n: q for n, q in pred.items()})
        for name, bounds in plan['periods'][period]['windows'].items():
            start, end = map(bypass.epoch, bounds)
            extra = {s: bypass.source_series(raw.get(period + ':' + s, []), 'cdec', s, start, end)[0]
                     for s in ('CDR', 'RCS', 'FWB')}
            budgets[name] = bypass.compare(data['series'], extra, {'CDR': 1, 'RCS': -1, 'FWB': -1}, start, end)
        arrays[period + '_times'] = grid
        convergence = {}
        for target, pred in predictions.items():
            a, b = pred['upstream_storage_absolute'], refined[target]
            use = (grid >= data['origin']) & np.isfinite(a) & np.isfinite(b)
            delta = b[use] - a[use]
            convergence[target] = {'compared_original_grid_samples': int(use.sum()),
                'max_absolute_change_m3s': float(np.max(np.abs(delta))) if len(delta) else None,
                'rms_change_m3s': float(np.sqrt(np.mean(delta**2))) if len(delta) else None,
                'coarse_finite_samples_after_origin': int(((grid >= data['origin']) & np.isfinite(a)).sum()),
                'fine_finite_original_grid_samples_after_origin': int(((grid >= data['origin']) & np.isfinite(b)).sum())}
            arrays[period + '_' + target + '_storage_half_step_at_original_times'] = b
        reports[period] = {'source_quality': data['quality'], 'scores': scores,
            'reservoir_numerics': diagnostics, 'half_step_convergence': convergence,
            'simultaneous_budget_diagnostics': budgets}
    if hashes != {p: base.sha(april / p) for p in base.DATA_FILES}:
        raise ValueError('April source changed during experiment')
    bypass.load_raw(observations)  # Revalidate raw bytes; never refresh the public API.
    if any(base.sha(path) != digest for path, digest in expected.items()):
        raise ValueError('Reference or manifest changed during experiment')
    np.savez_compressed(output / 'trajectories.npz', **arrays)
    result = {'schema': 1, 'classification': plan['classification'], 'plan_sha256': base.sha(plan_path),
        'declaration_sha256': base.sha(output / 'declaration.json'),
        'trajectory_sha256': base.sha(output / 'trajectories.npz'), 'periods': reports,
        'status': 'research_only_no_production_change',
        'forecast_limit': 'Actual future upstream/tributary observations drive these withheld-target experiments; no as-issued14day skill claim.',
        'geometry_limit': plan['new_geometry'] + ' ' + plan['tributaries'],
        'budget_limit': plan['ledger']}
    (output / 'results.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('april', type=Path)
    parser.add_argument('observations', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    result = run(args.april, args.observations, args.output)
    print(json.dumps({'output': str(args.output), 'plan_sha256': result['plan_sha256'], 'status': result['status']}))
