"""Hourly velocity envelopes without changing either scalar moment of an inlet."""

import argparse
from pathlib import Path

import numpy as np
from face import Candidate, controls, div
from graph import WetGraph
from native import require, utc

from audit import save


def branch_range(v, side):
    a, b = v * side
    if a <= 0 and b <= 0:
        return None
    start = 0.0 if a >= 0 else a / (a - b)
    end = 1.0 if b >= 0 else a / (a - b)
    return start, end


def peak(v, t):
    p = np.polynomial.polynomial
    s = p.polyadd(p.polymul(v, v), p.polymul(t, t))
    roots = p.polyroots(p.polyder(s))
    at = np.r_[0.0, 1.0, roots.real[(abs(roots.imag) < 1e-9) & (roots.real > 0) & (roots.real < 1)]]
    return float(np.sqrt(max(0.0, p.polyval(at, s).max())))


def taper(h, v, t, side, scale, cap):
    """Move excess velocity toward the interior with a degree-two zero-moment shape."""
    section = branch_range(v, side)
    if section is None:
        return None
    lo, hi = section

    def local(x):
        return np.array([x[0] + (x[1] - x[0]) * lo, (hi - lo) * (x[1] - x[0])])

    u, a, b = local(v), local(h), local(t)
    if peak(u * scale, b) <= cap:
        return None
    p = np.polynomial.polynomial
    y, w = np.polynomial.legendre.leggauss(6)
    s = 0.5 * (y + 1.0)
    wet = 0.5 * (hi - lo) * w * p.polyval(s, a)
    base = scale * p.polyval(s, u)
    # Orthogonality uses the signed branch's water volume as weight.
    weight = wet * abs(base)
    moments = [weight @ (s**k) for k in range(4)]
    m, n, r, d = moments
    poly = np.r_[np.linalg.solve([[m, n], [n, r]], [-r, -d]), 1.0]
    theta = 0.0
    for q in (0.0, 1.0):
        needed = abs(p.polyval(q, u) * scale)
        ell = np.sqrt(max(0.0, cap**2 - p.polyval(q, b) ** 2))
        if needed > ell:
            require(p.polyval(q, poly) > 0, "nonpositive taper at end")
            theta = max(theta, (1 - ell / needed) / p.polyval(q, poly))
    shape = -theta * poly
    shape[0] += 1.0
    modified = p.polymul(u * scale, shape)
    new = p.polyval(s, modified)
    residual = wet * (new - base)
    m0, m1 = float(residual.sum()), float(residual @ s)
    require(abs(m0) < 1.0e-10 and abs(m1) < 1.0e-10, "moment loss")
    active = peak(modified, b)
    displacement = peak(p.polysub(modified, u), np.zeros(2))
    positive = min(p.polyval(0, shape), p.polyval(1, shape))
    return {
        "start": float(lo),
        "end": float(hi),
        "shape": shape.tolist(),
        "maximum_m_s": active,
        "previous_m_s": peak(scale * u, b),
        "moment_error_m2_s": max(abs(m0), abs(m1)),
        "energy_change": float(wet @ (new**2 - base**2)),
        "maximum_edit_m_s": displacement,
        "minimum_factor": float(positive),
        "valid": bool(positive > 0 and active <= cap + 1.0e-10),
    }


def install(g):
    c = g.case
    p, n, *_ = controls(c)
    old = g.inflow
    ceiling = g.cap * (1.0 - 2e-7)
    allowed = np.sqrt(np.maximum(ceiling[:, None, None] ** 2 - c.tangent**2, 0.0))
    maxes = []
    for sign in (1.0, -1.0):
        vel = c.normal * sign
        rates = np.where(vel > 0, div(allowed, vel), np.inf)
        limit = np.empty_like(p)
        for i in range(len(c.labels)):
            limit[:, i] = rates[:, c.ids == i].min((1, 2))
        maxes.append(limit)
    du, dv = old.up.copy(), old.down.copy()
    deficit = np.minimum(
        0.0,
        np.minimum(
            np.where(p > 0, p, 1.0) * (maxes[0] - du), np.where(n > 0, n, 1.0) * (maxes[1] - dv)
        ),
    )
    need = deficit < 0
    possible = need & (p * du + deficit > 0) & (n * dv + deficit > 0)
    du[possible] += deficit[possible] / p[possible]
    dv[possible] += deficit[possible] / n[possible]
    require(np.max(abs(p * du - n * dv - c.target)) < 1.0e-8, "net shape")
    g.inflow = Candidate("hourly", du, dv, old.add, old.rejected)
    before = g.inflow.endpoints(c)
    peak0 = np.hypot(before, c.tangent)
    edits = []
    for i, j in np.argwhere(peak0.max(2) > ceiling[:, None]):
        k = int(c.ids[j])
        for side, scale in ((1, du[i, k]), (-1, dv[i, k])):
            result = taper(c.depth[i, j], c.normal[i, j], c.tangent[i, j], side, scale, ceiling[i])
            if result is not None:
                result.update(
                    hour=int(i),
                    utc=utc(c.clock[i]),
                    face=int(j),
                    channel=c.labels[k],
                    sign=side,
                    cap_m_s=float(g.cap[i]),
                    length_m=float(c.length[j]),
                )
                edits.append(result)
    return {
        "hours_clipped": int(need.any(1).sum()),
        "channels_clipped": int(need.sum()),
        "paired_reduction": int(possible.sum()),
        "impossible_by_reduction": int((need & ~possible).sum()),
        "tapers": edits,
        "failed": sum(not a["valid"] for a in edits),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    save(a.output, install(WetGraph(a.source)))
