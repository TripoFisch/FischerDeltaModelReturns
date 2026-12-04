"""Conservative continuous drainable soil zone and delayed return research kernel."""
from __future__ import annotations

import numpy as np


def soil_step(storage, tension, capacity, conductivity, rain, pet, dt=1.0):
    """Exact piecewise hourly ODE with uniform rain/PET; all depths in mm.

    dS/dt = P - actualET - K*(S-F)/(C-F) above field capacity F;
    gravity drainage is zero below F. At capacity C, excess becomes runoff.
    At zero storage, ET can consume current rain only. No event reset.
    """
    s = np.asarray(storage, dtype=float)
    f, c, k = (np.asarray(v, dtype=float) for v in (tension, capacity, conductivity))
    if (any(a.shape != s.shape or not np.isfinite(a).all() for a in (f, c, k))
            or not np.isfinite(s).all() or np.any(s < -1e-10) or np.any(s > c + 1e-10)
            or np.any(f < 0) or np.any(c <= f) or np.any(k < 0)
            or not np.isfinite([rain, pet, dt]).all() or min(rain, pet) < 0 or dt <= 0):
        raise ValueError('invalid soil state, parameters or forcing')
    rate = k / (c - f)
    net = rain - pet
    above = np.maximum(s - f, 0)
    if net >= 0:
        fill = np.minimum(net * dt, np.maximum(f - s, 0))
        duration = dt - fill / net if net else np.full(s.shape, dt)
        duration = np.where(s + fill >= f, duration, 0)
        factor = np.divide(-np.expm1(-rate * duration), rate,
                           out=duration.copy(), where=rate > 0)
        upper = above * np.exp(-rate * duration) + net * factor
        final = np.where(s + fill >= f, f + np.minimum(upper, c - f), s + fill)
        # A saturated interval is possible only when net input exceeds Ks.
        reaches_cap = (net > k) & (upper > c - f)
        crossing = np.zeros(s.shape)
        moving = reaches_cap & (rate > 0)
        crossing[moving] = np.log1p(rate[moving] * (c[moving] - f[moving] - above[moving])
                                      / (net - k[moving])) / rate[moving]
        if net:
            crossing[reaches_cap & (rate == 0)] = (c - f - above)[reaches_cap & (rate == 0)] / net
        runoff = np.where(reaches_cap, (net - k) * np.maximum(duration - crossing, 0), 0)
        et = np.full(s.shape, pet * dt)
        drainage = s + rain * dt - et - runoff - final
    else:
        to_field = np.divide(np.log1p(rate * above / -net), rate,
                             out=above / -net, where=rate > 0)
        upper_duration = np.minimum(dt, to_field)
        factor = np.divide(-np.expm1(-rate * upper_duration), rate,
                           out=upper_duration.copy(), where=rate > 0)
        upper_end = np.maximum(0, above * np.exp(-rate * upper_duration) + net * factor)
        after_upper = np.minimum(s, f) + upper_end
        remaining = dt - upper_duration
        lower_duration = np.minimum(remaining, after_upper / -net)
        final = np.maximum(after_upper + net * remaining, 0)
        active = upper_duration + lower_duration
        et = pet * active + rain * (dt - active)
        runoff = np.zeros(s.shape)
        drainage = above + net * upper_duration - upper_end
    # Roundoff near a threshold is not negative physical water.
    drainage = np.maximum(drainage, 0)
    residual = s + rain * dt - final - et - runoff - drainage
    if np.max(np.abs(residual)) > 1e-9:
        raise ValueError('soil step mass balance failed')
    return final, {'runoff_mm': runoff, 'et_mm': et, 'drainage_mm': drainage, 'residual_mm': residual}


def simulate(rain, pet, profiles, conductivity='representative'):
    rain, pet = np.asarray(rain, float), np.asarray(pet, float)
    if rain.ndim != 1 or rain.shape != pet.shape or not len(rain) or not profiles:
        raise ValueError('forcing and profiles must be nonempty')
    weights = np.array([p['weight'] for p in profiles])
    if not np.isfinite(weights).all() or np.any(weights <= 0) or weights.sum() > 1 + 1e-10:
        raise ValueError('invalid area weights')
    f = np.array([(p['theta_field_capacity'] - p['theta_wilting']) * p['depth_mm'] for p in profiles])
    c = np.array([(p['theta_saturation'] - p['theta_wilting']) * p['depth_mm'] for p in profiles])
    k = np.array([p[f'k_{conductivity}_mm_h'] for p in profiles])
    storage = f.copy()
    flux = {name: np.zeros(len(rain)) for name in ('runoff_mm', 'et_mm', 'drainage_mm', 'residual_mm', 'stored_mm')}
    initial = float(weights @ storage)
    maximum = 0.
    for i, (p, e) in enumerate(zip(rain, pet, strict=True)):
        storage, step = soil_step(storage, f, c, k, p, e)
        for name, value in step.items():
            flux[name][i] = weights @ value
        flux['stored_mm'][i] = weights @ storage
        maximum = max(maximum, float(np.max(np.abs(step['residual_mm']))))
    budget = {'supported_area_fraction': float(weights.sum()), 'rain_mm': float(rain.sum() * weights.sum()),
              'initial_stored_mm': initial, 'final_stored_mm': float(weights @ storage),
              **{name: float(flux[name].sum()) for name in ('runoff_mm', 'et_mm', 'drainage_mm')},
              'maximum_profile_step_residual_mm': maximum}
    budget['residual_mm'] = budget['rain_mm'] + initial - budget['final_stored_mm'] - sum(
        budget[k] for k in ('runoff_mm', 'et_mm', 'drainage_mm'))
    if abs(budget['residual_mm']) > 1e-8:
        raise ValueError('soil run mass balance failed')
    return flux, budget


def reservoir(recharge, initial, tau_hours):
    """Exact reservoir with uniform recharge per hour; no water-generation reset."""
    recharge = np.asarray(recharge, dtype=float)
    if (recharge.ndim != 1 or not len(recharge) or not np.isfinite(recharge).all() or np.any(recharge < 0)
            or not np.isfinite([initial, tau_hours]).all() or initial < 0 or tau_hours <= 0):
        raise ValueError('invalid groundwater input or state')
    decay = np.exp(-1 / tau_hours)
    integration = -np.expm1(-1 / tau_hours) * tau_hours
    storage = float(initial)
    out, stores = [], []
    for amount in recharge:
        after = storage * decay + amount * integration
        out.append(storage + amount - after)
        stores.append(after)
        storage = after
    budget = {'initial_stored_mm': float(initial), 'final_stored_mm': storage,
              'recharge_mm': float(recharge.sum()), 'returned_mm': float(sum(out)), 'tau_hours': float(tau_hours)}
    budget['residual_mm'] = initial + budget['recharge_mm'] - storage - budget['returned_mm']
    if abs(budget['residual_mm']) > 1e-8:
        raise ValueError('groundwater mass balance failed')
    return np.array(out), np.array(stores), budget
