"""Reproduce declared stage-storage ablations from immutable public observations."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

import model
import numpy as np

HERE = Path(__file__).resolve().parent
bypass = model.bypass


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_stage(folder, data):
    rows = {}
    for entry in data['stage_manifest']:
        path = folder / 'stage' / entry['path']
        if sha(path) != entry['sha256']:
            raise ValueError('Stage source hash mismatch')
        for feature in json.loads(path.read_bytes())['features']:
            row = feature['properties']
            rows.setdefault((row['monitoring_location_id'].removeprefix('USGS-'), row['parameter_code']), []).append(row)
    return rows


def width_summary(rows, quantiles):
    a = np.asarray(rows, dtype=float).reshape(-1, 5)
    good = np.isfinite(a).all(axis=1) & (a[:, 1:] > 0).all(axis=1)
    a = a[good]
    if not len(a):
        raise ValueError('No complete positive width measurements')
    return {'measurements': len(a), 'rejected_measurements': len(good) - int(good.sum()),
        'first_utc': datetime.fromtimestamp(a[:, 0].min(), UTC).isoformat(),
        'last_utc': datetime.fromtimestamp(a[:, 0].max(), UTC).isoformat(),
        'flow_range_m3s': [float(a[:, 1].min()), float(a[:, 1].max())],
        'width_range_m': [float(a[:, 3].min()), float(a[:, 3].max())],
        'stage_range': None, 'stage_range_reason': 'Frozen channel measurements contain flow/area/width/velocity but no field stage.',
        'fixed_widths_m': {name: float(np.quantile(a[:, 3], p, method='linear')) for name, p in quantiles.items()}}


def run(april, bypass_observations, observations, output):
    output, observations = Path(output), Path(observations)
    if output.exists():
        raise FileExistsError('Preserve existing scores; choose a new output directory')
    plan_path = HERE / 'plan.json'
    plan = json.loads(plan_path.read_text())
    data = json.loads((observations / 'data.json').read_text())
    declaration = json.loads((observations / 'declaration.json').read_text())
    if data['plan_sha256'] != sha(plan_path) or declaration['plan_sha256'] != sha(plan_path):
        raise ValueError('Frozen plan changed')
    prior_path = HERE / plan['prior_budget']
    if sha(prior_path) != plan['prior_budget_sha256']:
        raise ValueError('Prior results changed')
    prior = json.loads(prior_path.read_text())
    april_series, _, april_hashes = bypass.original_april(april)
    if april_hashes != prior['april_source_sha256']:
        raise ValueError('April source hashes changed')
    raw, manifest = bypass.load_raw(bypass_observations)
    if manifest != prior['source_manifest']:
        raise ValueError('Prior boundary observation manifest changed')
    stage_rows = load_stage(observations, data)
    widths = {site: width_summary(rows, plan['width_source']['fixed_cases'])
              for site, rows in data['width_measurements'].items()}
    cases = {name: {site: widths[site]['fixed_widths_m'][name] for site in model.SITES}
             for name in plan['width_source']['fixed_cases']}
    lengths = {reach: data['gauges_m'][model.SITES[i + 1]] - data['gauges_m'][model.SITES[i]]
               for i, reach in enumerate(model.REACHES)}
    windows = {}
    for name, bounds in plan['windows_utc'].items():
        start, end = map(bypass.epoch, bounds)
        period = 'november' if name == 'independent_november' else 'april'
        flows = dict(april_series) if period == 'april' else {}
        if period == 'november':
            for key, site in ((model.SITES[0], model.SITES[0]), (model.SITES[1], model.SITES[1]),
                              (model.SITES[2], model.SITES[2]), ('bear', '11424000'), ('american', '11446500')):
                rows = [r for logical, rs in raw.items() if logical.startswith(period + ':' + site + ':') for r in rs]
                flows[key], _ = bypass.source_series(rows, 'usgs', site, start, end)
            flows['feather_below_yuba'], _ = bypass.source_series(raw['november:FSB'], 'cdec', 'FSB', start, end)
        for station in ('CDR', 'RCS', 'FWB'):
            flows[station], _ = bypass.source_series(raw[period + ':' + station], 'cdec', station, start, end)
        stages, quality, datum = {}, {}, {}
        for site, source in plan['stage_sources'].items():
            stages[site], quality[site] = model.stage_series(stage_rows[site, source['parameter_code']], site, source, start, end)
            if source['parameter_code'] != '00065':
                aux = stage_rows[site, '00065']
                sensor = {r['time_series_id'] for r in aux}
                if len(sensor) != 1:
                    raise ValueError('Ambiguous auxiliary stage sensor')
                local, _ = model.stage_series(aux, site, {'parameter_code': '00065', 'time_series_id': next(iter(sensor))}, start, end)
                delta = stages[site].values - model.ledger.sample(local, stages[site].times)
                delta = delta[np.isfinite(delta)]
                # These are published copies with a constant station offset; reject
                # any inconsistency beyond floating-point arithmetic, never fit it.
                if not len(delta) or np.ptp(delta) > 1e-10:
                    raise ValueError('Ambiguous stage datum transition')
                datum[site] = {'paired_records': len(delta), 'navd88_minus_local_stage_m': float(delta.mean()),
                               'offset_range_m': float(np.ptp(delta)), 'constant_offset_verified': True}
            else:
                datum[site] = {'constant_offset_verified': False,
                    'limitation': 'Local-stage temporal differences assume no undocumented datum change; current absolute datum unavailable.'}
        old = prior['windows'][name]['all_available_case_common_support']['colusa_expanded_big_notch']
        result = model.analyze(old['covered_intervals_utc_seconds'], flows, stages, cases, lengths)
        result.update(start=start, end=end, window_hours=(end - start) / 3600,
            prior_covered_hours=old['covered_hours'], prior_expanded_mean_m3s=old['changed_mean_residual_m3s'],
            prior_original_mean_m3s=old['original_mean_residual_m3s'], stage_quality=quality, datum_check=datum)
        result['coverage_fraction'] = result['covered_hours'] / result['window_hours']
        result['event_flow_outside_width_measurement_range'] = {site: {
            'historical_m3s': widths[site]['flow_range_m3s'], 'event_m3s': result['covered_flow_ranges_m3s'][site],
            'outside': result['covered_flow_ranges_m3s'][site][0] < widths[site]['flow_range_m3s'][0]
                or result['covered_flow_ranges_m3s'][site][1] > widths[site]['flow_range_m3s'][1]}
            for site in model.SITES} if result['covered_hours'] else {}
        windows[name] = result
    report = {'schema': 1, 'plan': plan, 'plan_sha256': sha(plan_path), 'declaration': declaration,
        'input_sha256': {'data.json': sha(observations / 'data.json'), 'prior_budget': sha(prior_path)},
        'source_manifest': data['stage_manifest'], 'april_source_sha256': april_hashes,
        'geometry_built': data['geometry_built'], 'lengths_m': lengths, 'widths': widths, 'windows': windows,
        'code_sha256': {p.name: sha(p) for p in (HERE / 'model.py', HERE / 'prepare.py', Path(__file__))},
        'limitations': [plan[k] for k in ('coverage', 'datum_and_time', 'decision')]
            + [plan['geometry']['unmodeled_storage'], plan['width_source']['scope']]}
    output.mkdir(parents=True)
    (output / 'results.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n', newline='\n')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('april', 'bypass_observations', 'observations', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    report = run(args.april, args.bypass_observations, args.observations, args.output)
    print(json.dumps({name: {'covered_hours': w['covered_hours'], 'expanded_mean_m3s': {
        case: v['unresolved_mean_m3s']['expanded'] for case, v in w['cases'].items()}}
        for name, w in report['windows'].items()}, indent=2))
