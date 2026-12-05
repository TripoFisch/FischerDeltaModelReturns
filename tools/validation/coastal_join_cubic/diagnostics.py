"""Actual-H P3 bounds and flux ledger at each declared time, including decode."""
import numpy as np

from tools.validation.coastal_flux_e3.probe import summary

from .method import Constrained, bound_operators


def diagnostics(inputs, fields, psi):
    i, m = inputs, inputs.model
    h, u = fields[:2]
    operators = bound_operators(i, fields)
    maxima = [float(np.linalg.norm((op@psi).reshape(offset.shape)+offset, axis=1).max(initial=0)) for op, offset in operators]
    limits = Constrained.limits(fields, m)
    reference = limits/np.array([2., 2., 1.])
    # Simpson integrates the quadratic transport exactly; M1 uses Gauss5 below.
    s, w = np.polynomial.legendre.leggauss(5)
    s, w = (s+1)/2, w/2
    aa, bb = i.edge_local.T
    bary = np.eye(3)[aa, None]*(1-s[None, :, None])+np.eye(3)[bb, None]*s[None, :, None]
    q, dq = m.transport(psi, i.edge_owner[:, None], bary)
    trace = np.einsum('epv,ev->ep', q, i.normals)
    flux = (trace@w)*i.edge_sign
    first = (trace@(w*(2*s-1)))*i.edge_sign
    oa, ob = i.other_local.T
    other_bary = np.eye(3)[oa, None]*(1-s[None, :, None])+np.eye(3)[ob, None]*s[None, :, None]
    other_q, _ = m.transport(psi, i.other_owner[:, None], other_bary)
    other_trace = np.einsum('epv,ev->ep', other_q, i.normals[m.interior])
    normal_jump = trace[m.interior]-other_trace
    cell = np.zeros(len(m.tri))
    np.add.at(cell, i.edge_owner, flux)
    np.add.at(cell, i.other_owner, -(other_trace@w)*i.edge_sign[m.interior])
    target0, target1 = i.forcing_moments(fields)
    # Pointwise curl divergence is identically zero; evaluate every edge Gauss point.
    divergence = np.trace(dq, axis1=-2, axis2=-1)*m.area[i.edge_owner, None]
    result = {'cell_added_flux_m3_s': summary(cell), 'join_flux_residual_m3_s': summary(flux[m.join]-target0),
        'join_first_moment_residual_m3_s': summary(first[m.join]-target1),
        'shore_added_flux_m3_s': summary(flux[m.land]), 'shore_added_normal_trace_m3_s': summary(trace[m.land]),
        'interior_normal_jump_m3_s': summary(normal_jump), 'cell_added_divergence_volume_m3_s': summary(divergence),
        'boundary_added_net_m3_s': float(flux[m.boundary].sum()), 'open_added_m3_s': float(flux[m.open].sum()),
        'join_added_m3_s': float(flux[m.join].sum()), 'minimum_H_m': float(h.min()),
        'control_max_speed_m_s': reference[0], 'control_max_gradient_s_inv': reference[1],
        'bernstein_speed_bound_m_s': maxima[0], 'bernstein_gradient_bound_s_inv': maxima[1],
        'bernstein_tangent_jump_bound_m_s': maxima[2],
        'max_speed_ratio': maxima[0]/reference[0], 'max_gradient_ratio': maxima[1]/reference[1],
        'max_tangent_jump_over_control_max_speed': maxima[2]/reference[0],
        'bound_meaning': 'Sufficient continuous spatial upper bound, not exact spatial maximum; time is screened only.',
        'baseline': 'Raw remapped WCOFS; original control defines unchanged caps.'}
    raw_speed = float(np.linalg.norm(u, axis=1).max())
    raw_gradient = float(np.linalg.norm(np.einsum('tiv,tij->tvj', u[m.tri], m.gradient), axis=(1, 2)).max())
    result['raw_reference'] = {'maximum_speed': raw_speed, 'maximum_gradient': raw_gradient,
        'speed_bound_ratio': maxima[0]/raw_speed, 'gradient_bound_ratio': maxima[1]/raw_gradient}
    errors = [result[key]['max_abs'] for key in ('cell_added_flux_m3_s', 'join_flux_residual_m3_s',
        'shore_added_flux_m3_s', 'shore_added_normal_trace_m3_s', 'interior_normal_jump_m3_s', 'cell_added_divergence_volume_m3_s')]
    result['gates'] = {'flux': max(abs(result['boundary_added_net_m3_s']), *errors) <= .01,
        'first_moment': result['join_first_moment_residual_m3_s']['max_abs'] <= .01,
        'speed': result['max_speed_ratio'] <= 2, 'gradient': result['max_gradient_ratio'] <= 2,
        'tangent_jump': result['max_tangent_jump_over_control_max_speed'] <= 1}
    return result
