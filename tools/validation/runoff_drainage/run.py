"""Score the frozen drainage cases; no parameter fitting or production changes."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
from statistics import median
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'python'))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


model = load('gravity_drainage_kernel', HERE / 'model.py')
legacy = load('gravity_previous_storage', HERE.parent / 'runoff_storage/run.py')
scoring = legacy.scoring
HOUR = 3600


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def window_soil_budget(flux, full, rain, lead):
    initial = float(flux['stored_mm'][lead - 1]) if lead else full['initial_stored_mm']
    result = {'initial_stored_mm': initial, 'final_stored_mm': float(flux['stored_mm'][-1]),
              'rain_mm': float(np.sum(rain[lead:]) * full['supported_area_fraction']),
              **{key: float(np.sum(flux[key][lead:])) for key in ('runoff_mm', 'et_mm', 'drainage_mm')}}
    result['residual_mm'] = initial + result['rain_mm'] - result['final_stored_mm'] - sum(
        result[key] for key in ('runoff_mm', 'et_mm', 'drainage_mm'))
    return result


def predictions(window, soils, plan, base):
    rain, pet = np.array(window['rain_mm']), np.array(window['pet_mm'])
    lead = (window['start'] - window['spin_start']) // HOUR
    n = len(rain) - lead
    legacy_plan = {'baseline_curve_number': plan['curve_number'], 'area_km2': plan['area_km2'],
                   'routing_lag_hours': plan['routing_lag_hours']}
    cn = np.array(legacy.runoff.storm_runoff(rain, lambda _: legacy.runoff.retention_mm(plan['curve_number'])))
    unknown = soils['unsupported_fraction']
    if abs(sum(p['weight'] for p in soils['profiles']) + unknown - 1) > 1e-10:
        raise ValueError('catchment support does not close')
    old_flux, old_budget = legacy.simulate(rain, pet, soils['profiles'])
    flows, ledgers = {}, {}
    flows['current_cn'], ledgers['current_cn'] = legacy.routed(cn, legacy_plan, lead, base)
    flows['static_storage'], old_route = legacy.routed(old_flux['runoff_mm'] + unknown * cn, legacy_plan, lead, base)
    ledgers['static_storage'] = {'soil_full': old_budget, 'routing': old_route}
    flows['persistence'] = np.full(n, base)
    tau = {f'k{str(k).replace(".", "")}': -24 / np.log(k) for k in plan['daily_recession_k']}
    to_flow = plan['area_km2'] * 1000 / HOUR
    for label, hours in tau.items():
        out, _, ledger = model.reservoir(np.zeros(n), base * hours / to_flow, hours)
        flows['no_new_recharge_' + label] = out * to_flow
        ledgers['no_new_recharge_' + label] = ledger
    trajectories = {}
    for conductivity in plan['conductivity_cases']:
        flux, budget = model.simulate(rain, pet, soils['profiles'], conductivity)
        if conductivity == 'representative':
            trajectories.update({'soil_' + k: v for k, v in flux.items()})
        soil_window = window_soil_budget(flux, budget, rain, lead)
        returns = {}
        for label, hours in tau.items():
            out, store, ledger = model.reservoir(flux['drainage_mm'][lead:], base * hours / to_flow, hours)
            returns[label] = (out * to_flow, ledger)
            if conductivity == 'representative':
                trajectories['groundwater_' + label + '_stored_mm'] = store
                trajectories['groundwater_' + label + '_returned_mm'] = out
        for choice in plan['unknown_area_cases']:
            unknown_q = unknown * {'zero': np.zeros(len(rain)), 'cn': cn, 'allrain': rain}[choice]
            direct, routing = legacy.routed(flux['runoff_mm'] + unknown_q, legacy_plan, lead, 0.)
            accounting = {'soil_full_with_initialization': budget, 'soil_evaluation': soil_window,
                          'direct_routing_with_initialization': routing,
                          'unknown_rain_full_mm': float(unknown * rain.sum()),
                          'unknown_direct_runoff_full_mm': float(unknown_q.sum()),
                          'unknown_retention_or_loss_full_mm': float(unknown * rain.sum() - unknown_q.sum())}
            export_name = f'drain_{conductivity}_export_{choice}'
            flows[export_name] = direct + base
            ledgers[export_name] = {**accounting, 'drainage_export_evaluation_mm': soil_window['drainage_mm'],
                                   'fixed_external_base_flow_volume_m3': base * n * HOUR}
            for label, (returned, ground) in returns.items():
                name = f'drain_{conductivity}_return_{label}_{choice}'
                flows[name] = direct + returned
                ledgers[name] = {**accounting, 'groundwater_evaluation': ground,
                    'groundwater_initialization': 'Pre-origin observed flow times tau; inferred regulated outlet storage, not measured aquifer water. No additional fixed baseline.',
                    'coupled_soil_groundwater_evaluation_residual_mm': soil_window['residual_mm'] + ground['residual_mm']}
    if len(flows) != 42:
        raise ValueError('unexpected frozen case set')
    return flows, ledgers, trajectories


def run(data_path, plan_path, output):
    if output.exists():
        raise ValueError('new output directory required')
    data, plan = json.loads(data_path.read_bytes()), json.loads(plan_path.read_bytes())
    if data['plan_sha256'] != sha(plan_path):
        raise ValueError('frozen plan mismatch')
    gauge, qualifiers = scoring.hourly_gauge(data['gauge_rows_cfs'])
    nwm = {row['t']: float(row['value']) for row in data['nwm_rows_m3s']
           if row['value'] is not None and np.isfinite(float(row['value'])) and float(row['value']) >= 0}
    result = {'schema': 1, 'classification': plan['classification'], 'plan_sha256': sha(plan_path),
        'data_sha256': sha(data_path), 'primary_case': plan['primary_case'], 'coverage_audit': data['coverage_audit'],
        'source_vintage': data['nwm_source_vintage'], 'gauge_excluded_qualifiers': qualifiers,
        'code_sha256': {str(p.relative_to(ROOT)): sha(p) for p in [Path(__file__), HERE / 'model.py',
                       Path(legacy.__file__), Path(legacy.model.__file__), Path(scoring.__file__), Path(legacy.runoff.__file__)]},
        'limitations': [plan['operations'], plan['time_constant_source'], plan['return_fraction'],
                        'Future observed weather and revised sources; no as-issued forecast skill claim.',
                        'Linear drainable-zone law is an approximation, not Richards flow or full HEC SMA.',
                        'The modeled initial groundwater store is inferred from all observed pre-origin flow; its source is not identifiable.',
                        'No mapped connected imperviousness, fractured-rock conductance, reservoir boundary or channel losses added.'],
        'windows': {}}
    arrays = {}
    for window in data['windows']:
        name, start, end = window['name'], window['start'], window['end']
        before = [gauge[t] for t in range(start - 24 * HOUR, start, HOUR) if t in gauge]
        if len(before) < 18:
            raise ValueError('insufficient pre-origin baseline: ' + name)
        base = median(before)
        flows, budgets, internal = predictions(window, data['soils'], plan, base)
        n = (end - start) // HOUR
        converted = {key: value.tolist() for key, value in flows.items()}
        cohorts = {'all_models': scoring.score_cohort(gauge, converted, start, n, base)}
        raw = [nwm.get(t) for t in range(start, end, HOUR)]
        anomaly = []
        for t in range(start, end, HOUR):
            prior = [nwm.get(t - i * HOUR) for i in range(73)]
            anomaly.append(base + prior[0] - min(prior) if all(v is not None for v in prior) else None)
        subset = {key: converted[key] for key in (plan['primary_case'], 'current_cn', 'static_storage', 'persistence')}
        cohorts['nwm_raw_matched'] = scoring.score_cohort(gauge, {**subset, 'nwm_raw': raw}, start, n, base)
        cohorts['nwm_storm_matched'] = scoring.score_cohort(gauge, {**subset, 'nwm_raw': raw, 'nwm_storm': anomaly}, start, n, base)
        result['windows'][name] = {'start': start, 'end': end, 'requested_end': window['requested_end'],
            'spin_start': window['spin_start'], 'classification': window['classification'],
            'forcing_tail_excluded_hours': window['forcing_tail_excluded_hours'],
            'preorigin_baseline_m3s': base, 'preorigin_supported_hours': len(before),
            'cohorts': cohorts, 'water_accounting': budgets}
        values = {**flows, **internal, 'time': np.arange(start, end, HOUR),
                  'observed': np.array([gauge.get(t, np.nan) for t in range(start, end, HOUR)]),
                  'rain_with_initialization': window['rain_mm'], 'pet_with_initialization': window['pet_mm'],
                  'nwm_raw': [np.nan if v is None else v for v in raw], 'nwm_storm': [np.nan if v is None else v for v in anomaly]}
        arrays.update({name + '__' + key: value for key, value in values.items()})
    output.mkdir(parents=True)
    (output / 'results.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n', newline='\n')
    np.savez_compressed(output / 'trajectories.npz', **arrays)
    print(json.dumps({'windows': len(result['windows']), 'plan_sha256': result['plan_sha256'], 'output': str(output)}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('data', 'plan', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    run(args.data, args.plan, args.output)
