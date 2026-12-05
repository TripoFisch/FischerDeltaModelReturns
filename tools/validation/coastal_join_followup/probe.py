"""Frozen local compatibility probe, retaining all points and no candidate fields."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import time

import numpy as np

from tools.validation.coastal_flux_e3.probe import Inputs
from tools.validation.coastal_flux_e4.method import product_moments
from tools.validation.coastal_flux_e4.extrema import triangle_extrema
from .local_bound import gradients, local_minimum, velocity_gradients

HERE = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False)+'\n')


def recover_transport(model, psi):
    """Read retained P2 coefficients without constructing/solving a new model."""
    by_edge = {tuple(edge): k for k, edge in enumerate(model.edges)}
    result = []
    for nodes in model.tri:
        local_edges = [(a, b, by_edge[tuple(sorted((int(nodes[a]), int(nodes[b]))))])
                       for a, b in ((0, 1), (1, 2), (2, 0))]
        g = gradients(model.xy[nodes])
        vertex = psi[nodes] - psi[nodes[0]]
        q = []
        for k in range(3):
            d = sum(vertex[i]*(4*(k == i)-1)*g[i] for i in range(3))
            for a, b, index in local_edges:
                d += 4*(psi[model.n+index]-psi[nodes[0]])*((k == a)*g[b]+(k == b)*g[a])
            q.append([d[1], -d[0]])
        result.append(q)
    return np.asarray(result)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root', type=Path)
    p.add_argument('e4', type=Path)
    p.add_argument('output', type=Path)
    args = p.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    plan = json.loads((HERE/'plan.json').read_text())
    declaration = {'plan': plan, 'plan_sha256': sha(HERE/'plan.json'),
        'sources': {str(path.relative_to(HERE)): sha(path) for path in sorted(HERE.glob('*')) if path.is_file()},
        'retained_E4': {name: sha(args.e4/name) for name in ('solutions.npz', 'results.json')},
        'execution_note': 'Use actual configured fdmr-research-hour.slice; plan shorthand research-hour.slice was not the host slice name. No physical/test change.'}
    write(args.output/'declaration.json', declaration)
    start = time.monotonic()
    inputs = Inputs(args.root)
    m = inputs.model
    with np.load(args.e4/'solutions.npz') as file:
        saved = {key: file[key] for key in file.files}
    assert np.array_equal(saved['edges'], m.edges)
    fixed = set(m.fixed.tolist())
    by_cell = {cell: [] for cell in range(len(m.tri))}
    for edge in fixed:
        by_cell[m.owners[edge][0]].append(edge)
    selected = sorted(cell for cell, edges in by_cell.items() if len(edges) >= 2)
    join_index = {edge: i for i, edge in enumerate(m.join)}
    normal = np.c_[m.xy[m.edges[:, 1], 1]-m.xy[m.edges[:, 0], 1],
                   m.xy[m.edges[:, 0], 0]-m.xy[m.edges[:, 1], 0]]
    join_normal = normal[m.join]*inputs.coast_sign[:, None]
    lengths = np.linalg.norm(join_normal, axis=1)
    points = [(i, 0., f'hour_{i}') for i in plan['support']['hours']]
    points += [(i, a, f'interval_{i}_{a}') for i in plan['support']['intervals'] for a in plan['support']['fractions']]
    rows, seam = [], []
    for index, fraction, label in points:
        h, u, bh, bu = inputs.fields(index, fraction)
        coast_mom = product_moments(m.xy, m.edges[m.join], join_normal, h, u)
        bay_mom = product_moments(inputs.bay_xy, inputs.bay_trace_edges, -join_normal, bh, bu)
        target0, target1 = [-a-b for a, b in zip(bay_mom, coast_mom)]
        gu = np.einsum('tiv,tij->tvj', u[m.tri], m.gradient)
        control_gradient = float(np.linalg.norm(gu, axis=(1, 2)).max())
        control_speed = float(np.linalg.norm(u, axis=1).max())
        retained_q = recover_transport(m, saved[label])
        bay_nodes, coast_nodes = inputs.bay_trace_edges, m.edges[m.join]
        level_difference = (bh-inputs.bay_bed)[bay_nodes] - (h-inputs.bed)[coast_nodes]
        dv = bu[bay_nodes]-u[coast_nodes]
        for edge_index, (bay_pair, coast_pair) in enumerate(zip(bay_nodes, coast_nodes)):
            unit_normal = join_normal[edge_index]/lengths[edge_index]
            tangent = np.array([-unit_normal[1], unit_normal[0]])
            seam.append({'label': label, 'join_index': edge_index, 'coast_edge': int(m.join[edge_index]),
                'length_m': float(lengths[edge_index]),
                'bay_bed_m': inputs.bay_bed[bay_pair].tolist(), 'coast_bed_m': inputs.bed[coast_pair].tolist(),
                'bay_H_m': bh[bay_pair].tolist(), 'coast_H_m': h[coast_pair].tolist(),
                'bay_minus_coast_level_m': level_difference[edge_index].tolist(),
                'bay_minus_coast_normal_velocity_m_s': (dv[edge_index]@unit_normal).tolist(),
                'bay_minus_coast_tangent_velocity_m_s': (dv[edge_index]@tangent).tolist(),
                'Bay_outflow_m3_s': float(bay_mom[0][edge_index]), 'coast_outflow_m3_s': float(coast_mom[0][edge_index]),
                'required_added_coast_outflow_m3_s': float(target0[edge_index]),
                'required_added_first_moment_m3_s': float(target1[edge_index])})
        for cell in selected:
            nodes = m.tri[cell]
            edges = []
            for edge in sorted(by_cell[cell]):
                a, b = [int(np.flatnonzero(nodes == node)[0]) for node in m.edges[edge]]
                k = join_index.get(edge)
                edges.append((a, b, normal[edge]*m.signs[edge][0],
                              0. if k is None else target0[k], 0. if k is None else target1[k]))
            optimal, result = local_minimum(m.xy[nodes], h[nodes], u[nodes], edges)
            result.update(label=label, hour_index=index, fraction=fraction, triangle=cell,
                          constrained_edges=sorted(by_cell[cell]), join_edges=[e for e in by_cell[cell] if e in join_index],
                          control_global_gradient_s_inv=control_gradient, control_global_max_speed_m_s=control_speed,
                          xy=m.xy[nodes].tolist(), H=h[nodes].tolist(), base_u=u[nodes].tolist(),
                          constraints=[{'a': a, 'b': b, 'normal': n.tolist(), 'M0': float(v), 'M1': float(w)} for a, b, n, v, w in edges],
                          retained_E4_q=retained_q[cell].tolist(),
                          retained_E4_vertex_gradient_s_inv=float(np.linalg.norm(velocity_gradients(m.xy[nodes], h[nodes], u[nodes], retained_q[cell]), axis=(1, 2)).max()))
            if optimal is not None:
                ratio = result['maximum_gradient']/control_gradient
                speed, continuous_gradient = triangle_extrema(h[nodes][None], u[nodes][None], optimal[None], gradients(m.xy[nodes])[None])
                gradient = optimal.T@gradients(m.xy[nodes])
                flux_errors = []
                for a, b, n, v, w in edges:
                    values = optimal[[a, b]]@n
                    flux_errors += [float(values.mean()-v), float((values[1]-values[0])/6-w)]
                result.update(local_optimal_q=optimal.tolist(), lower_bound_over_control=ratio,
                    local_gradient_necessary_gate_pass=ratio <= plan['gates']['gradient_over_same_time_control_max'],
                    local_optimum_continuous_max_gradient_s_inv=float(continuous_gradient[0]),
                    local_optimum_analytic_max_speed_m_s=float(speed[0]),
                    local_max_moment_residual_m3_s=max(abs(x) for x in flux_errors),
                    local_added_divergence_m3_s=float(np.trace(gradient)*m.area[cell]))
                if max(abs(x) for x in flux_errors+[result['local_added_divergence_m3_s']]) > plan['gates']['flux_m3_s']:
                    raise ValueError('Local minimizer violates frozen flux gate')
            rows.append(result)
    endpoints = np.unique(m.edges[m.join])
    bay_endpoints = np.unique(inputs.bay_edges)
    summary = {'completed': True, 'promotion_forbidden': True, 'new_field_candidate': False,
        'input_sha256': sha(inputs.path), 'geometry_sha256': {'bay': sha(inputs.geo_path), 'coast': sha(inputs.coast_geo_path)},
        'selected_triangles': selected, 'retained_points': len(points), 'local_cases': len(rows),
        'local_necessary_gradient_failures': sum(r.get('local_gradient_necessary_gate_pass') is False for r in rows),
        'maximum_local_lower_bound_over_control': max(r.get('lower_bound_over_control', 0) for r in rows),
        'coast_seam_bed_range_m': [float(inputs.bed[endpoints].min()), float(inputs.bed[endpoints].max())],
        'bay_seam_bed_range_m': [float(inputs.bay_bed[bay_endpoints].min()), float(inputs.bay_bed[bay_endpoints].max())],
        'coast_seam_vertices_at_100m_cap': int(np.sum(inputs.bed[endpoints] >= 100)),
        'coast_all_vertices_at_100m_cap': int(np.sum(inputs.bed >= 100)),
        'maximum_absolute_seam_level_mismatch_m': max(abs(x) for r in seam for x in r['bay_minus_coast_level_m']),
        'elapsed_seconds': time.monotonic()-start,
        'interpretation': 'Any failed necessary local bound rules out that P2 one-sided boundary specification under the retained gradient gate. Passing bounds do not establish global compatibility or observation skill.'}
    write(args.output/'local-cases.json', {'rows': rows})
    write(args.output/'seam-ledger.json', {'rows': seam})
    write(args.output/'results.json', summary)
    print(json.dumps(summary), flush=True)


if __name__ == '__main__':
    main()
