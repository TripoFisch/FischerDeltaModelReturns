"""Exact-in-distance propagation of a conservative strip system.

In a steady section with positive downstream velocities, area h dy and
discharge Q_i per strip, Fourier-transform the transient advection and
transverse diffusion problem in time. This removes the longitudinal
upwind error. The transverse grid, scan interpolation and finite transform
duration still require explicit checks.
"""

from dataclasses import dataclass

import numpy as np
from scipy.linalg import expm

from fc_model import exchange


def unit(v):
    return v / v.sum()


@dataclass(frozen=True)
class Section:
    evolution: np.ndarray
    delay: np.ndarray
    source: np.ndarray
    arrival: np.ndarray


def system(g, eps=None):
    a = g.dx * g.depth
    Q = a * g.u
    assert min(Q) > 0
    e = exchange(g, eps)
    L = np.diag(e, 1) + np.diag(e, -1) - np.diag(np.r_[e, 0] + np.r_[0, e])
    G = L / Q[:, None]
    assert np.max(abs(G @ np.ones(len(Q)))) < 1e-9 and np.max(abs(Q @ G)) < 1e-10
    # Three boundary representations for a unit-mass injection.
    # Observation by area measures concentration. Weighting by flow
    # instead gives the mass crossing the observation plane.
    flux = unit(Q)
    area = unit(a)
    values = np.stack([unit(g.open_fraction), area, flux], axis=1) / flux[:, None]
    return Section(G, 1 / g.u, values, np.stack([area, flux]))


def moments(z, length):
    n = len(z.delay)
    # Matrix exponential of the block lower triangular system yields
    # zeroth, first, and second raw moments, without Fourier smoothing.
    # Scale travel time first. The raw second moment can exceed
    # 90 million seconds squared in the synthetic 48 T control.
    scale = length * (z.arrival[1] @ z.delay)
    block = np.kron(np.eye(3), z.evolution)
    block += np.kron(np.diag([1.0, 2.0], -1), np.diag(z.delay)) / scale
    full = expm(block * length)[:, :n] @ z.source
    mass, first, second = np.array([z.arrival @ a for a in np.split(full, 3)])
    assert np.max(abs(mass[1] - 1)) < 1e-8
    mean = first / mass * scale
    variance = second / mass * scale**2 - mean**2
    assert np.min(variance) > -1.0e-7
    return mass, mean, np.sqrt(np.maximum(variance, 0))


NAMES = ["open", "area", "flow"]
WEIGHTS = ["concentration", "passage"]


def shapes(g, lengths, factor=8, sigma=0.50, eps=None):
    z = system(g, eps)
    # Fourier period covers at least the selected multiple of transit.
    period = factor * max(lengths) / g.mean_u()
    n = 2 ** int(np.ceil(np.log2(max(512, period * 2.5 / sigma))))
    t = np.arange(n) * period / n
    omega = 2 * np.pi * np.fft.rfftfreq(n, d=period / n)
    filt = np.exp(-0.5 * (omega * sigma) ** 2)
    freq = np.zeros((len(lengths), len(omega), 2, 3), dtype=complex)
    for j in np.flatnonzero(filt > 1.0e-12):
        G = z.evolution - 1j * omega[j] * np.diag(z.delay)
        for i, L in enumerate(lengths):
            freq[i, j] = filt[j] * z.arrival @ expm(G * L) @ z.source
    pulse = np.fft.irfft(freq, n=n, axis=1)
    for L, profiles in zip(lengths, pulse, strict=True):
        mass, mean, std = moments(z, L)
        assert np.max(abs(profiles.sum(0) - mass)) < 1.0e-8
        for a, obs in enumerate(WEIGHTS):
            for b, kind in enumerate(NAMES):
                p = profiles[:, a, b] / mass[a, b]
                clipped = np.maximum(-p, 0).sum()
                weights = unit(np.maximum(p, 0))
                tbar = weights @ t
                spread = np.sqrt(weights @ (t - tbar) ** 2)
                info = {
                    "mass": mass[a, b],
                    "mean": mean[a, b],
                    "sd": std[a, b],
                    "dt": t[1],
                    "sigma": sigma,
                    "period": period,
                    "negative_weight": clipped,
                    "tail_last_tenth": weights[t > 0.90 * period].sum(),
                    "mean_offset": tbar - mean[a, b],
                    "sd_offset": spread - np.hypot(std[a, b], sigma),
                }
                yield L, kind + "_" + obs, t, weights, info
