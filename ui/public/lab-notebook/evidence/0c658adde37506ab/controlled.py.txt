"""Energy-preserving accepted steps; pure rejected trials never book transfers."""
import time

import numpy as np

from frozen_midpoint import Graph

TRIAL_COLUMNS = ['start_s', 'step_s', 'error_estimate', 'allowance', 'accepted', 'accepted_substeps',
                 'energy_before', 'energy_after', 'work_booked', 'source_water_booked', 'external_water_booked',
                 'solve_backward_max', 'minimum_depth', 'local_water_max', 'local_momentum_max']


def forcing(dec, t):
    head = np.zeros(dec['external_nodes']); source = np.zeros(len(dec['storage_m2']))
    if dec['forcing'] != 'zero':
        head[0] = 1e-4*np.sin(2*np.pi*t/300)
        source[7] = .01*np.cos(2*np.pi*t/200)
    return head, source


def norm(graph, eta, u):
    return np.sqrt(graph.gravity*np.dot(graph.storage, eta*eta)+np.dot(graph.area*graph.distance, u*u))


def one_step(graph, dec, eta, u, t, h):
    head, source = forcing(dec, t+h/2)
    enew, unew, amount, solve = graph.midpoint(eta, u, h, head, source)
    middle = (eta+enew)/2
    source_amount = h*source
    work = -graph.gravity*np.dot(amount, graph.external@head)+graph.gravity*np.dot(middle, source_amount)
    water = np.max(np.abs(graph.storage*(enew-eta)-graph.internal.T@amount-source_amount))
    momentum = np.max(np.abs(unew-u+h*graph.gravity/graph.distance*(graph.internal@middle+graph.external@head)))
    return {'eta': enew, 'u': unew, 'amount': amount, 'source': source_amount, 'work': work,
            'eta_integral': h*middle, 'head_integral': h*head, 'solve': solve,
            'water': water, 'momentum': momentum, 'min_depth': float(np.min(graph.depth+enew))}


