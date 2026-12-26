"""Resolve interface jumps using equal wetted areas. The transport state stays fixed."""

import sys
from functools import lru_cache

import numpy as np
import rhine
from gates import read
from support import save, stats

DEPTHS = (-2.5, -5.0, -7.0)
LABELS = ("upper", "middle", "lower")


def integral(x, z, w):
    """Area below x with piecewise linear section width."""
    z, w = np.asarray(z), np.asarray(w)
    knots = np.r_[0.0, np.cumsum(0.5 * (w[:-1] + w[1:]) * np.diff(z))]
    j = np.clip(np.searchsorted(z, x, side="right") - 1, 0, len(w) - 1)
    return knots[j] + 0.5 * (w[j] + np.interp(x, z, w)) * (x - z[j])


def ramp(d, up, down, kind):
    """Positive above, negative below. Both lobes have equal integral."""
    wt = down / np.maximum(up + down, 1e-30)
    above = d >= 0
    x = np.minimum(1.0, abs(d) / np.maximum(np.where(above, up, down), 1e-30))
    f = 1 - x
    if kind == "cos":
        f = 0.5 * (1 + np.cos(np.pi * x))
    if kind == "quad":
        f = f * f
    return np.where((up > 0) & (down > 0), f * np.where(above, wt, wt - 1), 0.0)


@lru_cache(maxsize=36)
def column(p):
    c = read("profile_" + p)
    ref = read("nl_current_" + p)
    assert ref["start"] == c["first"]
    z, w = c["section"]
    a = np.asarray(c["rows"])
    levels = a[:, :4]
    salt = a[:, 4:]
    area = integral(levels, z, w)
    depths = integral(np.array(DEPTHS), z, w)
    active = np.asarray(ref["transition"]["length"])[288:] > 440.0
    wet = (np.diff(levels, axis=1) < -0.001).all(1)
    y = np.column_stack([ref["trace"][k]["observed"] for k in LABELS]).astype(float)
    m = np.column_stack([ref["trace"][k]["model"] for k in LABELS])

    def at(i, h):
        return 554 * rhine.sample_p1_profile(
            levels[i], salt[i], h, section_z=z, section_w=w
        )

    jumps = np.zeros((len(area), 2))
    for i in np.flatnonzero(wet):
        for j in (1, 2):
            h = levels[i, j]
            jumps[i, j - 1] = at(i, np.nextafter(h, -np.inf)) - at(i, h)
    return c, ref, levels, salt, area, depths, active, wet, y, m, jumps


def reconstruct(p, method):
    c, _ref, z, s, a, d, active, wet, y, m, jumps = column(p)
    mode, scale = method.split("-")
    width = float(scale) / 100
    trial = m.copy()
    count = 0
    sign = np.diff(s, axis=1)
    for j in (1, 2):
        if "lower" in mode and j == 1:
            continue
        if "upper" in mode and j == 2:
            continue
        dz = np.interp(z[:, j], *c["section"])
        above, below = a[:, j - 1] - a[:, j], a[:, j] - a[:, j + 1]
        u = np.minimum(0.5 * above, width * dz)
        b = np.minimum(0.5 * below, width * dz)
        if "asym" not in mode:
            u = b = np.minimum(u, b)
        if "fraction" in mode:
            u = b = width * np.minimum(above, below)
        use = wet & (sign[:, j - 1] > 0) & (jumps[:, j - 1] > 0)
        if "plume" in mode:
            use &= active
        if "front" in mode:
            use &= sign[:, j - 1] > 0.5
        if "haline" in mode:
            use &= sign[:, j - 1] > 1.0
        if "strong" in mode:
            use &= sign[:, j - 1] > s[:, j - 1]
        if "strat" in mode:
            use &= (sign >= 0).all(1)
        if "below" in mode:
            u = u * 0.5
        if "above" in mode:
            b = b * 0.5
        # Half an adjacent layer bounds each lobe so two interfaces cannot overlap.
        q = ramp(
            d[None, :] - a[:, j, None], u[:, None], b[:, None], mode.split(".")[-1]
        )
        delta = q * jumps[:, j - 1, None]
        trial[use] += delta[use]
        count += np.count_nonzero(delta[use])
    assert np.isfinite(trial).all() and trial.min() >= -1e-8
    return y, trial, int(count)


def run(p, mode, trace=False):
    y, m, count = reconstruct(p, mode)
    ref = column(p)[1]
    result = {
        k: v
        for k, v in ref.items()
        if k not in ("scores", "trial", "trace", "transition", "tides", "daily_maxima")
    }
    result["trial"] = mode
    result["changes"] = count
    result["scores"] = {k: stats(y[:, j], m[:, j]) for j, k in enumerate(LABELS)}
    result["scores"]["gradient"] = stats(y[:, 2] - y[:, 0], m[:, 2] - m[:, 0])
    tides = result["tides"] = []
    for a, b, i, _, top, _ in ref["tides"]:
        j = a + int(np.argmax(m[a:b, 2]))
        tides.append([a, b, i, j, top, float(m[j, 2])])
    if trace:
        result["trace"] = {
            k: {"observed": ref["trace"][k]["observed"], "model": m[:, j].tolist()}
            for j, k in enumerate(LABELS)
        }
        result["transition"] = ref["transition"]
        result["daily_maxima"] = m.reshape(-1, 144, 3).max(1)
    return result


if __name__ == "__main__":
    for p in (x for x in sys.argv[2:] if x != "trace"):
        for mode in sys.argv[1].split(","):
            save(f"nl_{mode}_{p}", run(p, mode, "trace" in sys.argv or p == "feb22nl"))
