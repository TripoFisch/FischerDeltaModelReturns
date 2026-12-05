"""Single declared global regularization: original gates, development before full."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import time

import numpy as np

from tools.validation.coastal_flux_e3.method import interpolate_psi, split_float32
from tools.validation.coastal_flux_e4.probe import Inputs, diagnostics
from .global_method import Correction
from .probe import HERE, sha, write


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--development-receipt', type=Path, help='Required to admit a full-cohort run')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    plan_path = HERE/'global-plan.json'
    plan = json.loads(plan_path.read_text())
    if args.development_receipt:
        previous = json.loads(args.development_receipt.read_text())
        if not previous['all_gates_pass'] or previous['support'] != 'development' or previous['plan_sha256'] != sha(plan_path):
            raise ValueError('Full-cohort admission requires every unchanged development gate')
    support = 'full' if args.development_receipt else 'development'
    write(args.output/'declaration.json', {'plan': plan, 'plan_sha256': sha(plan_path), 'support': support,
        'development_receipt_sha256': sha(args.development_receipt) if args.development_receipt else None,
        'sources': {path.name: sha(path) for path in sorted(HERE.glob('*')) if path.is_file()},
        'inherited': {str(path.relative_to(HERE.parent)): sha(path) for folder in ('coastal_flux_e3', 'coastal_flux_e4')
                      for path in sorted((HERE.parent/folder).glob('*')) if path.is_file()}})
    inputs = Inputs(args.root)
    original = inputs.model
    inputs.model = Correction(original.xy, original.tri, inputs.bed, original.edges[original.join], original.edges[original.open])
    model = inputs.model
    assert np.array_equal(model.edges, original.edges) and np.array_equal(model.dofs, original.dofs)
    assert sha(inputs.path) == plan['input_sha256']
    quadrature_delta = np.linalg.norm((model.assemble(8)-model.stiffness).data)/np.linalg.norm(model.stiffness.data)
    if support == 'development':
        knots = plan['support']['development_hours']
        intervals = plan['support']['development_intervals']
    else:
        knots, intervals = list(range(337)), list(range(336))
    cache = {}
    def solve(index, fraction=0.):
        key = (index, fraction)
        if key not in cache:
            cache[key] = model.solve(*inputs.forcing_moments(inputs.fields(index, fraction)))
        return cache[key]
    rows, arrays = [], {'edges': model.edges}
    def record(index, fraction, coefficients, label, packed=None):
        decoded = sum(part.astype(float) for part in split_float32(coefficients)) if packed is None else packed
        fields = inputs.fields(index, fraction)
        modes = {name: diagnostics(inputs, fields, values) for name, values in (('float64', coefficients), ('serialized_hi_lo', decoded))}
        for mode in modes.values():
            mode['spatial_trace']['gradient_regularized'] = mode['spatial_trace'].pop('E4')
        rows.append({'label': label, 'hour_index': index, 'fraction': fraction,
                     'time': float(inputs.times[index]+fraction*3600), **modes})
        if support == 'development':
            arrays[label] = coefficients
    for index in knots:
        record(index, 0., solve(index), f'hour_{index}')
    for index in intervals:
        left, middle, right = solve(index), solve(index, .5), solve(index+1)
        bubble = middle-.5*(left+right)
        if support == 'development':
            arrays[f'bubble_{index}'] = bubble
        packed = [sum(part.astype(float) for part in split_float32(values)) for values in (left, right, bubble)]
        for fraction in plan['support']['fractions']:
            record(index, fraction, interpolate_psi(left, right, bubble, fraction), f'interval_{index}_{fraction}',
                   interpolate_psi(*packed, fraction))
    if support == 'full':
        # Each archive stays below the notebook's 8 MB artifact cap.
        for first in range(0, 337, 84):
            last = min(first+84, 337)
            np.savez_compressed(args.output/f'coefficients-{first:03d}.npz',
                indices=np.arange(first, last), psi=np.array([cache[i, 0.] for i in range(first, last)]),
                bubble=np.array([cache[i, .5]-.5*(cache[i, 0.]+cache[i+1, 0.]) if i < 336 else np.zeros(model.dof_n)
                                 for i in range(first, last)]))
    else:
        np.savez_compressed(args.output/'solutions.npz', **arrays)
    passed = all(all(row[mode]['gates'].values()) for row in rows for mode in ('float64', 'serialized_hi_lo'))
    result = {'completed': True, 'support': support, 'plan_sha256': sha(plan_path), 'all_gates_pass': passed,
        'promotion_forbidden': True, 'native_candidate_eligible': False,
        'decision': 'Eligible for the next declared stage only' if passed else 'Rejected; do not run later stages',
        'rows': rows, 'points': len(rows),
        'gate_failures': {name: sum(not row['serialized_hi_lo']['gates'][name] for row in rows) for name in rows[0]['serialized_hi_lo']['gates']},
        'maximum_gradient_ratio': max(row['serialized_hi_lo']['max_gradient_ratio'] for row in rows),
        'maximum_speed_ratio': max(row['serialized_hi_lo']['max_speed_ratio'] for row in rows),
        'maximum_tangent_ratio': max(row['serialized_hi_lo']['max_tangent_jump_over_control_max_speed'] for row in rows),
        'input_sha256': sha(inputs.path), 'geometry_sha256': {'bay': sha(inputs.geo_path), 'coast': sha(inputs.coast_geo_path)},
        'quadrature_relative_norm_8_to_16': float(quadrature_delta), 'elapsed_seconds': time.monotonic()-started}
    write(args.output/'results.json', result)
    print(json.dumps({key: value for key, value in result.items() if key != 'rows'}), flush=True)


if __name__ == '__main__':
    main()
