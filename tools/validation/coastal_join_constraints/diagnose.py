"""Non-admitting failure diagnosis; no new candidate or changed numerical gate."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np
from scipy import sparse

from tools.validation.coastal_flux_e4.probe import Inputs


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("full", type=Path)
    p.add_argument("local_method", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--raw", action="store_true")
    a = p.parse_args()
    a.output.mkdir(parents=True, exist_ok=False)
    spec = importlib.util.spec_from_file_location("retained_local_bound", a.local_method)
    method = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(method)
    if a.raw:
        from tools.validation.coastal_join_constraints.raw_method import RawInputs
        i = RawInputs(a.input)
    else:
        i = Inputs(a.input)
    m = i.model
    fields = i.fields(268)
    h, u = fields[:2]
    target0, target1 = i.forcing_moments(fields)
    cell = 1996
    nodes = m.tri[cell]
    edges, rows = [], []
    join = {edge: k for k, edge in enumerate(m.join)}
    for edge in m.fixed:
        if m.owners[edge][0] != cell:
            continue
        first, last = m.edges[edge]
        normal = np.array([m.xy[last, 1]-m.xy[first, 1], m.xy[first, 0]-m.xy[last, 0]])*m.signs[edge][0]
        k = join.get(edge)
        edges.append((int(np.flatnonzero(nodes == first)[0]), int(np.flatnonzero(nodes == last)[0]), normal,
                      0. if k is None else target0[k], 0. if k is None else target1[k]))
    optimal, bound = method.local_minimum(m.xy[nodes], h[nodes], u[nodes], edges)
    reference_velocity = fields.control_velocity if a.raw else u
    gradient = np.einsum("tiv,tij->tvj", reference_velocity[m.tri], m.gradient)
    reference = float(np.linalg.norm(gradient, axis=(1, 2)).max())
    bound.update(hour=268, triangle=cell, xy=m.xy[nodes].tolist(), H=h[nodes].tolist(), base_u=u[nodes].tolist(),
        constraints=[{'a': e[0], 'b': e[1], 'normal': e[2].tolist(), 'M0': float(e[3]), 'M1': float(e[4])} for e in edges],
        control_global_gradient_s_inv=reference, lower_bound_over_control=bound['maximum_gradient']/reference,
        local_optimal_q=optimal.tolist(), scope="Local necessary vertex-gradient bound; relaxing global sharing/speed/tangent cannot make the minimum larger.",
        local_method_sha256=hashlib.sha256(a.local_method.read_bytes()).hexdigest())
    (a.output/'local-hour268.json').write_text(json.dumps(bound, indent=2)+'\n')
    d = np.load(a.full/'tasks/hour-268/failed-cone.npz')
    matrix = sparse.csc_matrix((d['A_data'], d['A_indices'], d['A_indptr']), shape=d['A_shape'])
    z, b, dims = d['z'], d['b'], d['cone_dims']
    starts = np.r_[0, np.cumsum(dims)[:-1]]
    original = b.copy()
    original[starts] += 1e-6
    certificate = {'b_dot_z_guarded': float(b@z), 'b_dot_z_original_limits': float(original@z),
        'At_z_infinity': float(np.max(np.abs(matrix.T@z))),
        'max_dual_cone_violation': float(max(np.linalg.norm(z[s+1:s+n])-z[s] for s, n in zip(starts, dims))),
        'max_abs_z': float(np.max(np.abs(z))), 'scope': 'Floating-point dual evidence, not an exact symbolic infeasibility proof.'}
    (a.output/'dual-hour268.json').write_text(json.dumps(certificate, indent=2)+'\n')
    for file in sorted((a.full/'tasks').glob('*/result.json')):
        row = json.loads(file.read_text())
        if not row['success']:
            last = row['iterations'][-1]
            rows.append({'hour': row['index'], 'status': row['status'], 'primal_residual': last['primal_residual'],
                'dual_residual': last['dual_residual'], 'objective_gap': last['objective']-last['dual_objective']
                if isinstance(last['objective'], (float, int)) and isinstance(last['dual_objective'], (float, int)) else None})
    (a.output/'rejected-statuses.json').write_text(json.dumps(rows, indent=2)+'\n')
    print(json.dumps({'local_lower_bound_ratio': bound['lower_bound_over_control'], 'local_rank': bound['rank'], 'local_nullity': bound['nullity'], 'rejected_almost_solved': len(rows), 'dual': certificate}))


if __name__ == '__main__':
    main()
