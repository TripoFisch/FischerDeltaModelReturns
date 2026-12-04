"""Continuous soil/return replay and missing-aware observed operations ledgers."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
from statistics import median

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
HOUR = 3600


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


old = load('closure_previous_drainage', HERE.parent / 'runoff_drainage/run.py')
ledger = load('closure_operations_ledger', HERE / 'ledger.py')


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def stitch(windows):
    """Join only identical overlapping rain/PET; missing forcing is never dry."""
    start = min(w['spin_start'] for w in windows)
    end = max(w['end'] for w in windows)
    if (end - start) % HOUR:
        raise ValueError('forcing endpoints must align to hours')
    n = (end - start) // HOUR
    arrays = {key: np.full(n, np.nan) for key in ('rain_mm', 'pet_mm')}
    for w in windows:
        if (w['spin_start'] - start) % HOUR:
            raise ValueError('inconsistent hourly phase')
        offset = (w['spin_start'] - start) // HOUR
        count = (w['end'] - w['spin_start']) // HOUR
        for key, dest in arrays.items():
            value = np.asarray(w[key], float)
            if len(value) != count or not np.isfinite(value).all() or np.any(value < 0):
                raise ValueError('invalid or incomplete forcing')
            overlap = np.isfinite(dest[offset:offset + count])
            if np.any(dest[offset:offset + count][overlap] != value[overlap]):
                raise ValueError('inconsistent overlapping ' + key)
            dest[offset:offset + count] = value
    if any(not np.isfinite(value).all() for value in arrays.values()):
        raise ValueError('continuous weather has a gap')
    return start, end, arrays


def initial_baseline(gauge, origin):
    supported = [gauge[t] for t in range(origin - 24 * HOUR, origin, HOUR) if t in gauge]
    if len(supported) < 18:
        raise ValueError('fewer than18 supported pre-origin hours')
    return median(supported), len(supported)


def continuous(windows, soils, plan, base):
    spin, end, forcing = stitch(windows)
    origin = min(w['start'] for w in windows)
    lead = (origin - spin) // HOUR
    rain, pet = forcing['rain_mm'], forcing['pet_mm']
    flux, soil_full = old.model.simulate(rain, pet, soils['profiles'])
    unknown = soils['unsupported_fraction']
    if abs(unknown + soil_full['supported_area_fraction'] - 1) > 1e-10:
        raise ValueError('soil support does not partition the catchment')
    cn = np.array(old.legacy.runoff.storm_runoff(rain, lambda _: old.legacy.runoff.retention_mm(plan['curve_number'])))
    direct = flux['runoff_mm'] + unknown * cn
    to_flow = plan['area_km2'] * 1000 / HOUR
    lag = plan['routing_lag_hours']
    tail = len(old.legacy.runoff.unit_hydrograph(lag))
    routed = np.asarray(old.legacy.runoff.flow_m3s(direct.tolist() + [0.] * tail, plan['area_km2'], lag))
    route_store = np.cumsum(direct) - np.cumsum(routed[:len(rain)] / to_flow)
    if abs(float(routed.sum() / to_flow - direct.sum())) > 1e-8 or np.min(route_store) < -1e-8:
        raise ValueError('routing storage/conservation failed')
    tau = -24 / np.log(plan['daily_recession_k'])
    predictions, budgets, states = {}, {}, {'soil_stored_mm': flux['stored_mm'],
        'soil_drainage_mm': flux['drainage_mm'], 'direct_route_stored_mm': route_store,
        'rain_mm': rain, 'pet_mm': pet}
    for name, offset, initial in [
        ('continuous_return_first_origin', lead, base * tau / to_flow),
        ('continuous_return_zero_spin', 0, 0.),
    ]:
        returns, stores, ground = old.model.reservoir(flux['drainage_mm'][offset:], initial, tau)
        q = routed[offset:len(rain)] + returns * to_flow
        predictions[name] = (spin + offset * HOUR, q)
        soil_initial = flux['stored_mm'][offset - 1] if offset else soil_full['initial_stored_mm']
        route_initial = route_store[offset - 1] if offset else 0.
        water = {'start': spin + offset * HOUR, 'end': end,
            'initial_soil_mm': float(soil_initial), 'final_soil_mm': float(flux['stored_mm'][-1]),
            'initial_groundwater_mm': initial, 'final_groundwater_mm': float(stores[-1]),
            'initial_routing_mm': float(route_initial), 'final_routing_mm': float(route_store[-1]),
            'rain_mm': float(rain[offset:].sum()), 'soil_et_mm': float(flux['et_mm'][offset:].sum()),
            'unresolved_unknown_area_retention_or_loss_mm': float(unknown * (rain[offset:] - cn[offset:]).sum()),
            'outlet_mm': float(q.sum() / to_flow),
            'groundwater': ground,
            'scope': 'Algebraic modeled-domain closure including an explicitly unresolved unknown-area sink; not an observed whole-watershed budget.'}
        water['residual_mm'] = (water['initial_soil_mm'] + initial + route_initial + water['rain_mm']
            - water['final_soil_mm'] - stores[-1] - route_store[-1] - water['soil_et_mm']
            - water['unresolved_unknown_area_retention_or_loss_mm'] - water['outlet_mm'])
        if abs(water['residual_mm']) > 1e-8:
            raise ValueError('coupled continuous budget failed')
        budgets[name] = water
        expanded = np.full(len(rain), np.nan)
        expanded[offset:] = stores
        states[name + '_groundwater_mm'] = expanded
    return {'spin_start': spin, 'first_origin': origin, 'end': end, 'soil_full_with_initialization': soil_full,
            'budgets': budgets, 'predictions': predictions, 'states': states}


def daily_scores(gauge, predictions, start, end, phase):
    """Strict24-hour days at the forcing clock; no daily partial-volume bias."""
    first = start + ((phase - start) % (24 * HOUR))
    starts = list(range(first, end - 24 * HOUR + 1, 24 * HOUR))
    values, observed, used = {name: [] for name in predictions}, [], []
    for day in starts:
        times = list(range(day, day + 24 * HOUR, HOUR))
        indices = [(t - start) // HOUR for t in times]
        if (not all(t in gauge for t in times)
                or not all(all(v[i] is not None and np.isfinite(v[i]) for i in indices) for v in predictions.values())):
            continue
        observed.append(float(np.mean([gauge[t] for t in times])))
        used.append(day)
        for name, v in predictions.items():
            values[name].append(float(np.mean([v[i] for i in indices])))
    result = {'matched_days': len(used), 'available_full_days': len(starts), 'matched_day_starts': used,
              'day_start_utc_seconds_mod_day': phase % (24 * HOUR),
              'edge_hours_excluded': (end - start) // HOUR - 24 * len(starts),
              'status': 'matched_complete_days' if used else 'no_common_complete_days', 'models': {}}
    if not used:
        return result
    obs = np.array(observed)
    result['observed_covered_volume_m3'] = float(obs.sum() * 24 * HOUR)
    for name, value in values.items():
        pred = np.array(value)
        error = pred - obs
        result['models'][name] = {'rmse_m3s': float(np.sqrt(np.mean(error ** 2))),
            'mae_m3s': float(np.mean(abs(error))), 'bias_m3s': float(error.mean()),
            'covered_volume_m3': float(pred.sum() * 24 * HOUR), 'covered_daily_peak_m3s': float(pred.max())}
    return result


def run(data_path, plan_path, operations_path, output):
    if output.exists():
        raise ValueError('output directory must be new')
    raw = data_path.read_bytes()
    if data_path.suffix == '.gz':
        raw = gzip.decompress(raw)
    data, plan = json.loads(raw), json.loads(plan_path.read_bytes())
    if hashlib.sha256(raw).hexdigest() != plan['source_data_sha256']:
        raise ValueError('frozen source-data fingerprint differs')
    operations = json.loads(operations_path.read_bytes())
    gauge, flags = old.scoring.hourly_gauge(data['gauge_rows_cfs'])
    nwm = {r['t']: float(r['value']) for r in data['nwm_rows_m3s']
           if r['value'] is not None and np.isfinite(float(r['value'])) and float(r['value']) >= 0}
    windows = {w['name']: w for w in data['windows']}
    previous_plan = json.loads((HERE.parent / 'runoff_drainage/plan.json').read_bytes())
    previous_results = json.loads((HERE.parent / 'runoff_drainage/results/primary.json').read_bytes())
    result = {'schema': 1, 'classification': plan['classification'], 'plan_sha256': sha(plan_path),
        'source_data_sha256': hashlib.sha256(raw).hexdigest(), 'operations_sha256': sha(operations_path),
        'code_sha256': {str(p.relative_to(ROOT)): sha(p) for p in [Path(__file__), HERE / 'ledger.py',
            Path(old.__file__), Path(old.model.__file__), Path(old.legacy.__file__), Path(old.scoring.__file__),
            Path(old.legacy.runoff.__file__)]},
        'gauge_excluded_qualifiers': flags, 'continuous_series': {}, 'windows': {},
        'operations': ledger.audit(operations), 'operations_source_status': operations.get('status'),
        'operations_replay_status': 'not_applied_without_complete_measured_boundaries_and_independent_upstream_partition',
        'limitations': [plan['operations_application_gate'], plan['decision'], plan['soil'],
            'Previously scored events and revised observed weather; these results are neither independent validation nor as-issued forecasts.',
            'Daily forcing cannot validate subdaily rainfall timing. Unknown-area retained/lost water has no identified physical fate.']}
    arrays, series = {}, {}
    for declaration in plan['series']:
        chosen = [windows[name] for name in declaration['windows']]
        origin = min(w['start'] for w in chosen)
        base, hours = initial_baseline(gauge, origin)
        c = continuous(chosen, data['soils'], plan, base)
        for name in declaration['windows']:
            series[name] = c
        result['continuous_series'][declaration['name']] = {key: value for key, value in c.items() if key not in ('predictions', 'states')}
        result['continuous_series'][declaration['name']].update({'preorigin_baseline_m3s': base, 'preorigin_supported_hours': hours})
        arrays.update({declaration['name'] + '__' + key: value for key, value in c['states'].items()})
        arrays[declaration['name'] + '__time'] = np.arange(c['spin_start'], c['end'], HOUR)
    for name, window in windows.items():
        start, end = window['start'], window['end']
        n = (end - start) // HOUR
        base, hours = initial_baseline(gauge, start)
        original, _, _ = old.predictions(window, data['soils'], previous_plan, base)
        flows = {key: original[key].tolist() for key in plan['comparators']}
        cohort = old.scoring.score_cohort(gauge, flows, start, n, base)
        reference = previous_results['windows'][name]['cohorts']['all_models']
        if cohort['matched_hour_starts'] != reference['matched_hour_starts']:
            raise ValueError('prior common cohort changed')
        for key in plan['comparators']:
            if cohort['models'][key] != reference['models'][key]:
                raise ValueError('prior baseline score changed: ' + name + '/' + key)
        if name in series:
            for key, (origin, q) in series[name]['predictions'].items():
                offset = (start - origin) // HOUR
                flows[key] = q[offset:offset + n].tolist()
        cohort = old.scoring.score_cohort(gauge, flows, start, n, base)
        if cohort['matched_hour_starts'] != reference['matched_hour_starts']:
            raise ValueError('candidate changed prior common cohort')
        raw_nwm = [nwm.get(t) for t in range(start, end, HOUR)]
        anomaly = []
        for t in range(start, end, HOUR):
            history = [nwm.get(t - i * HOUR) for i in range(73)]
            anomaly.append(base + history[0] - min(history) if all(v is not None for v in history) else None)
        result['windows'][name] = {'start': start, 'end': end, 'preorigin_baseline_m3s': base,
            'preorigin_supported_hours': hours, 'baseline_score_parity': True,
            'continuous_candidates': name in series,
            'hourly': cohort, 'daily': daily_scores(gauge, flows, start, end, window['spin_start']),
            'nwm_raw_matched': old.scoring.score_cohort(gauge, {**flows, 'nwm_raw': raw_nwm}, start, n, base),
            'nwm_storm_matched': old.scoring.score_cohort(gauge, {**flows, 'nwm_raw': raw_nwm, 'nwm_storm': anomaly}, start, n, base)}
        arrays.update({name + '__' + key: np.asarray(value) for key, value in flows.items()})
        arrays[name + '__observed'] = np.array([gauge.get(t, np.nan) for t in range(start, end, HOUR)])
        arrays[name + '__time'] = np.arange(start, end, HOUR)
        arrays[name + '__nwm_raw'] = np.array([np.nan if v is None else v for v in raw_nwm])
        arrays[name + '__nwm_storm'] = np.array([np.nan if v is None else v for v in anomaly])
    output.mkdir(parents=True)
    (output / 'results.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n', newline='\n')
    np.savez_compressed(output / 'trajectories.npz', **arrays)
    print(json.dumps({'windows': len(windows), 'continuous_series': len(plan['series']), 'plan_sha256': result['plan_sha256']}))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('data', 'plan', 'operations', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    run(args.data, args.plan, args.operations, args.output)
