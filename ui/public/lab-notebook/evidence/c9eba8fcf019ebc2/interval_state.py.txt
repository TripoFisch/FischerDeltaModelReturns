"""Conditional input-bound propagation, explicitly distinct from probability."""
from __future__ import annotations

import numpy as np


def histories(components, caps, stages, stage_count):
    """Keep finite observations; carry last input through gaps with explicit bounds.

    Components have already been delayed to their receiving-inlet clock. No
    target measurements or later input samples participate in gap construction.
    """
    if not components or set(components) != set(caps) or set(components) != set(stages):
        raise ValueError('Each independent component needs its cap and receiving stage')
    arrays = {n: np.asarray(v, dtype=float) for n, v in components.items()}
    shape = next(iter(arrays.values())).shape
    if len(shape) != 1 or not shape[0] or stage_count < 1:
        raise ValueError('Nonempty one-dimensional component histories required')
    for n, v in arrays.items():
        if (v.shape != shape or np.isinf(v).any() or (v[np.isfinite(v)] < 0).any()
                or not np.isfinite(caps[n]) or caps[n] <= 0
                or not isinstance(stages[n], int) or not 0 <= stages[n] < stage_count):
            raise ValueError('Aligned nonnegative finite-or-missing sources and positive caps required')
    complete = np.all(np.column_stack([np.isfinite(v) for v in arrays.values()]), axis=1)
    starts = np.flatnonzero(complete)
    fields = {k: np.full((shape[0], stage_count), np.nan) for k in ('lower', 'point', 'upper')}
    masks = {n: ~np.isfinite(v) for n, v in arrays.items()}
    bounds = {n: {k: np.full(shape, np.nan) for k in fields} for n in arrays}
    if not len(starts):
        return fields, bounds, masks, None
    first = int(starts[0])
    for value in fields.values():
        value[first:] = 0.
    for name, observed in arrays.items():
        last = None
        for i in range(first, shape[0]):
            if np.isfinite(observed[i]):
                last = float(observed[i])
                triple = (last, last, last)
            else:
                triple = (0., last, max(float(caps[name]), last))
            for key, value in zip(fields, triple, strict=True):
                bounds[name][key][i] = value
                fields[key][i, stages[name]] += value
    return fields, bounds, masks, first


def propagate(times, components, caps, stages, k_s, cascade):
    """Three ordered conservative scenarios, sharing the original initialization."""
    t, ks = np.asarray(times, float), np.asarray(k_s, float)
    if (t.ndim != 1 or len(t) < 2 or not np.isfinite(t).all()
            or not np.all(np.diff(t) == t[1] - t[0]) or t[1] <= t[0]):
        raise ValueError('Exact ordered regular time grid required')
    fields, bounds, masks, first = histories(components, caps, stages, len(ks))
    if any(len(v) != len(t) for v in components.values()):
        raise ValueError('Input and output clocks must align')
    trajectories, budgets = {}, {}
    for name, incoming in fields.items():
        trajectories[name], budgets[name] = cascade(t, incoming, ks)
    finite = np.isfinite(trajectories['point'])
    if (np.any(trajectories['lower'][finite] > trajectories['point'][finite] + 1e-9)
            or np.any(trajectories['point'][finite] > trajectories['upper'][finite] + 1e-9)):
        raise ValueError('Positive-system interval ordering violated')
    diagnostic = {
        'initial_complete_row': first, 'input_caps_m3s': {n: float(q) for n, q in caps.items()},
        'missing_component_knots': {n: int(m.sum()) for n, m in masks.items()},
        'known_knots_above_frozen_cap': {n: int(np.count_nonzero(np.asarray(components[n]) > caps[n])) for n in components},
        'budgets': budgets,
        'meaning': 'Conditional forcing-only scenarios, not probabilities or bounds on unknown initial state, geometry, omitted lateral flows or gauge error.',
        'gap_rule': 'After the shared first complete initialization and initial warmup, missing inputs propagate state uncertainty without reinitializing storage.'}
    return trajectories, fields, bounds, masks, diagnostic
