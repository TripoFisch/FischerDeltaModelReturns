"""A two-layer section with a common barotropic pressure impulse.

All velocities are complex east + i north. Indices 0, 1 represent the
shallow upper and lower layers. Indices 2, 3 represent the deep pair.
The first axis batches independent estimates. No meter values enter here.
"""
from __future__ import annotations

import numpy as np


G = 9.81
RHO = 1025.
Z0 = .001
DT = 900.
GRADIENTS = ("friction", "measured", "opposite", "twice", "no_heat", "lag",
             "slow", "friction_straight", "measured_straight")


def prepare(forcing, labels=GRADIENTS):
    now = forcing["instant"]
    base = np.zeros_like(now)
    vectors = dict(friction=base, measured=now, opposite=-now, twice=.5*now,
                   no_heat=forcing["no_heat"], lag=np.vstack([base[:1], now[:-1]]),
                   slow=forcing["slow"], friction_straight=base, measured_straight=now)
    slope = np.stack([vectors[key] for key in labels], axis=1)
    return np.where(np.isfinite(slope).all(-1, keepdims=True), slope, 0.)


def series(data, substeps):
    """Interpolate the supplied two-hour archive to momentum endpoints."""
    t = np.arange((len(data)-1)*8*substeps + 1) / (8*substeps)
    q = np.arange(len(data))
    return np.stack([np.interp(t, q, v) for v in data.T], axis=-1)


def log_mean(h):
    """Mean of log(1+y/z0) from the bed to height h."""
    return (1. + Z0/h)*np.log1p(h/Z0) - 1.


def link(matrix, i, j, area, strength):
    # Equal and opposite momentum transfer, including unequal class widths.
    a = strength / area[i]
    b = strength / area[j]
    matrix[:, i, i] += a
    matrix[:, i, j] -= a
    matrix[:, j, j] += b
    matrix[:, j, i] -= b


