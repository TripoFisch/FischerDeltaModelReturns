"""Causal, conservative routing hypotheses; never fitted to target hydrographs.

Discharge-wave storage is not a contaminant-dispersion model. A linear reservoir
is deliberately a testable lumped approximation, not a backwater solver.
"""
from __future__ import annotations

import numpy as np
from fdmr_plugins.river_routing.causal import delayed
from scipy.linalg import expm


def sample(series, times, lag_s=0.):
    return delayed(series.times, series.values, times, lag_s, series.max_gap_s)


def reservoir(times, inflow, k_s, *, discard_time_constants=5.):
    """Exact linear-forcing update of K*dQ/dt = I-Q, with explicit warmup.

    Each uninterrupted block starts at Q=I. We discard five time constants
    (initial-state influence exp(-5), not a bound on unknown flow error). A gap
    ends the block; no missing input is inferred from downstream observations.
    Integration uses endpoint inputs at or before the output time. The exact
    interval outflow integral is input integral minus change in K*Q.
    """
    t, incoming = np.asarray(times, float), np.asarray(inflow, float)
    if (t.ndim != 1 or incoming.shape != t.shape or not len(t)
            or not np.isfinite(t).all() or np.isinf(incoming).any()
            or (np.diff(t) <= 0).any() or not np.isfinite(k_s) or k_s <= 0
            or not np.isfinite(discard_time_constants) or discard_time_constants < 0):
        raise ValueError('Ordered times, aligned finite-or-missing input and positive K required')
    q = np.full(len(t), np.nan)
    visible = np.full(len(t), np.nan)
    error = []
    input_volume = output_volume = storage_change = 0.
    blocks = valid_intervals = 0
    start = None
    # A regular grid is required: an absent knot is as missing as a NaN.
    step = float(np.min(np.diff(t))) if len(t) > 1 else None
    for i in range(len(t)):
        if not np.isfinite(incoming[i]):
            start = None
            continue
        if (start is None or i == 0 or not np.isfinite(q[i - 1])
                or t[i] - t[i - 1] > step * 1.001):
            q[i] = incoming[i]
            start = t[i]
            blocks += 1
        else:
            dt = t[i] - t[i - 1]
            one_minus_decay = -np.expm1(-dt / k_s)
            slope = (incoming[i] - incoming[i - 1]) / dt
            q[i] = (q[i - 1] * (1 - one_minus_decay)
                    + incoming[i - 1] * one_minus_decay
                    + slope * (dt - k_s * one_minus_decay))
            vin = .5 * (incoming[i - 1] + incoming[i]) * dt
            ds = k_s * (q[i] - q[i - 1])
            # Independent analytical integral of the exponential solution.
            vout = ((incoming[i - 1] - slope * k_s) * dt + .5 * slope * dt**2
                    + (q[i - 1] - incoming[i - 1] + slope * k_s)
                    * k_s * one_minus_decay)
            error.append(vin - vout - ds)
            input_volume += vin
            output_volume += vout
            storage_change += ds
            valid_intervals += 1
        if t[i] - start >= discard_time_constants * k_s:
            visible[i] = q[i]
    return visible, {'k_s': float(k_s), 'contiguous_blocks': blocks,
        'valid_intervals': valid_intervals, 'warmup_time_constants': discard_time_constants,
        'finite_output_samples': int(np.isfinite(visible).sum()),
        'input_volume_over_valid_intervals_m3': input_volume,
        'exact_output_volume_over_valid_intervals_m3': output_volume,
        'storage_change_over_valid_intervals_m3': storage_change,
        'max_interval_conservation_error_m3': max(map(abs, error), default=0.),
        'summed_conservation_error_m3': float(sum(error)),
        'restart_rule': 'Q=first finite input; no target assimilation; discard 5K after every restart.'}


