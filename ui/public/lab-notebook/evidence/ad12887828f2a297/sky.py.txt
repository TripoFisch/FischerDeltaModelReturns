"""A geocentric degree-two tidal potential approximation with local admittance."""

import numpy as np
from numpy import cos, pi, sin

from engine import N, emit, forecast, good, layers, memory

RAD = pi / 180


def orbit(m, e):
    # Eccentric anomaly in radians. The two eccentricities are small.
    E = m.copy()
    for _ in range(6):
        E -= (E - e * sin(E) - m) / (1 - e * cos(E))
    assert np.max(abs(E - e * sin(E) - m)) < 1e-9
    return np.arctan2(np.sqrt(1.0 - e * e) * sin(E), cos(E) - e), 1 - e * cos(E)


def bodies(clock):
    # Schlyter epoch 2000 Jan 0.0. Clock is UTC minutes since 1970.
    d = (clock - int(np.datetime64("1999-12-31", "m").astype(int))) / 1440.0
    sun = RAD * (356.0470 + 0.9856002585 * d)
    sw = RAD * (282.9404 + 4.70935e-5 * d)
    a, dist = orbit(sun, 0.016709 - 1.151e-9 * d)
    node = RAD * (125.1228 - 0.0529538083 * d)
    i = 5.1454 * RAD
    w = RAD * (318.0634 + 0.1643573223 * d)
    m = RAD * (115.3654 + 13.0649929509 * d)
    moon, r = orbit(m, 0.0549)
    argument = moon + w
    lam = node + np.arctan2(sin(argument) * cos(i), cos(argument))
    lat = np.arcsin(sin(argument) * sin(i))
    elong = node + w + m - (sun + sw)
    f = w + m
    # Leading evection, variation and solar perturbation corrections.
    lam += RAD * (
        -1.274 * sin(m - 2 * elong)
        + 0.658 * sin(2 * elong)
        - 0.186 * sin(sun)
        - 0.059 * sin(2 * m - 2 * elong)
        - 0.057 * sin(m - 2 * elong + sun)
        + 0.053 * sin(m + 2 * elong)
        + 0.046 * sin(2 * elong - sun)
        + 0.041 * sin(m - sun)
        - 0.035 * sin(elong)
        - 0.031 * sin(m + sun)
        - 0.015 * sin(2 * f - 2 * elong)
        + 0.011 * sin(m - 4 * elong)
    )
    lat += RAD * (
        -0.173 * sin(f - 2 * elong)
        - 0.055 * sin(m - f - 2 * elong)
        - 0.046 * sin(m + f - 2 * elong)
        + 0.033 * sin(f + 2 * elong)
        + 0.017 * sin(2 * m + f)
    )
    r -= (0.58 * cos(m - 2 * elong) + 0.46 * cos(2 * elong)) / 60.2666
    assert np.all((r > 0.85) & (r < 1.15) & (dist > 0.97) & (dist < 1.03))
    eps = RAD * (23.4393 - 3.563e-7 * d)
    theta = RAD * (280.46061837 + 360.98564736629 * (d - 1.5))

    def bands(l, b, radius):
        x = cos(l) * cos(b)
        y = sin(l) * cos(b) * cos(eps) - sin(b) * sin(eps)
        z = sin(l) * cos(b) * sin(eps) + sin(b) * cos(eps)
        h = (x + 1j * y) * np.exp(-1j * theta)
        np.testing.assert_allclose(abs(h) ** 2 + z * z, 1.0, atol=1e-12)
        return h * z / radius**3, h**2 / radius**3

    return (
        bands(lam, lat, r),
        bands(a + sw, 0.0, dist),
        {"moon_relative": [r.min(), r.max()], "sun_relative": [dist.min(), dist.max()]},
    )


def matrix(cols):
    z = np.column_stack(cols)
    return np.column_stack([np.ones(len(z)), z.real, z.imag])


def project(y, X):
    ok = good(y)
    data = X[:N][ok]
    b, _, rank, _ = np.linalg.lstsq(data, y[ok], rcond=None)
    assert rank == X.shape[1]
    return X[N:] @ b, float(np.linalg.cond(data))


def sky(w):
    t = w["t"][0] + 15 * np.arange(2 * N)
    (m1, m2), (s1, s2), info = bodies(t)
    d = m1 + 0.46 * s1
    q = m2 + 0.46 * s2
    m4 = np.exp(-2j * pi * np.arange(2 * N) * 0.25 / (12.420601 / 2))
    designs = {
        "common": [d, q],
        "separate": [m1, m2, s1, s2],
        "shallow": [d, q, d * q, q * q],
        "fourth": [m1, m2, s1, s2, m4],
        "compound": [m1, m2, s1, s2, d * q, q * q],
    }
    return {k: matrix(x) for k, x in designs.items()}, info


def research(w, k):
    speed, salt, stats = forecast(w, k)
    design, meta = sky(w)
    stats.update(meta)
    condition = {}
    for key, a in design.items():
        v, condition[key] = project(w["flow"], a)
        speed[key] = v
        speed[key + "_memory"] = layers(v.mean(1), memory(w["flow"], v.mean(1)))
        if salt:
            salt[key], _ = project(w["jump"], a)
        check, _ = project(a[:N, 2], a)
        np.testing.assert_allclose(check, a[N:, 2], atol=1.0e-8)
    stats["condition"] = condition
    return speed, salt, stats


if __name__ == "__main__":
    emit("sky", research)
