"""Report optimizer precision in both scaled and original energy units."""
import argparse
import json
from pathlib import Path

from tools.validation.coastal_join_cubic.probe import sha, write


def audit(folder):
    rows = []
    for path in sorted((folder/'tasks').glob('*/result.json')):
        receipt = json.loads(path.read_text())
        for iteration in receipt['iterations']:
            scale = iteration.get('coordinate_scale', 1.)
            p, d = iteration['objective']*scale**2, iteration['dual_objective']*scale**2
            if not isinstance(p, (int, float)) or not isinstance(d, (int, float)):
                continue
            gap = abs(p-d)
            lift = iteration.get('unconstrained_lift_energy')
            # Objective is 0.5*x'K*x + linear'x; physical energy change is twice it.
            total = None if lift is None else lift+2*p
            rows.append({'label': receipt['label'], 'status': iteration['status'],
                'scale': scale, 'scaled_primal_objective': iteration['objective'],
                'scaled_dual_objective': iteration['dual_objective'],
                'unscaled_primal_objective': p, 'unscaled_dual_objective': d,
                'unscaled_absolute_gap': gap,
                'unscaled_Clarabel_relative_gap': gap/max(1., min(abs(p), abs(d))),
                'lift_energy': lift, 'total_physical_energy': total,
                'unscaled_objective_gap_over_total_energy': None if total is None else gap/abs(total),
                'energy_gap_over_total_energy': None if total is None else 2*gap/abs(total),
                'primal_residual': iteration['primal_residual'], 'dual_residual': iteration['dual_residual']})
    return {'source_sha256': sha(__file__), 'results_sha256': sha(folder/'results.json'), 'rows': rows,
        'interpretation': 'Scaling changes numerical acceptance precision. Same numeric tolerance is not the same original-energy gap tolerance, including relative tolerance with max(1, min(abs(primal),abs(dual))) floor. Physical bounds unchanged. Solved is not exact minimization.',
        'counts': {'constrained_solves': len(rows)},
        'max_unscaled_absolute_gap': max((r['unscaled_absolute_gap'] for r in rows), default=None),
        'max_unscaled_relative_gap': max((r['unscaled_Clarabel_relative_gap'] for r in rows), default=None),
        'max_energy_gap_over_total_energy': max((r['energy_gap_over_total_energy'] for r in rows if r['energy_gap_over_total_energy'] is not None), default=None)}


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder', type=Path)
    p.add_argument('output', type=Path)
    a = p.parse_args()
    result = audit(a.folder)
    write(a.output, result)
    print(json.dumps({k: v for k, v in result.items() if k != 'rows'}))