def storage_time(length_m, up_fit, down_fit, flow_m3s, start_fraction=0., end_fraction=1.):
    """Integral dV/dQ for linearly varying historical section-area relations.

    A(Q)=a*Q**b, hence dA/dQ=b*A/Q. Uniform reference flow is supplied from
    upstream and already-joined tributary pre-origin means, never target flow.
    """
    if (not np.isfinite([length_m, flow_m3s, start_fraction, end_fraction]).all()
            or length_m <= 0 or flow_m3s <= 0
            or not 0 <= start_fraction < end_fraction <= 1):
        raise ValueError('Positive length/flow and increasing fractions in [0,1] required')
    derivatives = []
    for fit in (up_fit, down_fit):
        a, b = fit['area_a'], fit['area_b']
        if not np.isfinite([a, b]).all() or min(a, b) <= 0:
            raise ValueError('Positive increasing section-area relation required')
        derivatives.append(b * a * flow_m3s ** (b - 1))
    d0, d1 = derivatives
    lo = d0 + start_fraction * (d1 - d0)
    hi = d0 + end_fraction * (d1 - d0)
    return length_m * (end_fraction - start_fraction) * .5 * (lo + hi)


def cascade(times, boundary_inputs, k_s, *, discard_time_constants=5.):
    """Solve the coupled chain and its interface integrals simultaneously.

    Column i of boundary_inputs is independent external flow entering stage i;
    the previous stage's entire integrated outflow enters the next stage once.
    A matrix exponential integrates both Q and its integral exactly for each
    linear-forcing interval, including repeated K values. Merely interpolating
    upstream output endpoints would not conserve its curved outflow integral.
    """
    t, incoming, ks = (np.asarray(v, float) for v in (times, boundary_inputs, k_s))
    n = len(ks)
    if (t.ndim != 1 or len(t) < 2 or ks.ndim != 1 or not n
            or incoming.shape != (len(t), n) or not np.isfinite(t).all()
            or np.isinf(incoming).any() or not np.isfinite(ks).all() or (ks <= 0).any()
            or (np.diff(t) <= 0).any() or not np.isfinite(discard_time_constants)
            or discard_time_constants < 0):
        raise ValueError('Aligned times, stage inputs and positive time constants required')
    step = float(np.min(np.diff(t)))
    # Dimensionless subinterval s in[0,1]. State=[Q, input, delta_input, integral(Q ds)].
    matrix = np.zeros((4*n, 4*n))
    for i in range(n):
        matrix[i, i] = -step / ks[i]
        matrix[i, n+i] = step / ks[i]
        if i:
            matrix[i, i-1] = step / ks[i]
        matrix[n+i, 2*n+i] = 1.
        matrix[3*n+i, i] = 1.
    evolution = expm(matrix)
    out = np.full((len(t), n), np.nan)
    stage_in = np.zeros(n)
    stage_out = np.zeros(n)
    stage_ds = np.zeros(n)
    worst = np.zeros(n)
    state = None
    start = None
    blocks = intervals = 0
    exterior_worst = 0.
    for j in range(len(t)):
        if not np.isfinite(incoming[j]).all():
            state = start = None
            continue
        if state is None or j == 0 or t[j] - t[j-1] > step * 1.001:
            state = np.cumsum(incoming[j])
            start = t[j]
            blocks += 1
        else:
            x = np.concatenate((state, incoming[j-1], incoming[j] - incoming[j-1], np.zeros(n)))
            after = evolution @ x
            new_state = after[:n]
            vout = after[3*n:] * step
            exterior = .5 * (incoming[j-1] + incoming[j]) * step
            vin = exterior + np.concatenate(([0.], vout[:-1]))
            ds = ks * (new_state - state)
            worst = np.maximum(worst, np.abs(vin - vout - ds))
            exterior_worst = max(exterior_worst, abs(exterior.sum() - vout[-1] - ds.sum()))
            stage_in += vin
            stage_out += vout
            stage_ds += ds
            state = new_state
            intervals += 1
        if t[j] - start >= discard_time_constants * ks.sum():
            out[j] = state
    return out, {'stage_k_s': ks.tolist(), 'contiguous_blocks': blocks, 'valid_intervals': intervals,
        'warmup_s': float(discard_time_constants * ks.sum()),
        'finite_outlet_samples': int(np.isfinite(out[:, -1]).sum()),
        'stage_input_volume_m3': stage_in.tolist(), 'stage_output_volume_m3': stage_out.tolist(),
        'stage_storage_change_m3': stage_ds.tolist(),
        'stage_max_interval_conservation_error_m3': worst.tolist(),
        'stage_summed_conservation_error_m3': (stage_in - stage_out - stage_ds).tolist(),
        'max_exterior_interval_conservation_error_m3': float(exterior_worst),
        'internal_flux_rule': 'The same exact integrated outflow enters the adjacent stage; no endpoint-quadrature substitution.',
        'restart_rule': 'Each chain restarts at steady cumulative external input after a missing boundary; discard5*sum(K).'}


