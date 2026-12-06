"""Execute the frozen manufactured matrix; refuse output overwrite."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from midpoint import Graph

HERE = Path(__file__).resolve().parent


def steps(pattern, horizon):
    result, time, i = [], 0., 0
    while time < horizon - 1e-10:
        h = min(pattern[i % len(pattern)], horizon-time)
        result.append(h)
        time += h
        i += 1
    return np.asarray(result)


def uniform(n=32, periodic=False, columns=False):
    if periodic:
        edges = np.array([(i, (i+1) % n) for i in range(n)])
        return Graph(np.full(n, 62500.), np.full(n, 20000.), np.full(n, 125.), edges, np.full(n, 40.))
    edges = np.array([(n, 0)] + [(i, i+1) for i in range(n-1)] + [(n-1, n+1)])
    distance = np.r_[62.5, np.full(n-1, 125.), 62.5]
    storage = np.full(n, 62500.)
    if columns:
        storage = np.r_[storage, 20e6, 80e6]
    return Graph(storage, np.full(n+1, 20000.), distance, edges,
                 np.full(len(storage), 40.), 0 if columns else 2)


def execute(name, graph, eta, velocity, clock, scheme, out, extra=None, forced=False):
    folder = out/name
    folder.mkdir()
    declaration = {"id": name, "classification": "manufactured fixed-coefficient linear prototype",
                   "scheme": scheme, "storage_m2": graph.storage.tolist(), "area_m2": graph.area.tolist(),
                   "distance_m": graph.distance.tolist(), "edges": graph.edges.tolist(),
                   "depth_m": graph.depth.tolist(), "external_nodes": graph.external_nodes,
                   "gravity": graph.gravity, "duration_s": float(np.sum(clock)), "declared_steps": len(clock),
                   "forcing": "midpoint sinusoidal heads and source" if forced else "zero", **(extra or {})}
    (folder/'declaration.json').write_text(json.dumps(declaration, indent=2)+'\n')
    states, flows, amounts, boundaries, sources, solves = [eta.copy()], [velocity.copy()], [], [], [], []
    times, failure, first_nonwet = [0.], None, None
    for h in clock:
        t = times[-1] + h/2
        boundary = np.zeros(graph.external_nodes)
        source = np.zeros_like(graph.storage)
        if forced:
            boundary[0] = 1e-4*np.sin(2*np.pi*t/300)
            source[7] = .01*np.cos(2*np.pi*t/200)
        try:
            if scheme == 'midpoint':
                new_eta, new_velocity, amount, solve = graph.midpoint(eta, velocity, h, boundary, source)
            else:
                new_eta, new_velocity, amount, solve = graph.kick_drift_mathematical(eta, velocity, h)
            if not np.all(np.isfinite(new_eta)) or not np.all(np.isfinite(new_velocity)):
                raise ValueError('nonfinite mathematical baseline')
        except ValueError as exc:
            failure = {"time_s": times[-1], "step_s": float(h), "reason": str(exc)}
            break
        if np.any(graph.depth+new_eta <= 0) and first_nonwet is None:
            first_nonwet = float(times[-1]+h)
        eta, velocity = new_eta, new_velocity
        times.append(times[-1]+h)
        states.append(eta.copy()); flows.append(velocity.copy())
        amounts.append(amount); boundaries.append(boundary); sources.append(source); solves.append(solve)
    np.savez_compressed(folder/'witness.npz', time_s=np.array(times), eta_m=np.array(states),
                        velocity_ms=np.array(flows), face_amount_m3=np.array(amounts),
                        external_head_m=np.array(boundaries), source_m3s=np.array(sources),
                        solve_backward_error=np.array(solves), declared_steps_s=clock)
    result = {"id": name, "status": "failed" if failure else "complete", "failure": failure,
              "first_nonwet_mathematical_state_s": first_nonwet, "steps": len(times)-1}
    (folder/'results.json').write_text(json.dumps(result, indent=2)+'\n')
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('output', type=Path)
    p.add_argument('--clocks', type=Path, default=HERE/'clocks')
    args = p.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    results = []
    receipt = json.loads((args.clocks/'clocks.json').read_text())
    for name, item in receipt['clocks'].items():
        raw = (args.clocks/item['file']).read_bytes()
        if hashlib.sha256(raw).hexdigest() != item['sha256']:
            raise ValueError('clock hash differs')
        with np.load(args.clocks/item['file']) as clock:
            h = clock['step_s']
        for scheme in ('midpoint', 'kick_drift'):
            graph = uniform()
            eta = 1e-4*np.sin(np.pi*27*(np.arange(32)+.5)/32)
            results.append(execute(name+'-'+scheme, graph, eta, np.zeros(33), h, scheme, args.output,
                                   {'clock_source': item, 'mode': 27, 'reference': 'Dirichlet semidiscrete standing mode'}))
    for mode in (3, 11, 15):
        for h in (.5, .25, .125):
            graph = uniform(periodic=True)
            eta = 1e-4*np.cos(2*np.pi*mode*(np.arange(32)+.5)/32)
            velocity = 1e-4*np.sqrt(9.81/40)*np.cos(2*np.pi*mode*(np.arange(32)+1)/32)
            results.append(execute(f'phase-m{mode}-h{h}', graph, eta, velocity, steps([h], 600), 'midpoint', args.output,
                                   {'mode': mode, 'reference': 'periodic semidiscrete traveling mode', 'fixed_step_s': h}))
    n = 12
    for reversed_orientation in (False, True):
        edges = np.array([(i, i+1) for i in range(n-1)])
        if reversed_orientation:
            edges = edges[:, ::-1]
        graph = Graph(50000*(1+.2*np.cos(np.arange(n))), 18000*(1+.15*np.sin(np.arange(n-1))),
                      100*(1+.2*np.cos(np.arange(n-1))), edges, np.full(n, 40.))
        eta = 1e-4*np.cos(2*np.pi*(np.arange(n)+.5)/n)
        results.append(execute('nonuniform'+('-reversed' if reversed_orientation else ''), graph, eta, np.zeros(n-1),
                               steps([1, 1.9, 3.1, .7], 1200), 'midpoint', args.output))
    graph = uniform(columns=True)
    eta = np.zeros(34); eta[32] = 1e-4
    results.append(execute('finite-columns', graph, eta, np.zeros(33), steps([17, 37, 53, 11], 12000), 'midpoint', args.output))
    graph = uniform(periodic=True)
    results.append(execute('null-mode', graph, np.full(32, 1e-4), np.full(32, 1e-5), steps([17, 37, 53, 11], 1200), 'midpoint', args.output))
    graph = uniform(n=16)
    results.append(execute('prescribed-work', graph, np.zeros(16), np.zeros(17), steps([1, 1.9, 3.1, .7], 1200),
                           'midpoint', args.output, forced=True))
    # Dimensionless independent clock counterexample, no physical water claim.
    oscillator = {}
    for scheme in ('midpoint', 'kick_drift'):
        state = np.array([1., 0.]); values = [state.copy()]
        for h in [1., 1.9]*100:
            if scheme == 'midpoint':
                generator = np.array([[0., 1.], [-1., 0.]])
                state = np.linalg.solve(np.eye(2)-h/2*generator, (np.eye(2)+h/2*generator)@state)
            else:
                state = np.array([state[0]+h*(state[1]-h*state[0]), state[1]-h*state[0]])
            values.append(state.copy())
        oscillator[scheme] = np.array(values)
    np.savez_compressed(args.output/'oscillator.npz', **oscillator, step_s=np.array([1., 1.9]*100))
    (args.output/'results.json').write_text(json.dumps({'cases': results, 'scope': 'synthetic fixed-coefficient only'}, indent=2)+'\n')


if __name__ == '__main__':
    main()
