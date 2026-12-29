"""Geometry-only resistance trials for the solver input created by network.read.

The bend and constriction closures adapt the hypotheses in fdmr-math's
layered.rs to a cross section. The coefficients are unvalidated here. Existing
Manning values could already include some or all of the same losses.

Use fresh sections per arm. Discard the altered network after the water solve.
The effective perimeter encodes conveyance only. It is unsuitable as a
surveyed perimeter or a physical bed area in any downstream calculation.
"""

import math

import numpy as np
from scipy.ndimage import gaussian_filter1d

G = 9.81


def area_at(section, levels):
    """Integrate linear widths exactly, extending vertical walls above the top."""
    z, width = (np.asarray(v, dtype=float) for v in section[:2])
    area = np.r_[0.0, np.cumsum(np.diff(z) * 0.5 * (width[1:] + width[:-1]))]
    levels = np.maximum(np.asarray(levels, dtype=float), z[0])
    i = np.searchsorted(z, levels, side="right") - 1
    return area[i] + 0.5 * (levels - z[i]) * (width[i] + np.interp(levels, z, width))


def friction_table(section, n, density):
    """At each original level add a sink 0.5 C' u |u|, preserving area exactly.

    The native table linearly interpolates the *effective perimeter*, so
    the closure between levels is approximate. No change to bank widths.
    """
    z, width, perimeter = section
    p = np.asarray(perimeter, dtype=float)
    c = np.asarray(density, dtype=float)
    area = area_at(section, z)
    if c.shape != p.shape or np.any(c < 0) or not np.isfinite(c).all() or n <= 0:
        raise ValueError("invalid form-loss density or roughness")
    active = (area > 0) & (c > 0)
    if np.any(p[active] <= 0):
        raise ValueError("no wetted perimeter at a wet knot")
    result = p.copy()
    result[active] = (
        p[active] ** (4 / 3) + c[active] * area[active] ** (4 / 3) / (2 * G * n**2)
    ) ** 0.75
    if not np.isfinite(result).all() or np.any(result < p - 1e-10):
        raise ValueError("invalid effective perimeter")
    return z, width, result.tolist()


def bend_density(line, width, length, sections):
    """Smooth heading as in bay_channel_shapes_20261228/survey.curve.

    Preserve the integral of mapped drag in native distance. Each quadrature
    point represents its nearest interval, half intervals at channel ends.
    The physical smoothing length stays fixed under hydraulic mesh refinement.
    No turn from a different branch is imposed at either junction.
    """
    import shapely

    s = np.linspace(0, line.length, 1 + max(40, int(line.length / 5)))
    x, y = shapely.get_coordinates(line.interpolate(s)).T
    theta = np.unwrap(np.arctan2(np.diff(y), np.diff(x)))
    sigma = min(line.length / 6, max(20, 0.35 * width))
    smooth = gaussian_filter1d(theta, sigma / s[1], mode="nearest")
    k = abs(np.gradient(smooth, s[1]))
    k[k < 1e-12] = 0
    count = len(sections)
    grid = np.linspace(0, line.length, count)
    edges = np.r_[0, 0.5 * (grid[:-1] + grid[1:]), line.length]
    densities = []
    for j, (_, widths, _) in enumerate(sections):
        a, b = edges[j : j + 2]
        overlap = np.maximum(0.0, np.minimum(b, s[1:]) - np.maximum(a, s[:-1]))
        w = np.maximum(10.0, np.asarray(widths, dtype=float))
        tight = np.minimum(k[:, None] * w[None, :], 2.0)
        integral = (overlap * k) @ (1.2 + 1.6 * tight)
        densities.append(integral * line.length / (length * (b - a)))
    return densities, {"absolute_turn_rad": float(k.sum() * s[1]), "smoothing_m": sigma}


def constriction_density(sections, length):
    """Use common-stage areas on every consecutive pair, symmetric in direction.

    The original DWR spacing is the distance for the area-change term.
    Internal knots receive equal weights from the two adjacent transitions.
    """
    dx = length / (len(sections) - 1)
    densities = []
    for i, sec in enumerate(sections):
        z, w, _ = sec
        area = area_at(sec, z)
        adjacent = []
        for j in (i - 1, i + 1):
            if 0 <= j < len(sections):
                other = sections[j]
                width = np.maximum(10, 0.5 * (w + np.interp(z, other[0], other[1])))
                b = area_at(other, z)
                small, large = np.minimum(area, b), np.maximum(area, b)
                fraction = np.where(
                    small > 1.0, 1 - small / np.maximum(1.0, large), 0.0
                )
                sharpness = np.minimum(fraction * width / dx, 1.5)
                adjacent.append(0.75 * fraction * sharpness / dx)
        densities.append(np.mean(adjacent, axis=0))
    return densities, {"spacing_m": dx}


def apply(net, h, arm, ids=(309, 310)):
    """Modify only the selected channels and return an auditable receipt.

    h is the original run and serves only to verify channel alignment.
    No measured flow, stage, quality or future record determines resistance.
    """
    from flow_truth import channels

    if arm not in ("path", "bend", "constriction") or len(set(ids)) != len(ids):
        raise ValueError("expected one registered mechanism and distinct channel IDs")
    if len(h.initial[1]) != len(net.channels):
        raise ValueError("channel start does not match network")
    reach = channels()
    result = {}
    for ch in ids:
        k = net.channel_ids.index(ch)
        up, down, length, n, sections = net.channels[k]
        mid = net.midpoints[k]
        spec, line = reach[ch]
        if (net.node_ids[up], net.node_ids[down]) != (spec["up"], spec["down"]):
            raise ValueError("unexpected channel orientation")
        if abs(length - spec["end_m"]) >= 0.01 or min(length, n, line.length) <= 0:
            raise ValueError("unexpected channel length or roughness")
        if len(mid) != len(sections) - 1 or not mid:
            raise ValueError("expected HYDRO virtual midpoints")
        log = result[str(ch)] = {
            "arm": arm,
            "native_m": length,
            "mapped_m": float(line.length),
            "n": n,
        }
        if arm == "path":
            # Match n² L on the mapped path while leaving storage and inertia alone.
            log["effective_n"] = n * math.sqrt(line.length / length)
            net.channels[k] = (up, down, length, log["effective_n"], sections)
            continue
        ordered = [None] * (2 * len(mid) + 1)
        ordered[::2] = sections
        ordered[1::2] = mid
        if arm == "bend":
            density, info = bend_density(line, float(spec["width_m"]), length, ordered)
        else:
            density, info = constriction_density(ordered, length)
        changed = [
            friction_table(s, n, c) for s, c in zip(ordered, density, strict=True)
        ]
        log.update(info)
        log["peak_per_m"] = float(max(max(c) for c in density))
        log["knots"] = len(ordered)
        net.channels[k] = (up, down, length, n, changed[::2])
        net.midpoints[k] = changed[1::2]
    return result