def momentum(u, w, z, tide, width, axis, latitude, labels, forcing, substeps=1,
             extension=None):
    """Match the prescribed vector transport at every stage, including rotation."""
    n = len(labels)
    m = n*u.shape[1]
    dt = DT / substeps
    mean = z @ w
    assert min(z) + min(tide) > 0.
    assert abs(w.sum() - 1.) < 1.e-12
    coriolis = 2*7.292115e-5 * np.sin(np.deg2rad(latitude))
    rotation = np.tile([0. if key.endswith("_straight") else coriolis for key in labels],
                       u.shape[1])
    identity = np.eye(4)[None, :, :] * (1. + 1j*dt*rotation[:, None, None])
    base_motion = np.repeat(series(u, substeps), n, axis=1)
    level = series(tide[:, None], substeps)[:, 0]
    slopes = prepare(forcing, labels) if extension is None else extension.slopes
    assert len(level) == (len(slopes)-1)*substeps + 1
    gradients = np.tile(slopes, (1, u.shape[1], 1))
    states = np.empty((len(u), m, 4), complex)
    prior = states[0] = np.repeat(base_motion[0, :, None], 4, axis=1)
    peak = np.zeros(m)
    peak_velocity = np.zeros(m)
    face = ((0, 2), (1, 2), (1, 3))

    for j in range(1, len(level)):
        clock = (j + substeps - 1)//substeps
        target = (mean + level[j])*base_motion[j]
        h = z + level[j]
        area = np.repeat(w*h/2., 2)
        # Implicit in velocity with drag speeds and transfer rates lagged one step.
        response = identity.copy()
        lower_log = log_mean(.5*h)
        delta_log = 2*(log_mean(h) - lower_log)
        shear_velocity = np.abs(prior[:, 1::2])*(.4/lower_log)
        bottom = dt*shear_velocity*(.4/lower_log)*2./h
        response[:, 1, 1] += bottom[:, 0]
        response[:, 3, 3] += bottom[:, 1]
        mixing = .2*shear_velocity/delta_log + 2.e-5/h
        # Overlap lengths from the surface, assuming h[0] <= h[1].
        lengths = (.5*h[0], min(.5*h[1], h[0]) - .5*h[0],
                   max(0., h[0] - .5*h[1]))
        bulk = gradients[clock]
        grad_top = bulk[:, 0]
        grad_bottom = 2.*grad_top + bulk[:, 1]
        scale = axis*(G/(4*RHO))
        pressure = scale*np.column_stack([grad_top*h[0], grad_bottom*h[0],
                                          grad_top*h[1], grad_bottom*h[1]])
        lateral = []
        for (i, k), contact in zip(face, lengths):
            exchange = .01*contact*np.abs(prior[:, i] - prior[:, k])/width
            lateral.append(exchange)
            link(response, i, k, area, dt*exchange)
        if extension is not None:
            pressure, mixing = extension.forces(clock, prior, area, h, mixing, pressure,
                                                 lateral, lengths, dt)
        link(response, 0, 1, area, dt*w[0]*mixing[:, 0])
        link(response, 2, 3, area, dt*w[1]*mixing[:, 1])

        rhs = np.ones((m, 4, 2), complex)
        rhs[:, :, 0] = prior + dt*pressure
        inverse = np.linalg.solve(response, rhs)
        free, unit = inverse[:, :, 0], inverse[:, :, 1]
        increment = (target - free @ area)/(unit @ area)
        current = free + increment[:, None]*unit
        peak = np.maximum(peak, abs(current @ area - target))
        peak_velocity = np.maximum(peak_velocity, abs(current).max(axis=1))
        prior = current
        if j % (8*substeps) == 0:
            states[j//(8*substeps)] = current
    if not np.isfinite(states).all() or np.max(peak) > 1.e-9 or not np.isfinite(peak).all():
        raise ArithmeticError("failed volume transport check")
    return states, peak, peak_velocity


def vector(a):
    return np.stack([a.real, a.imag], axis=-1)


def sample(pair, h, y, piece=False):
    """Reconstruct at height y/H with both half-depth averages preserved."""
    upper = pair[:, 0:1]
    lower = pair[:, 1:2]
    if piece:
        return np.where(np.isfinite(y), np.where(y >= .5, upper, lower), np.nan)
    profile = log_mean(h[:, None])
    centre = (upper + lower)*.5
    # Add linear shear to the log-law shape, factor four because the mean
    # of y/H - .5 over the upper half is .25 and over the lower half -.25.
    deviation = lower - centre * log_mean(.5*h[:, None]) / profile
    return centre * np.log1p(h[:, None]*y/Z0)/profile - 4.*(y-.5)*deviation


def manufactured():
    n = 60
    w = np.array([.3, .7])
    z = np.full(2, 12.)
    t = np.arange(n)
    u = (.4+.2j)*np.sin(t[:, None])
    tide = .2*np.cos(t)
    columns = np.tile([.0005, .0003], (8*(n-1)+1, 1))
    data = dict(instant=columns, slow=columns, no_heat=columns)
    labels = ("friction", "measured", "opposite")
    still = np.zeros_like(u)
    for source in (still, u):
        state, error, _ = momentum(source, w, z, tide, 500., 1., 0., labels, data)
        assert np.max(error) < 1.e-12
        assert np.max(abs(state[:, :, :2]-state[:, :, 2:])) < 1.e-10
        if source is still:
            assert np.max(abs(state[:, 0])) < 1.e-12
            assert np.max(abs(state[:, 1] + state[:, 2])) < 1.e-12
            assert state[-1, 1, 1].real > 0. > state[-1, 1, 0].real
    x = (np.arange(50000) + .5)/50000
    pair = np.array([[.3+.1j, -.1-.4j]])
    profile = sample(pair, np.array([14.]), x[None])[0]
    assert abs(profile[:25000].mean()-pair[0, 1]) < 1.e-7
    assert abs(profile[25000:].mean()-pair[0, 0]) < 1.e-7
    return True
