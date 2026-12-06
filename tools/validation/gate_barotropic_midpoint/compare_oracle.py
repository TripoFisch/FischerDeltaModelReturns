"""Compare the implementation against the root reviewer's pre-outcome oracle."""
import argparse
import json
from pathlib import Path

import numpy as np

from midpoint import Graph


def compare(path):
    oracle = json.loads(path.read_text())
    modal, boundary = [], []
    for expected in oracle['modal']:
        omega = expected['omega']
        graph = Graph(np.array([1.]), np.array([1.]), np.array([1.]), np.array([[0, 1]]),
                      np.array([40.]), 1, omega**2)
        matrix = np.zeros((2, 2))
        for column, (eta, v) in enumerate(((1., 0.), (0., 1.))):
            level, velocity = np.array([eta]), np.array([-v])
            for h in expected['steps']:
                level, velocity, _, _ = graph.midpoint(level, velocity, h, [0.])
            matrix[:, column] = [level[0], -velocity[0]]
        eig = np.linalg.eigvals(matrix)
        radius, phase = float(max(abs(eig))), float(max(np.angle(eig)))
        modal.append({'omega': omega, 'radius_error': abs(radius-expected['midpoint_radius']),
                      'phase_error_rad': abs(phase-expected['midpoint_unwrapped_phase'])})
    for expected in oracle['prescribed_boundary']:
        graph = Graph(np.array([62500.]), np.array([20000.]), np.array([125.]), np.array([[0, 1]]), np.array([40.]), 1)
        eta, velocity, amount, _ = graph.midpoint([.01], [.002], expected['h'], [.02])
        energy = (9.81*62500*eta[0]**2+20000*125*velocity[0]**2)/2
        boundary.append({'h': expected['h'], 'eta_error_m': abs(float(eta[0])-expected['eta_new']),
                         'velocity_error_ms': abs(float(velocity[0])-expected['u_new']),
                         'water_error_m3': abs(float(amount[0])-expected['outward_water']),
                         'energy_metric_error': abs(float(energy)-expected['energy_after'])})
    passed = all(max(x['radius_error'], x['phase_error_rad']) <= 1e-12 for x in modal)
    passed &= all(max(x['eta_error_m'], x['velocity_error_ms']) <= 1e-12 and max(x['water_error_m3'], x['energy_metric_error']) <= 1e-9 for x in boundary)
    return {'pass': passed, 'oracle_created_utc': oracle['created_at_utc'], 'oracle_source_sha256': oracle['source_sha256'],
            'modal': modal, 'boundary': boundary, 'scope': 'Post-outcome implementation comparison to unchanged pre-outcome independent formulas.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('oracle', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    report = compare(args.oracle)
    args.output.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report))
