"""Fixed local-boundary ablations; no fitting or production routing changes."""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('freeport_budget_base', HERE / 'run.py')
base = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = base
spec.loader.exec_module(base)


def local_prediction(times, target_base, verona, american, means, reach_lag, american_lag,
                     extra_lag, case):
    """Translate measured anomalies, with an explicitly separate constant flux offset."""
    v = base.ledger.sample(verona, np.asarray(times) - reach_lag * case['mainstem_factor'])
    a = base.ledger.sample(american, np.asarray(times) - american_lag * case['mainstem_factor']
                           - extra_lag * case['american_extra_factor'])
    offset = target_base - means['11425500'] - means['american'] if case['anchored'] else 0.
    return v + a + offset


def overlapping_budget(series, start, end):
    """Adjacent residuals on one support, retaining the internal boundary exactly once."""
    names = ('11390500', 'feather_below_yuba', 'bear', '11425500', 'american')
    common = base.ledger.covered_volume({k: series[k] for k in names},
                                       {'11447650': series['11447650']}, start, end)
    v = common['boundary_volume_covered_m3']
    if common['covered_hours']:
        up = v['11390500'] + v['feather_below_yuba'] + v['bear'] - v['11425500']
        down = v['11425500'] + v['american'] - v['11447650']
        exterior = v['11390500'] + v['feather_below_yuba'] + v['bear'] + v['american'] - v['11447650']
        residuals = {'wilkins_verona': up, 'verona_freeport': down, 'wilkins_freeport': exterior}
        closure = up + down - exterior
    else:
        residuals = dict.fromkeys(('wilkins_verona', 'verona_freeport', 'wilkins_freeport'))
        closure = None
    # The helper's sum included Verona solely to impose common coverage. It is
    # not a physical total; publish only correctly signed boundary residuals.
    keep = ('start', 'end', 'window_hours', 'covered_hours', 'coverage_fraction',
            'covered_intervals', 'total_intervals', 'covered_intervals_utc_seconds',
            'boundary_volume_covered_m3', 'clock', 'sign_convention')
    return {**{k: common[k] for k in keep}, 'residual_m3': residuals,
            'mean_residual_m3s': {k: v / (common['covered_hours'] * 3600) if v is not None else None
                                  for k, v in residuals.items()},
            'internal_boundary_cancellation_error_m3': closure,
            'interpretation': 'Unresolved storage change plus missing net flux plus measurement error; no fitted diversion.'}