def integrate(dec, initial, outputs, method, *, budget=.02, max_trials=1_000_000,
              deadline=float('inf'), byte_allowance=2_000_000_000):
    graph = Graph(np.array(dec['storage_m2']), np.array(dec['area_m2']), np.array(dec['distance_m']),
                  np.array(dec['edges']), np.array(dec['depth_m']), dec['external_nodes'], dec['gravity'])
    eta, u = initial[0].copy(), initial[1].copy()
    scale = norm(graph, eta, u)
    if not scale:
        scale = np.sqrt(graph.gravity*np.sum(graph.storage))*1e-4
    duration = float(outputs[-1]); total_budget = budget*scale+1e-12
    time_now, suggested, failure = 0., .5, None
    n, f = len(eta), len(u)
    amount_total, source_total, eta_integral, head_integral = np.zeros(f), np.zeros(n), np.zeros(n), np.zeros(dec['external_nodes'])
    work_total = 0.
    history = {'time_s': [0.], 'eta_m': [eta.copy()], 'velocity_ms': [u.copy()],
               'face_amount_m3': [amount_total.copy()], 'source_amount_m3': [source_total.copy()],
               'eta_integral_ms': [eta_integral.copy()], 'head_integral_ms': [head_integral.copy()], 'work': [0.]}
    trials = []; solves = 0; used_bytes = sum(np.asarray(v).nbytes for v in history.values())
    start_cpu = time.process_time(); start_wall = time.monotonic()
    if byte_allowance < used_bytes+4096:
        failure = 'raw output cap'
    for target in outputs[1:]:
        if failure:
            break
        if method.startswith('fixed'):
            cap = float(method.split('-')[1])
            subdivisions = int(np.ceil((target-time_now)/cap))
            fixed_left = subdivisions
        while time_now < target:
            if time.time() >= deadline:
                failure = 'overall 11:00 UTC cutoff'; break
            if len(trials) >= max_trials:
                failure = 'trial cap'; break
            remaining = float(target-time_now)
            h = min(suggested, remaining) if method == 'adaptive' else remaining/fixed_left
            # Exact target assignment below prevents a manufactured roundoff tail.
            if h < 1e-10:
                failure = 'minimum trial step'; break
            before = .5*norm(graph, eta, u)**2
            try:
                full = one_step(graph, dec, eta, u, time_now, h); solves += 1
                if method == 'adaptive':
                    first = one_step(graph, dec, eta, u, time_now, h/2); solves += 1
                    second = one_step(graph, dec, first['eta'], first['u'], time_now+h/2, h/2); solves += 1
                    error = norm(graph, second['eta']-full['eta'], second['u']-full['u'])/3
                    allowance = total_budget*h/duration
                    accepted = error <= allowance
                    proposed = [first, second]
                    factor = 2. if error == 0 else np.clip(.9*np.sqrt(allowance/error), .2, 2.)
                    suggested = h*factor
                else:
                    error, allowance, accepted, proposed = 0., 0., True, [full]
            except ValueError as exc:
                failure = 'invalid trial: '+str(exc); break
            # Account only after the whole trial has been accepted.
            booked_work = booked_source = booked_external = 0.
            if accepted:
                for state in proposed:
                    amount_total += state['amount']; source_total += state['source']
                    eta_integral += state['eta_integral']; head_integral += state['head_integral']
                    work_total += state['work']; booked_work += state['work']
                    booked_source += np.sum(state['source'])
                    booked_external += np.sum(graph.external.T@state['amount'])
                eta, u = proposed[-1]['eta'], proposed[-1]['u']
            trial = [time_now, h, error, allowance, int(accepted), len(proposed) if accepted else 0,
                     before, .5*norm(graph, eta, u)**2, booked_work, booked_source, booked_external,
                     max(x['solve'] for x in proposed), min(x['min_depth'] for x in proposed),
                     max(x['water'] for x in proposed), max(x['momentum'] for x in proposed)]
            trials.append(trial); used_bytes += 8*len(trial)
            if accepted:
                time_now = float(target) if h == remaining else time_now+h
                if method != 'adaptive':
                    fixed_left -= 1
            if used_bytes > byte_allowance-8*(4*n+2*f+dec['external_nodes']+2):
                failure = 'raw output cap'; break
        if failure:
            break
        history['time_s'].append(time_now); history['eta_m'].append(eta.copy()); history['velocity_ms'].append(u.copy())
        history['face_amount_m3'].append(amount_total.copy()); history['source_amount_m3'].append(source_total.copy())
        history['eta_integral_ms'].append(eta_integral.copy()); history['head_integral_ms'].append(head_integral.copy()); history['work'].append(work_total)
        used_bytes += 8*(3*n+2*f+dec['external_nodes']+2)
    arrays = {key: np.asarray(value) for key, value in history.items()}
    arrays['trials'] = np.asarray(trials, dtype=float).reshape(-1, len(TRIAL_COLUMNS))
    arrays['last_eta_m'] = eta; arrays['last_velocity_ms'] = u
    arrays['last_face_amount_m3'] = amount_total; arrays['last_source_amount_m3'] = source_total
    arrays['last_eta_integral_ms'] = eta_integral; arrays['last_head_integral_ms'] = head_integral
    arrays['last_work'] = np.array(work_total); arrays['last_time_s'] = np.array(time_now)
    summary = {'status': 'failed' if failure else 'complete', 'failure': failure, 'method': method,
               'trials': len(trials), 'solves': solves, 'fixed_norm_scale': float(scale), 'relative_budget': budget,
               'total_estimated_budget': float(total_budget), 'accepted_until_s': time_now, 'duration_s': duration,
               'cpu_seconds': time.process_time()-start_cpu, 'wall_seconds': time.monotonic()-start_wall,
               'raw_array_bytes': sum(x.nbytes for x in arrays.values()), 'trial_columns': TRIAL_COLUMNS}
    return arrays, summary
