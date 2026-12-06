"""Independent reconstruction from edge endpoints and raw arrays; no solver import."""
import argparse
import json
from pathlib import Path

import numpy as np
from scipy.linalg import eigh


def exact_state(m, a, d, b, gravity, eta, velocity, time):
    """Independent normal-mode solution of the autonomous semidiscrete equations."""
    root = np.sqrt(m)
    stiffness = gravity*((b/root).T @ ((a/d)[:, None]*(b/root)))
    eig, vectors = eigh(stiffness)
    if np.min(eig) < -1e-12:
        raise ValueError('negative semidiscrete frequency squared')
    omega = np.sqrt(np.maximum(eig, 0))
    position = vectors.T @ (root*eta)
    derivative = vectors.T @ ((b.T@(a*velocity))/root)
    st = np.sinc(omega*time/np.pi)*time
    # 1-cos(x) = 2*sin(x/2)^2 avoids cancellation in the null mode.
    ct = .5*(np.sinc(omega*time/(2*np.pi))*time)**2
    final = vectors @ (np.cos(omega*time)*position+st*derivative)/root
    integral = vectors @ (st*position+ct*derivative)/root
    return final, velocity-gravity/d*(b@integral)


def audit_case(folder):
    dec = json.loads((folder/'declaration.json').read_text())
    result = json.loads((folder/'results.json').read_text())
    with np.load(folder/'witness.npz') as data:
        raw = {key: data[key] for key in data.files}
    if any(not np.all(np.isfinite(value)) for value in raw.values()):
        raise ValueError('nonfinite raw witness')
    m, a, d, depth = [np.array(dec[key]) for key in ('storage_m2', 'area_m2', 'distance_m', 'depth_m')]
    n, f, ext = len(m), len(a), dec['external_nodes']
    incidence = np.zeros((f, n+ext))
    for face, (source, destination) in enumerate(dec['edges']):
        incidence[face, source] -= 1
        incidence[face, destination] += 1
    b, e = incidence[:, :n], incidence[:, n:]
    g = dec['gravity']
    time, eta, velocity = [raw[k] for k in ('time_s', 'eta_m', 'velocity_ms')]
    amount, head, source = [raw[k] for k in ('face_amount_m3', 'external_head_m', 'source_m3s')]
    count = len(time)-1
    for value, shape in ((eta, (count+1, n)), (velocity, (count+1, f)), (amount, (count, f)),
                         (head, (count, ext)), (source, (count, n)), (raw['solve_backward_error'], (count,))):
        if value.shape != shape:
            raise ValueError('witness shape mismatch')
    if count != dec['declared_steps'] or result['status'] != 'complete' or abs(time[-1]-dec['duration_s']) > 1e-7:
        raise ValueError('case did not complete declared horizon')
    h = np.diff(time)
    if time[0] != 0 or np.any(h <= 0) or np.max(np.abs(h-raw['declared_steps_s'])) > 2e-10:
        raise ValueError('witness clock mismatch')
    if any(not np.all(np.isfinite(x)) or np.any(x <= 0) for x in (m, a, d, depth)):
        raise ValueError('nonpositive coefficient')
    if dec['forcing'] == 'zero':
        if np.any(head != 0) or np.any(source != 0):
            raise ValueError('undeclared forcing')
    else:
        middle_time = (time[:-1]+time[1:])/2
        expected_head, expected_source = np.zeros_like(head), np.zeros_like(source)
        expected_head[:, 0] = 1e-4*np.sin(2*np.pi*middle_time/300)
        expected_source[:, 7] = .01*np.cos(2*np.pi*middle_time/200)
        if np.max(np.abs(head-expected_head)) > 1e-16 or np.max(np.abs(source-expected_source)) > 1e-14:
            raise ValueError('prescribed midpoint inputs differ')
    # Independent explicit edge-owner accumulation rather than producer B.T product.
    owners = np.zeros((count, n+ext))
    for face, (src, dst) in enumerate(dec['edges']):
        owners[:, src] -= amount[:, face]
        owners[:, dst] += amount[:, face]
    water = np.diff(eta, axis=0)*m - owners[:, :n] - h[:, None]*source
    midpoint = dec['scheme'] == 'midpoint'
    eta_eval = (eta[:-1]+eta[1:])/2 if midpoint else eta[:-1]
    u_eval = (velocity[:-1]+velocity[1:])/2 if midpoint else velocity[1:]
    requested = h[:, None]*a*u_eval
    gradient = eta_eval@b.T+head@e.T
    momentum = np.diff(velocity, axis=0)+h[:, None]*g/d*gradient
    energy = .5*(g*np.sum(eta**2*m, axis=1)+np.sum(velocity**2*a*d, axis=1))
    work = -h*g*np.sum((u_eval*a)*(head@e.T), axis=1)+h*g*np.sum(eta_eval*source, axis=1)
    work_error = np.diff(energy)-work
    energy_error = energy-energy[0]-np.r_[0., np.cumsum(work)]
    external_owner = owners[:, n:].sum(axis=1)
    source_amount = h*np.sum(source, axis=1)
    global_water = np.sum((eta-eta[0])*m, axis=1) + np.r_[0., np.cumsum(external_owner-source_amount)]
    water_scale = max(np.sum(m*depth), np.sum(np.abs(amount)), np.max(np.sum(np.abs(eta*m), axis=1)))
    water_tol = 1e-7+1e-12*water_scale
    mom_scale = max(float(np.max(np.abs(velocity))), float(np.max(np.abs(h[:, None]*g/d*gradient))))
    mom_tol = 1e-12+1e-10*mom_scale
    energy_scale = max(float(energy[0]), float(np.max(energy)), float(np.sum(np.abs(work))))
    energy_tol = 1e-12+5e-10*energy_scale
    first_nonwet = np.flatnonzero(np.any(eta+depth <= 0, axis=1))
    recorded_nonwet = result['first_nonwet_mathematical_state_s']
    expected_nonwet = None if not len(first_nonwet) else float(time[first_nonwet[0]])
    if recorded_nonwet != expected_nonwet:
        raise ValueError('first nonwet marker differs')
    if midpoint and len(first_nonwet):
        raise ValueError('midpoint accepted nonpositive water depth')
    # Weighted skew and Cayley identities are independent assembled-matrix checks.
    operator = np.block([[np.zeros((n, n)), b.T*a/m[:, None]], [-g*b/d[:, None], np.zeros((f, f))]])
    weight = np.r_[g*m, a*d]
    weighted = weight[:, None]*operator
    skew = np.linalg.norm(weighted+weighted.T)/max(np.linalg.norm(weighted), 1e-300)
    cayley = 0.
    for step in (float(h.min()), float(h.max()), 1., 1.9):
        transform = np.linalg.solve(np.eye(n+f)-step/2*operator, np.eye(n+f)+step/2*operator)
        error = transform.T@(weight[:, None]*transform)-np.diag(weight)
        cayley = max(cayley, float(np.linalg.norm(error)/np.linalg.norm(weight)))
    metrics = {'id': dec['id'], 'scheme': dec['scheme'], 'steps': count, 'duration_s': float(time[-1]),
               'max_local_water_residual_m3': float(np.max(np.abs(water))),
               'max_global_water_residual_m3': float(np.max(np.abs(global_water))),
               'max_shared_face_amount_error_m3': float(np.max(np.abs(amount-requested))),
               'max_momentum_residual_ms': float(np.max(np.abs(momentum))),
               'max_solve_backward_error': float(np.max(raw['solve_backward_error'])),
               'max_step_work_residual': float(np.max(np.abs(work_error))),
               'max_cumulative_energy_work_error': float(np.max(np.abs(energy_error))),
               'max_energy_over_initial': float(np.max(energy)/energy[0]) if energy[0] else None,
               'initial_energy_metric': float(energy[0]), 'max_energy_metric': float(np.max(energy)),
               'energy_units': 'm^5/s^2, physical energy divided by constant density',
               'external_owner_water_m3': float(np.sum(external_owner)),
               'explicit_source_water_m3': float(np.sum(source_amount)),
               'discrete_work': float(np.sum(work)), 'work_scope': 'midpoint quadrature identity, not exact forcing response',
               'minimum_physical_depth_m': float(np.min(eta+depth)), 'first_nonwet_state_s': expected_nonwet,
               'weighted_skew_relative': float(skew), 'cayley_energy_relative': cayley,
               'tolerances': {'water_m3': float(water_tol), 'momentum_ms': mom_tol, 'energy_metric': energy_tol}}
    checks = {'water': max(metrics['max_local_water_residual_m3'], metrics['max_global_water_residual_m3'], metrics['max_shared_face_amount_error_m3']) <= water_tol,
              'momentum': metrics['max_momentum_residual_ms'] <= mom_tol,
              'solve': metrics['max_solve_backward_error'] <= 1e-12,
              'weighted_skew': skew <= 1e-12, 'cayley': cayley <= 1e-12}
    if midpoint:
        checks['energy_work'] = max(metrics['max_step_work_residual'], metrics['max_cumulative_energy_work_error']) <= energy_tol
    metrics['checks'] = {key: bool(value) for key, value in checks.items()}
    if dec['forcing'] == 'zero':
        exact_eta, exact_u = exact_state(m, a, d, b, g, eta[0], velocity[0], time[-1])
        error = g*np.sum(m*(eta[-1]-exact_eta)**2)+np.sum(a*d*(velocity[-1]-exact_u)**2)
        metrics['semidiscrete_relative_state_error'] = float(np.sqrt(error/max(2*energy[0], 1e-300)))
    if dec['id'].startswith('phase-'):
        mode = dec['mode']
        coefficient = np.fft.fft(eta, axis=1)[:, mode]
        phase = np.unwrap(np.angle(coefficient/coefficient[0]))
        omega = 2*np.sqrt(g*40)/125*np.sin(np.pi*mode/32)
        continuum = np.sqrt(g*40)*2*np.pi*mode/4000
        metrics['phase_error_semidiscrete_rad'] = float(phase[-1]+omega*time[-1])
        metrics['phase_error_continuum_rad'] = float(phase[-1]+continuum*time[-1])
        metrics['semidiscrete_frequency_rad_s'] = float(omega)
        metrics['continuum_frequency_rad_s'] = float(continuum)
    return metrics


