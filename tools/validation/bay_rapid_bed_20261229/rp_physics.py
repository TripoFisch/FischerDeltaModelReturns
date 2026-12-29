"""Compare bulk-flow laws using measured geometry, never inferred bed texture from velocity."""

from dataclasses import replace

import numpy as np
from fdmr_plugins.river_routing.channel import wide_channel
from scipy.optimize import least_squares, minimize_scalar

from rp_data import WIDTH, G, rows, subsets
from rp_sources import save

CONTROLS = ("manning", "reference_n", "reference_c", "fitted_n")
POWER = ("grain", "center", "bed_published", "bed_fitted")
DRAG = ("linear", "quadratic", "displaced")
METHODS = CONTROLS + POWER + DRAG
SLOPES = ("grade", "slope")
BOUNDS = (0.01, 40.0)


def section(h, width=WIDTH):
    if width is None:
        return h
    return h * width / (width + 2 * h)


def variable(r, k, a, b):
    z = r / k
    return a * b * z / np.sqrt(a * a + b * b * z ** (5.0 / 3.0))


def uniform(v, p, method, h):
    # Invert the active Sturgeon area relation at prescribed depth.
    n, c = parameters(p, method)
    if c is None:
        return h ** (2.0 / 3.0) * np.sqrt(v.s) / n
    return c * np.sqrt(h * v.s)


def parameters(p, method):
    if method == "reference_c":
        return None, p[method]
    return p[method], None


def vector(v, p, method, h=None, width=WIDTH):
    if h is None:
        h = v.h
    if method in CONTROLS:
        return uniform(v, p, method, h)
    r = section(h, width)
    if method in ("grain", "center", "bed_published", "bed_fitted"):
        k, a, b = {
            "grain": (v.d, 6.5, 2.5),
            "center": (v.line, 5.5, 1.0),
            "bed_published": (v.bed, 5.0, 1.0),
            "bed_fitted": (v.bed, *p["bed_fitted"]),
        }[method]
        return np.sqrt(G * r * v.s) * variable(r, k, a, b)
    if method not in DRAG:
        raise ValueError(method)
    # Quadrature subtraction isolates a possible protrusion scale above
    # the reference bed texture. This is a candidate, not observed height.
    extra = np.sqrt(np.maximum(0.0, v.bed**2 - p["reference_sigma"] ** 2))
    if method == "displaced":
        flowing = h - np.minimum(0.8 * h, p[method] * extra)
        rr = section(flowing, width)
        return np.sqrt(G * rr * v.s) * variable(rr, v.d, 6.5, 2.5) * flowing / h
    exponent = 1 if method == "linear" else 2
    drag = 1.0 / variable(r, v.d, 6.5, 2.5) ** 2 + p[method] * (extra / r) ** exponent
    return np.sqrt(G * r * v.s / drag)


def depth(v, p, method, qw=None, width=WIDTH):
    # Solve per unit width. Only supplied discharge, slope and bed
    # properties are available to this inverse, not the observed depth.
    if qw is None:
        qw = v.q / WIDTH
    assert np.all(np.isfinite(qw) & (qw > 0))
    lo = np.zeros(len(v))
    hi = np.ones(len(v))
    for _ in range(15):
        more = hi * vector(v, p, method, hi, width) < qw
        if not np.any(more):
            break
        hi[more] *= 2.0
    assert np.all(hi * vector(v, p, method, hi, width) >= qw)
    for _ in range(61):
        mid = (lo + hi) / 2.0
        left = mid * vector(v, p, method, mid, width) < qw
        lo = np.where(left, mid, lo)
        hi = np.where(left, hi, mid)
    return (lo + hi) / 2.0


def actual(v, p, method, width=WIDTH):
    # Run the shipping Sturgeon closure at every matched laboratory flow.
    n, c = parameters(p, method)
    w = 1.0 if width is None else width
    out = []
    for q, s, h in zip(v.q, v.s, v.h, strict=True):
        shape = wide_channel(w, float(s), manning_n=n, chezy=c)
        implied = (h * w / shape.area_a) ** (1.0 / shape.area_b)
        out.append((shape.velocity(implied), shape.depth(q) if q > 0 else np.nan))
    u, d = np.asarray(out).T
    np.testing.assert_allclose(u, uniform(v, p, method, v.h), rtol=1.0e-12)
    if width == WIDTH:
        np.testing.assert_allclose(d, depth(v, p, method), rtol=1.0e-12)
    return u, d


def calibrate(data):
    def mann(v):
        return np.median(v.h ** (2.0 / 3.0) * np.sqrt(v.s) / v.u)

    a, b = data["reference"], data["fit"]
    assert max(a.group) == 2 and max(b.group) == 11 and len(a) == 8 and len(b) == 43
    p = {
        "manning": 0.035,
        "reference_n": mann(a),
        "reference_c": np.median(a.u / np.sqrt(a.s * a.h)),
        "fitted_n": mann(b),
        "reference_sigma": np.median(a.bed),
    }

    def error(theta):
        return vector(b, p | {"bed_fitted": theta}, "bed_fitted") - b.u

    solution = least_squares(
        error, [5.0, 1.0], bounds=BOUNDS, ftol=1.0e-13, gtol=1.0e-13, xtol=1.0e-13
    )
    assert solution.success
    p["bed_fitted"] = solution.x.tolist()
    for k in DRAG:

        def objective(c, k=k):
            return np.mean((vector(b, p | {k: c}, k) - b.u) ** 2)

        result = minimize_scalar(objective, bounds=(0.0, 10.0), method="bounded")
        assert result.success
        p[k] = min([0.0, result.x, 10.0], key=objective)
    return p


def validate(p, lab):
    # No measured response enters the synthetic sweep. For each setup,
    # sweep from 0.5 mm to 2 m over its finite geometric parameters.
    v = replace(lab.grade(), h=None, u=None, q=None, r=None, us=None, u_us=None)
    out = {}
    for k in METHODS:
        q = np.array([h * vector(v, p, k, h) for h in np.geomspace(0.0005, 2.0, 128)])
        assert np.isfinite(q).all() and np.all(q > 0) and np.min(np.diff(q, axis=0)) > 0
        rel = []
        for flow in q[::12]:
            h = depth(v, p, k, flow)
            rel.append(np.max(abs(h * vector(v, p, k, h) / flow - 1)))
        assert max(rel) < 1.0e-6
        out[k] = {
            "min_capacity_increment": np.min(np.diff(q, axis=0)),
            "worst_round_trip": max(rel),
            "n": q.size,
        }
    return out


if __name__ == "__main__":
    d = rows()
    train = subsets(d)
    p = calibrate(train)
    print(p)
    save("calibration", p)
    for k in CONTROLS:
        actual(train["fit"], p, k)
    save("invariants", validate(p, d["lab"]))
