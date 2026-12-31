"""Fixed, site-agnostic forecast alternatives using only data recorded before publication.

All times in this module are hours relative to the nominal issue. Gauge history ends at
or before zero. Values are discharge, salinity or conductivity in their native units.
"""
import numpy as np

NAMES = {
    "river": ("offset", "storage", "rise", "analog"),
    "salt": ("offset", "phase", "mix", "analog"),
}


def tidal(state, h):
    coeff = state.get("harmonic_coefficients")
    h = np.asarray(h).reshape(-1)
    if coeff is None:
        return np.zeros_like(h)
    w = 3600 * np.asarray(state["harmonic_frequencies_rad_s"])
    cycles = h[:, None] * w
    return np.column_stack([np.cos(cycles), np.sin(cycles)]) @ np.asarray(coeff[1:])


def smooth(h, signal):
    """A 25-hour running background from the already published model trajectory."""
    hours = np.arange(h[-1] + 1)
    series = np.interp(hours, h, signal)
    window = np.ones(25) / 25
    return np.interp(h, hours, np.convolve(np.pad(series, 12, mode="edge"), window, mode="valid"))


def analog(t, obs, h, phase, fallback):
    # Earlier analogues must have at least three days of outcomes before the issue.
    # Work at hourly slots. Exclude neighbors in gaps and avoid dense-sampling bias.
    regular = np.arange(np.ceil(t[0]), np.floor(t[-1]) + 1)
    if len(regular) < 170 or t[-1] < -2:
        return fallback.copy(), 0
    q = np.interp(regular, t, obs)
    nearby = np.minimum(np.abs(regular - t[np.minimum(np.searchsorted(t, regular), len(t)-1)]),
                        np.abs(regular - t[np.maximum(0, np.searchsorted(t, regular)-1)])) <= 1.01
    idx = np.arange(6, len(q) - 72, 3)
    scale = np.ptp(np.quantile(obs, [0.1, 0.9]))
    if scale <= 1e-10:
        return fallback.copy(), 0
    now, trend = obs[-1], obs[-1] - np.interp(t[-1] - 6, t, obs)
    d2 = ((q[idx] - now) / scale)**2 + ((q[idx] - q[idx - 6] - trend) / scale)**2
    if phase:
        # M2 clock approximation, used only for stratifying analogues.
        d2 += (0.5 * np.sin(np.pi * (regular[idx] - t[-1]) / 12.4206012))**2
    valid = np.array([nearby[i-6:i+73].all() for i in idx]) & (d2 < 0.25)
    which = np.flatnonzero(valid)
    if len(which) < 5:
        return fallback.copy(), 0
    pick = which[np.argsort(d2[which])[:12]]
    w = 1 / (0.01 + d2[pick])
    dh = np.minimum(h - t[-1], 72)
    changes = [np.interp(regular[i] + dh, regular, q) - q[i] for i in idx[pick]]
    shifted = now + np.average(changes, axis=0, weights=w)
    weight = np.exp(-h / 48) * np.clip((72 - h) / 12, 0, 1)
    return fallback + weight * (shifted - fallback), len(pick)


def generate(group, state, t, obs, h, raw):
    if t[-1] > 0 or h[0] != 0 or np.any(np.diff(h) <= 0):
        raise ValueError("Invalid issue clock")
    latest = obs[-1]
    tide = tidal(state, h)
    anomaly = obs - tidal(state, t)
    recent = anomaly[t >= -25]
    if len(recent) < 3:
        return {name: raw.copy() for name in NAMES[group]}, 0
    level = np.median(recent)
    response = latest - raw[0]
    if group == "river":
        offset = raw + response * np.exp(-h / 24)
        # Preserve oscillation at tidal gauges and split the initial discrepancy
        # between a fast adjustment and a slower background correction.
        recent_12 = anomaly[t >= -12]
        older_12 = anomaly[(t >= -24) & (t < -12)]
        if len(recent_12) and len(older_12):
            previous = np.mean(older_12)
            current = np.mean(recent_12)
            shift = current - raw[0] + tide[0]
            storage = (raw + shift * np.exp(-h / 72) + (response-shift) * np.exp(-h / 6)
                       + (current - previous) * (h / 12) * np.exp(-h / 12))
        else:
            storage = raw.copy()
        trend = anomaly[-1] - np.interp(t[-1] - 6, t, anomaly)
        climb = anomaly[-1] + trend * (1 - np.exp(-h / 6)) + tide
        rise = raw + (climb - raw) * np.exp(-h / 24)
        other, used = analog(t, obs, h, False, raw)
        return dict(offset=offset, storage=storage, rise=rise, analog=other), used

    offset = raw + response * np.exp(-h / 48)
    baseline = smooth(h, raw)
    native_change = baseline - baseline[0]
    spread = np.ptp(np.quantile(obs, [0.10, 0.90]))
    gain = min(1, spread / max(1e-8, np.ptp(raw)))
    phase = level + tide + gain * native_change
    lo, hi = np.quantile(obs[t >= -72], [0.05, 0.95])
    if hi - lo > 1e-8:
        # Logistic change near the freshwater/salt interface. The factor of four
        # preserves the concentration scale at the midpoint of the transition.
        f = np.clip((level - lo) / (hi - lo), .01, .99)
        z = np.log(f / (1-f)) + 4 * (tide + gain*native_change) / (hi-lo)
        mix = lo + (hi-lo) / (1 + np.exp(-np.clip(z, -40, 40)))
    else:
        mix = raw.copy()
    other, used = analog(t, obs, h, True, level + tide)
    values = dict(offset=offset, phase=phase, mix=mix, analog=other)
    return {name: np.maximum(0, y) for name, y in values.items()}, used