def audit_oscillator(data):
    if not np.array_equal(data['step_s'], [1., 1.9]*100):
        raise ValueError('oscillator clock differs')
    result = {}
    for name in ('midpoint', 'kick_drift'):
        state = data[name]
        if state.shape != (201, 2) or not np.all(np.isfinite(state)) or not np.array_equal(state[0], [1., 0.]):
            raise ValueError('invalid oscillator states')
        norm = np.sum(state**2, axis=1)
        recurrence = 0.
        for i, h in enumerate(data['step_s']):
            matrix = (np.array([[1-h*h/4, h], [-h, 1-h*h/4]])/(1+h*h/4) if name == 'midpoint'
                      else np.array([[1-h*h, h], [-h, 1.]]))
            expected = matrix@state[i]
            recurrence = max(recurrence, float(np.linalg.norm(state[i+1]-expected)/max(np.linalg.norm(expected), 1e-300)))
        result[name] = {'min_norm2': float(np.min(norm)), 'max_norm2': float(np.max(norm)),
                        'final_norm2': float(norm[-1]), 'max_abs_norm2_error': float(np.max(np.abs(norm-1))),
                        'max_relative_recurrence_error': recurrence,
                        'pass': bool(recurrence <= 1e-12 and (name != 'midpoint' or np.max(np.abs(norm-1)) <= 5e-10))}
    return result