def run(region, data, output, plan_path=HERE / 'freeport_plan.json'):
    region, data, output, plan_path = map(Path, (region, data, output, plan_path))
    plan = json.loads(plan_path.read_text(encoding='utf-8'))
    if plan['schema'] != 1 or plan['origin'] != base.ORIGIN or plan['geometry_cutoff'] != base.GEOMETRY_CUTOFF:
        raise ValueError('Unsupported diagnostic declaration')
    if output.exists():
        raise FileExistsError('Retain previous results; use a new output directory')
    hashes = {p: base.sha(data / p) for p in base.DATA_FILES}
    primary = json.loads((HERE / plan['primary_result']).read_text(encoding='utf-8'))
    if hashes != primary['source_sha256']:
        raise ValueError('Inputs differ from the frozen primary experiment')
    if (region / 'river.json').read_bytes() != (data / 'river_geometry.json').read_bytes():
        raise ValueError('Region differs from frozen April geography')
    estimated = base.qualifiers([data / 'discharge.csv', data / 'bear/discharge.csv'])
    series, sources = {}, {}
    for site in base.SITES:
        series[site], sources[site] = base.read_series(data / 'observations.sqlite', 'usgs', site, estimated)
    tribs = []
    for name, at, path, source, site in base.TRIBUTARIES:
        values, sources[name] = base.read_series(data / path, source, site, estimated)
        series[name] = values
        tribs.append((name, at, values, base.baseline(values)))
    means = {name: base.baseline(value) for name, value in series.items()}
    transit = base._module('freeport_transit', HERE / 'transit.py')
    transit_report = transit.load_plan(HERE / 'transit_plan.toml', data,
                                      {name: means[name] for name in ('feather_below_yuba', 'bear', 'american')})
    cases = {name: transit_report['cases'][name] for name in plan['anchors'] if name != 'persistence'}
    _, chainage, shapes, lag = base.mainstem(region, data, means, plan['element_m'])
    end = chainage['11447650']
    reach_lag = lag(end) - lag(chainage['11425500'])
    american_at = next(at for name, at, *_ in base.TRIBUTARIES if name == 'american')
    american_lag = lag(end) - lag(american_at)
    extra_lag = transit_report['cases']['historical_proxy_speed_one']['source_lag_s']['american']
    filtered, sources['freeport_filtered'] = base.read_series(
        data / 'freeport_net/observations.sqlite', 'usgs', '11447650',
        base.qualifiers([data / 'freeport_net/discharge.csv']), parameter='discharge_tidally_filtered', cadence=3600)
    targets = {'instantaneous': (series['11447650'], means['11447650'], 900),
               'tidally_filtered': (filtered, base.baseline(filtered, cadence=3600), 3600)}
    scores, arrays, offsets = {}, {}, {}
    for label, (target, target_base, cadence) in targets.items():
        pred = base.predictions(target.times, target_base, end, lag, series[base.SITES[0]],
                                means[base.SITES[0]], tribs, cases)
        pred = {k: pred[k] for k in plan['anchors']}
        pred.update({name: local_prediction(target.times, target_base, series['11425500'],
            series['american'], means, reach_lag, american_lag, extra_lag, case)
            for name, case in plan['cases'].items()})
        scores[label] = {name: base.old.score(target.times, target.values, pred, start, stop, target_base, cadence)
                         for name, (start, stop) in plan['windows'].items()}
        arrays[label + '_times'] = target.times
        arrays[label + '_observed_m3s'] = target.values
        arrays.update({label + '_' + name: values for name, values in pred.items()})
        offsets[label] = target_base - means['11425500'] - means['american']
    windows = {'pre_origin_72h': (base.ORIGIN - 72 * 3600, base.ORIGIN), **plan['windows']}
    ledgers = {name: overlapping_budget(series, start, stop) for name, (start, stop) in windows.items()}
    if hashes != {p: base.sha(data / p) for p in base.DATA_FILES}:
        raise ValueError('Frozen inputs changed')
    report = {'schema': 1, 'plan': plan, 'plan_sha256': base.sha(plan_path), 'source_sha256': hashes,
        'primary_result_sha256': base.sha(HERE / plan['primary_result']),
        'code_sha256': {p.name: base.sha(p) for p in (Path(__file__), HERE / 'run.py', HERE / 'ledger.py',
                                                     HERE / 'transit.py', HERE.parent / 'river_operations/run.py')},
        'source_quality': sources, 'pre_origin_means_m3s': means,
        'fixed_pre_origin_offset_m3s': offsets,
        'old_geometry_lags_hours': {'verona_freeport': reach_lag / 3600,
            'american_confluence_freeport': american_lag / 3600, 'american_gauge_confluence': extra_lag / 3600},
        'channel_shapes': shapes, 'scores': scores, 'overlapping_budgets': ledgers,
        'limitations': primary['limitations'] + [
            'Verona is an observed future interior boundary: local tests isolate a reach and are not full-river forecasts.',
            'Absolute-flux versus anchored routes differ by a fixed pre-origin offset, not an estimated outcome correction.',
            'Material-delay stress cannot establish a correct wave speed. No storage or diversion data is invented.',
            'All new local cases are exploratory on previously examined events. No case is promoted.']}
    output.mkdir(parents=True)
    np.savez_compressed(output / 'trajectories.npz', **arrays)
    report['trajectory_sha256'] = base.sha(output / 'trajectories.npz')
    (output / 'results.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('region', type=Path)
    parser.add_argument('data', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    result = run(args.region, args.data, args.output)
    print(json.dumps({'output': str(args.output), 'plan_sha256': result['plan_sha256']}))
