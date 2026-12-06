"""Independent original-interval conservation, trial ledger and exact-error audit."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from reference import coefficients, exact


def require(condition, message):
    if not condition:
        raise ValueError(message)


def audit_case(folder, error_output=None, expected_input=None):
    wrapper = json.loads((folder/'declaration.json').read_text()); dec = wrapper['declaration']
    result = json.loads((folder/'results.json').read_text())
    with np.load(folder/'witness.npz') as data:
        raw = {key: data[key] for key in data.files}
    require(all(np.all(np.isfinite(x)) for x in raw.values()), 'nonfinite witness')
    m, a, d, b, e = coefficients(dec); g = dec['gravity']
    eta, u, time = raw['eta_m'], raw['velocity_ms'], raw['time_s']
    trials = raw['trials']; count = len(time)
    require(np.all(np.diff(time) > 0) and time[0] == 0, 'invalid original clock')
    require(eta.shape == (count, len(m)) and u.shape == (count, len(a)), 'state layout differs')
    if expected_input is not None:
        require(np.array_equal(time, expected_input['output_time_s'][:count]), 'original common-time support changed')
        require(np.array_equal(eta[0], expected_input['eta_initial_m']) and np.array_equal(u[0], expected_input['velocity_initial_ms']), 'initial input changed')
    require(trials.shape == (result['trials'], 15), 'trial layout differs')
    require(np.all(eta+np.array(dec['depth_m']) > 0), 'nonpositive accepted depth')
    require(np.all(raw['last_eta_m']+np.array(dec['depth_m']) > 0), 'nonpositive accepted prefix depth')
    energy = .5*(g*np.sum(eta**2*m, axis=1)+np.sum(u**2*a*d, axis=1))
    water = m*(eta-eta[0])-raw['face_amount_m3']@b-raw['source_amount_m3']
    momentum = u-u[0]+g/d*(raw['eta_integral_ms']@b.T+raw['head_integral_ms']@e.T)
    work_error = energy-energy[0]-raw['work']
    global_water = np.sum(m*(eta-eta[0]), axis=1)+np.sum(raw['face_amount_m3']@e, axis=1)-np.sum(raw['source_amount_m3'], axis=1)
    # Every attempted step is retained. Rejected work/flux must never enter a ledger.
    t, work, external, source_water, estimate, accepted, rejected = 0., 0., 0., 0., 0., 0, 0
    solve_expected = 0; energy_previous = float(energy[0]); max_trial_work = 0.
    endpoint = 1; max_endpoint_work = 0.; max_endpoint_energy = 0.
    for row in trials:
        start, h, error, allowance, accept, steps = row[:6]
        require(h >= 1e-10 and abs(start-t) < 1e-7 and accept in (0, 1), 'trial clock/decision differs')
        require(abs(row[6]-energy_previous) <= 1e-12+5e-10*max(abs(energy_previous), abs(row[6])), 'trial energy chain broken')
        adaptive = result['method'] == 'adaptive'
        solve_expected += 3 if adaptive else 1
        if adaptive:
            expected_allowance = result['total_estimated_budget']*h/result['duration_s']
            require(abs(allowance-expected_allowance) <= 1e-15+1e-12*abs(expected_allowance), 'allowance differs')
            require(bool(accept) == (error <= allowance), 'acceptance differs from frozen estimator rule')
        else:
            require(accept == 1 and error == 0 and allowance == 0 and h <= float(result['method'].split('-')[1])*(1+1e-10), 'fixed subdivision differs')
        if accept:
            require(steps == (2 if adaptive else 1), 'accepted substep count differs')
            require(row[12] > 0 and row[13] >= 0 and row[14] >= 0, 'invalid accepted-substep producer summary')
            t += h; accepted += int(steps); estimate += error
            work += row[8]; source_water += row[9]; external += row[10]
            max_trial_work = max(max_trial_work, abs(row[7]-row[6]-row[8]))
            energy_previous = row[7]
            if endpoint < len(time) and abs(t-time[endpoint]) < 1e-7:
                max_endpoint_work = max(max_endpoint_work, abs(work-raw['work'][endpoint]))
                max_endpoint_energy = max(max_endpoint_energy, abs(energy_previous-energy[endpoint]))
                endpoint += 1
        else:
            rejected += 1
            require(steps == 0 and np.array_equal(row[8:11], [0., 0., 0.]) and row[7] == row[6], 'rejected trial booked state or ledgers')
    require(endpoint == len(time), 'original endpoint lacks accepted trace support')
    require(abs(t-float(raw['last_time_s'])) < 1e-7, 'accepted last time differs')
    require(solve_expected == result['solves'], 'solve effort differs')
    require(abs(work-float(raw['last_work'])) <= 1e-12+5e-10*max(abs(work), 1.), 'work accumulator differs')
    require(abs(source_water-np.sum(raw['last_source_amount_m3'])) < 1e-7, 'source accumulator differs')
    require(abs(external-np.sum(raw['last_face_amount_m3']@e)) < 1e-7, 'external-owner accumulator differs')
    # A failed final partial original interval must still expose its committed prefix.
    last_water = m*(raw['last_eta_m']-eta[0])-raw['last_face_amount_m3']@b-raw['last_source_amount_m3']
    last_momentum = raw['last_velocity_ms']-u[0]+g/d*(raw['last_eta_integral_ms']@b.T+raw['last_head_integral_ms']@e.T)
    energy_scale = max(float(np.max(energy)), float(np.sum(np.abs(trials[:, 8]))) if len(trials) else 0.)
    water_scale = max(float(np.sum(m*np.array(dec['depth_m']))), float(np.sum(np.abs(raw['last_face_amount_m3']))))
    energy_tol, water_tol = 1e-12+5e-10*energy_scale, 1e-7+1e-12*water_scale
    momentum_tol = 1e-12+1e-10*float(np.max(np.abs(u)))
    metrics = {'id': folder.name, 'source_ids': wrapper['source_ids'], 'method': wrapper['method'],
               'status': result['status'], 'failure': result['failure'], 'intentional_cap': result['intentional_cap'],
               'common_original_outputs': count, 'duration_s': result['duration_s'], 'accepted_until_s': float(raw['last_time_s']),
               'accepted_substeps': accepted, 'rejected_trials': rejected, 'solves': result['solves'],
               'cpu_seconds': result['cpu_seconds'], 'wall_seconds': result['wall_seconds'], 'raw_array_bytes': result['raw_array_bytes'],
               'maximum_water_residual_m3': float(max(np.max(np.abs(water)), np.max(np.abs(global_water)), np.max(np.abs(last_water)))),
               'maximum_momentum_residual_ms': float(max(np.max(np.abs(momentum)), np.max(np.abs(last_momentum)))),
               'maximum_energy_work_residual': float(max(np.max(np.abs(work_error)), max_trial_work, max_endpoint_work, max_endpoint_energy)),
               'max_solve_backward_error': float(np.max(trials[:, 11])) if len(trials) else 0.,
               'estimated_error_spent': float(estimate), 'estimated_error_budget': result['total_estimated_budget'],
               'producer_accepted_local_water_max_m3': float(np.max(trials[trials[:, 4] == 1, 13])) if accepted else 0.,
               'producer_accepted_local_momentum_max_ms': float(np.max(trials[trials[:, 4] == 1, 14])) if accepted else 0.,
               'producer_accepted_minimum_depth_m': float(np.min(trials[trials[:, 4] == 1, 12])) if accepted else None,
               'local_summary_scope': 'Producer summaries at accepted substeps; not independent full-field reconstruction',
               'fixed_norm_scale': result['fixed_norm_scale'], 'minimum_accepted_h': float(np.min(trials[trials[:, 4] == 1, 1]/trials[trials[:, 4] == 1, 5])) if accepted else None,
               'maximum_accepted_h': float(np.max(trials[trials[:, 4] == 1, 1]/trials[trials[:, 4] == 1, 5])) if accepted else None}
    checks = {'water': metrics['maximum_water_residual_m3'] <= water_tol,
              'momentum': metrics['maximum_momentum_residual_ms'] <= momentum_tol,
              'energy_work': metrics['maximum_energy_work_residual'] <= energy_tol,
              'solve': metrics['max_solve_backward_error'] <= 1e-12,
              'producer_local_water': metrics['producer_accepted_local_water_max_m3'] <= water_tol,
              'producer_local_momentum': metrics['producer_accepted_local_momentum_max_ms'] <= momentum_tol,
              'estimate_budget': estimate <= result['total_estimated_budget']*(1+1e-10)}
    ref_eta, ref_u = exact(dec, eta[0], u[0], time)
    de, du = eta-ref_eta, u-ref_u
    errors = np.sqrt(g*np.sum(de**2*m, axis=1)+np.sum(du**2*a*d, axis=1))/result['fixed_norm_scale']
    metrics.update(maximum_relative_state_error=float(np.max(errors)), final_relative_state_error=float(errors[-1]),
                   signed_final_eta_error_m=de[-1].tolist(), signed_final_velocity_error_ms=du[-1].tolist(),
                   maximum_eta_error_m=float(np.max(np.abs(de))), maximum_velocity_error_ms=float(np.max(np.abs(du))))
    signed = {'time_s': time, 'eta_error_m': de, 'velocity_error_ms': du, 'relative_state_error': errors}
    phase_ids = [x for x in wrapper['source_ids'] if x.startswith('phase-')]
    if phase_ids:
        mode = int(phase_ids[0].split('-')[1][1:]); omega = 2*np.sqrt(g*40)/125*np.sin(np.pi*mode/32)
        require(np.max(np.diff(time), initial=0)*omega < np.pi/2, 'phase outputs too sparse to unwrap')
        coefficient = np.fft.fft(eta, axis=1)[:, mode]
        phase_error = np.unwrap(np.angle(coefficient/coefficient[0]))+omega*time
        signed['unwrapped_phase_lag_rad'] = phase_error
        signed['relative_amplitude_error'] = np.abs(coefficient/coefficient[0])-1
        metrics['phase_scope'] = 'Unwrapped only on resolved periodic phase-control timestamps'
        metrics['signed_final_phase_lag_rad'] = float(phase_error[-1])
        metrics['maximum_phase_lag_abs_rad'] = float(np.max(np.abs(phase_error)))
    elif any('early' in x or 'terminal' in x for x in wrapper['source_ids']):
        shape = np.sin(np.pi*27*(np.arange(len(m))+.5)/len(m))
        q = eta@shape/(shape@shape)
        qdot = ((u*a)@b/m)@shape/(shape@shape)
        omega = 2*np.sqrt(g*40)/125*np.sin(np.pi*27/64)
        z = (q+1j*qdot/omega)/q[0]
        signed['wrapped_phase_lag_rad'] = np.angle(z*np.exp(1j*omega*time))
        signed['relative_amplitude_error'] = np.abs(z)-1
        metrics['phase_scope'] = 'Wrapped phase only; no high-frequency unwrap from sparse endpoints'
        metrics['signed_final_wrapped_phase_lag_rad'] = float(signed['wrapped_phase_lag_rad'][-1])
    if result['intentional_cap']:
        checks['expected_cap_refusal'] = result['failure'] == 'trial cap' and accepted == 0 and rejected == 2 and np.array_equal(raw['last_eta_m'], eta[0]) and np.array_equal(raw['last_velocity_ms'], u[0]) and np.all(raw['last_face_amount_m3'] == 0) and np.all(raw['last_source_amount_m3'] == 0) and float(raw['last_work']) == 0
    else:
        checks['complete'] = result['status'] == 'complete' and abs(time[-1]-result['duration_s']) < 1e-7
        if result['method'] == 'adaptive':
            checks['accuracy_target'] = metrics['maximum_relative_state_error'] <= .025
    if error_output:
        np.savez_compressed(error_output, **signed)
    metrics['checks'] = {key: bool(value) for key, value in checks.items()}
    return metrics


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('results', type=Path); p.add_argument('output', type=Path)
    p.add_argument('--inputs', type=Path, default=Path(__file__).resolve().parent/'inputs')
    args = p.parse_args(); args.output.mkdir(exist_ok=False, parents=True)
    cases, failures = [], []
    mapping = json.loads((args.inputs/'mapping.json').read_text())
    expected_ids = {item['id']+'--'+method for item in mapping['unique_inputs'] for method in ('fixed-0.125', 'fixed-0.0625', 'adaptive')}
    expected_ids.update('oscillator--'+method for method in ('fixed-0.125', 'fixed-0.0625', 'adaptive'))
    cap_id = next(x['id'] for x in mapping['unique_inputs'] if 'phase-m15-h0.5' in x['source_ids'])
    expected_ids.add(cap_id+'--intentional-cap')
    found = {p.name for p in args.results.iterdir() if (p/'declaration.json').is_file()}
    if found != expected_ids:
        failures.append({'cohort_missing': sorted(expected_ids-found), 'cohort_unexpected': sorted(found-expected_ids)})
    for folder in sorted(args.results.iterdir()):
        if not (folder/'declaration.json').is_file():
            continue
        try:
            identity = folder.name.split('--')[0]
            if identity == 'oscillator':
                expected = {'eta_initial_m': np.array([1.]), 'velocity_initial_ms': np.array([0.]),
                            'output_time_s': np.r_[0., np.cumsum([1., 1.9]*100)]}
            else:
                item = next(x for x in mapping['unique_inputs'] if x['id'] == identity)
                path = args.inputs/(identity+'.npz')
                require(hashlib.sha256(path.read_bytes()).hexdigest() == item['npz_sha256'], 'input hash differs')
                with np.load(path) as data:
                    expected = {k: data[k] for k in data.files}
            cases.append(audit_case(folder, args.output/(folder.name+'-signed-errors.npz'), expected))
        except (ValueError, KeyError, AssertionError) as error:
            failures.append({'id': folder.name, 'error': str(error)})
    refinements = []
    identities = sorted({c['id'].split('--')[0] for c in cases})
    for identity in identities:
        pair = [next((x for x in cases if x['id'] == identity+'--'+method), None) for method in ('fixed-0.125', 'fixed-0.0625')]
        if None in pair:
            failures.append({'id': identity, 'error': 'missing fixed comparison'}); continue
        coarse, fine = pair
        comparisons = {}
        for metric in ('maximum_relative_state_error', 'final_relative_state_error'):
            comparisons[metric] = {'coarse': coarse[metric], 'fine': fine[metric],
                                   'ratio': coarse[metric]/fine[metric] if fine[metric] else None,
                                   'pass': coarse[metric] <= 1e-10 or fine[metric] < coarse[metric]}
        refinements.append({'id': identity, 'comparisons': comparisons})
    report = {'cases': cases, 'errors': failures, 'fixed_refinements': refinements,
              'scope': 'Same manufactured fixed-coefficient equations, no native/transport/observed-skill claim',
              'all_declared_checks_pass': not failures and all(all(c['checks'].values()) for c in cases) and all(all(v['pass'] for v in r['comparisons'].values()) for r in refinements)}
    (args.output/'report.json').write_text(json.dumps(report, indent=2, allow_nan=False)+'\n')
    print(json.dumps({'cases': len(cases), 'errors': failures, 'pass': report['all_declared_checks_pass']}))


if __name__ == '__main__':
    main()