def audit_all(root):
    cases = [audit_case(p) for p in sorted(root.iterdir()) if (p/'declaration.json').is_file()]
    clocks = ['coupled15-early', 'coupled30-early', 'coupled30-terminal', 'coupled30_equal-early',
              'coupled30_halfcfl-early', 'coupled60-early', 'replay30-early', 'replay30_equal-early']
    expected = {clock+'-'+scheme for clock in clocks for scheme in ('midpoint', 'kick_drift')}
    expected.update(f'phase-m{mode}-h{step}' for mode in (3, 11, 15) for step in (.5, .25, .125))
    expected.update(['nonuniform', 'nonuniform-reversed', 'finite-columns', 'null-mode', 'prescribed-work'])
    declared = json.loads((root/'results.json').read_text())['cases']
    if {c['id'] for c in cases} != expected or {c['id'] for c in declared} != expected or len(cases) != len(expected) or len(declared) != len(expected):
        raise ValueError('frozen case cohort differs')
    ratios = []
    for mode in (3, 11, 15):
        ordered = [next(c for c in cases if c['id'] == f'phase-m{mode}-h{h}') for h in (.5, .25, .125)]
        for coarse, fine in zip(ordered, ordered[1:]):
            ratio = coarse['semidiscrete_relative_state_error']/fine['semidiscrete_relative_state_error']
            ratios.append({'mode': mode, 'coarse': coarse['id'], 'fine': fine['id'], 'ratio': ratio, 'pass': 3.5 <= ratio <= 4.5})
    with np.load(root/'nonuniform/witness.npz') as one, np.load(root/'nonuniform-reversed/witness.npz') as two:
        orientation = max(float(np.max(np.abs(one['eta_m']-two['eta_m']))), float(np.max(np.abs(one['velocity_ms']+two['velocity_ms']))))
    with np.load(root/'null-mode/witness.npz') as data:
        null = max(float(np.max(np.abs(data['eta_m']-data['eta_m'][0]))), float(np.max(np.abs(data['velocity_ms']-data['velocity_ms'][0]))))
    with np.load(root/'oscillator.npz') as data:
        oscillator = audit_oscillator(data)
    passed = all(all(c['checks'].values()) for c in cases) and all(r['pass'] for r in ratios)
    passed = passed and orientation <= 1e-12 and null <= 1e-12 and all(c['pass'] for c in oscillator.values())
    return {'schema': 1, 'all_declared_checks_pass': bool(passed), 'case_count': len(cases), 'cases': cases,
            'phase_refinement': ratios, 'orientation_max_state_error': orientation, 'null_max_state_error': null,
            'oscillator': oscillator, 'scope': 'Fixed-coefficient manufactured prototype; no observed skill, native replacement or passive transport.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('results', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    report = audit_all(args.results)
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False)+'\n')
    print(json.dumps({'cases': report['case_count'], 'pass': report['all_declared_checks_pass']}))