def translation(times, sources, delays):
    if set(sources) != set(delays) or not sources:
        raise ValueError('Exactly one independent delay for each source required')
    return np.sum([sample(sources[name], times, delays[name]) for name in sources], axis=0)


def predict(times, sources, means, parameters, *, local=False):
    """The only target-dependent inputs permitted are pre-origin means.

    The through network never consumes Verona/Freeport post-origin flows.
    The separate local lower-reach experiment uses observed Verona as a boundary
    and is explicitly not an end-to-end river forecast.
    """
    t = np.asarray(times, float)
    ks = parameters['storage_segment_k_s']
    trib = parameters['tributary_lag_s']
    old = parameters['existing_delay_s']
    targets = ['freeport_local'] if local else ['verona', 'freeport']
    inputs = {'11425500': sources['11425500'], 'american': sources['american']} if local else {
        name: sources[name] for name in ('11390500', 'feather_below_yuba', 'bear', 'american')}
    diagnostics = {}
    if local:
        forcing = np.column_stack((sample(inputs['11425500'], t), sample(inputs['american'], t, trib['american'])))
        q, diagnostics['local_lower_chain'] = cascade(t, forcing, [ks['verona_american'], ks['american_freeport']])
        lower = q[:, -1]
    else:
        w = sample(inputs['11390500'], t)
        f = sample(inputs['feather_below_yuba'], t, trib['feather_below_yuba']) + sample(inputs['bear'], t, trib['bear'])
        q, diagnostics['upper_chain'] = cascade(t, np.column_stack((w, f)), [ks['wilkins_feather'], ks['feather_verona']])
        upper = q[:, -1]
        forcing = np.column_stack((w, f, np.zeros(len(t)), sample(inputs['american'], t, trib['american'])))
        q, diagnostics['full_chain'] = cascade(t, forcing, [ks[n] for n in
            ('wilkins_feather', 'feather_verona', 'verona_american', 'american_freeport')])
        lower = q[:, -1]
    predictions = {}
    for target in targets:
        station = '11425500' if target == 'verona' else '11447650'
        names = tuple(inputs) if target != 'verona' else tuple(n for n in inputs if n != 'american')
        selected = {n: inputs[n] for n in names}
        anchor = means[station] - sum(means[n] for n in names)
        old_delays = old[target]
        central_delays = {n: old_delays[n] + trib.get(n, 0.) for n in names}
        new_delays = parameters['translation_delay_s'][target]
        predictions[target] = {
            'persistence': np.full(len(t), means[station]),
            'existing_zero_transit_anchored': translation(t, selected, old_delays) + anchor,
            'existing_central_transit_anchored': translation(t, selected, central_delays) + anchor,
            'upstream_translation_absolute': translation(t, selected, new_delays),
            'upstream_storage_absolute': upper if target == 'verona' else lower,
        }
    return predictions, diagnostics


def matched_metrics(times, observed, predictions, start, end, baseline, metric_function):
    """All alternatives share exactly the same target samples and intervals."""
    t, obs = np.asarray(times), np.asarray(observed)
    available = (t >= start) & (t < end) & np.isfinite(obs)
    mask = available.copy()
    for values in predictions.values():
        mask &= np.isfinite(values)
    rows = {name: metric_function(t[mask], obs[mask], values[mask], baseline, 1350.,
                                 bounds=(start, end - 900)) for name, values in predictions.items()}
    finite_times = t[mask]
    dt = np.diff(finite_times)
    covered = dt <= 1350.
    for name, values in predictions.items():
        if not mask.any():
            continue
        error = values[mask] - obs[mask]
        rows[name]['signed_volume_error_covered_m3'] = float(np.sum(.5 * (error[:-1] + error[1:]) * dt * covered))
    return {'available_target_samples': int(available.sum()), 'common_samples': int(mask.sum()),
        'common_covered_hours': float(dt[covered].sum() / 3600),
        'common_time_sha256': __import__('hashlib').sha256(finite_times.astype('<f8').tobytes()).hexdigest(),
        'candidate_available_samples': {n: int((available & np.isfinite(v)).sum()) for n, v in predictions.items()},
        'scores': rows, 'timing_policy': 'No peak/recession timing inferred across gaps or censored edges.'}
