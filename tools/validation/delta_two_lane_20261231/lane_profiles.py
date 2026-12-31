"""Recover paired wet survey strips and construct equal-roughness area and flow shares."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from shapely.geometry import LineString, Point

from lane_budget import Support

ROOT = Path(__file__).resolve().parent
SITING = ROOT.parent / "delta_gauge_siting_20261231"
TARGETS = (258, 229, 230, 213, 106)


@dataclass
class Strip:
    at: float
    crest: float
    left: tuple
    right: tuple
    left_limits: tuple
    right_limits: tuple


def mapped_interval(water, center, normal, a, b):
    """Longest continuous mapped water in one local terrain low."""
    cut = LineString([center + a * normal, center + b * normal]).intersection(water)
    span = max(getattr(cut, "geoms", [cut]), key=lambda g: g.length)
    if span.length < 12:
        raise ValueError("No continuous mapped water")
    return tuple(
        sorted(
            float((np.array(x) - center) @ normal)
            for x in (span.coords[0], span.coords[-1])
        )
    )


def samples(edges, z, intervals):
    """Exact contribution of each traversed terrain pixel to the represented section."""
    width = sum(
        np.maximum(0.0, np.minimum(edges[1:], b) - np.maximum(edges[:-1], a))
        for a, b in intervals
    )
    active = width > 1e-6
    if not active.any() or not np.isfinite(z[active]).all():
        raise ValueError("Gap in bed support")
    return z[active], width[active]


def section(line, water, bed, j, at):
    # Use the prior blind-to-outcomes map filter unchanged.
    from siting_bed import tangent, water_test

    p = np.array(line.interpolate(at).coords[0])
    dx = tangent(line, at)
    n = np.array([-dx[1], dx[0]])
    edges, z = bed.cut(p, n)
    _, best = water_test(water, p, n, edges, z, None)
    if best is None:
        return None
    middle, width, right, left = best
    a, b = middle - width / 2, middle + width / 2
    outer = mapped_interval(water, p, n, a - right, a)
    inner = mapped_interval(water, p, n, b, b + left)
    top, _ = samples(edges, z, [(a, b)])
    if top.min() < 0.5 or len(top) < 2:
        raise ValueError(f"Incomplete crest on {j} at {at} m")
    return Strip(
        at,
        float(top.max()),
        samples(edges, z, [(middle, b), inner]),
        samples(edges, z, [outer, (a, middle)]),
        inner,
        outer,
    )


def survey(net, bed, j, datum, previous):
    """Reject missing data. Do not replace unsupported sections with nearby estimates."""
    line = net.lines[j]
    marks = range(50, int(line.length - 50) + 1, 50)
    mapped = net.water is not None and not net.water.is_empty
    fine = bed is not None and bed.step.tolist() == [2, -2]
    segments = []
    if fine and mapped:
        water = net.water.intersection(line.buffer(200))
        for at in marks:
            strip = section(line, water, bed, j, at)
            if strip is not None:
                segments.append(strip)
    supported = tuple(r.at for r in segments)
    if fine and mapped:
        expected = tuple(
            int(r["from_start_m"])
            for r in previous
            if r["grid_m"] == "2" and int(r["channel"]) == j and r["mapped_crest_m"]
        )
        if supported != expected:
            raise ValueError("Screen changed")
    proof = Support(datum, mapped, fine, len(marks), supported)
    return proof, segments


def geometry(strips, line_length, hydraulic_length):
    """Table of independent storage and flow proportions. Horizontal strips approximate
    a wide channel with common roughness and energy slope. Missing locations have no
    inferred opening area. Project the 50 m samples onto the hydraulic length.
    """
    stages = np.linspace(0.5, 2.5, 401)

    def integrate(side):
        data = [getattr(s, side) for s in strips]
        z, dx = (np.concatenate(values) for values in zip(*data, strict=True))
        depth = np.maximum(0.0, stages[:, None] - z[None, :])
        return depth @ dx, (depth ** (5 / 3)) @ dx

    left, k_left = integrate("left")
    right, k_right = integrate("right")
    if min(left.min(), k_left.min(), right.min(), k_right.min()) <= 0:
        raise ValueError("A lane has no wet profile")
    return {
        "stage": stages,
        "fraction": left / (left + right),
        "flow": k_left / (k_left + k_right),
        "crests": np.array([s.crest for s in strips]),
        "dx": 50 * hydraulic_length / line_length,
    }


def curves(table, h):
    h = np.asarray(h, dtype=float)
    knots = table["stage"]
    if not (np.isfinite(h).all() and h.min() >= knots[0] and h.max() <= knots[-1]):
        raise ValueError("Unsupported stage")
    area = np.interp(h, knots, table["fraction"])
    flow = np.interp(h, knots, table["flow"])
    opening = np.maximum(h[..., None] - table["crests"], 0.0).sum(axis=-1) * table["dx"]
    return area, flow, opening


def observer(net, bed, j, segments, proof, public):
    """Documented same-channel markers only. Never infer the bank from fit."""
    from siting_bed import tangent
    from siting_map import PROJECT

    marker = {229: ("VCU", "dwr-left-bank", "left"), 213: ("GLC", "dwr-ec", None)}.get(
        j
    )
    if marker is None:
        return {
            "channel": j,
            "marker": None,
            "side": None,
            "reason": "no verified matching bank marker",
        }
    site, kind, requested = marker
    location = next(r for r in public if r["site"] == site and r["kind"] == kind)
    point = Point(*PROJECT.transform(float(location["x"]), float(location["y"])))
    line = net.lines[j]
    s = line.project(point)
    nearest = min(segments, key=lambda z: abs(z.at - s), default=None)
    offset = None
    survey_bed = None
    mapped = proof.mapped and net.water.covers(point)
    if nearest is not None:
        d = tangent(line, nearest.at)
        offset = float(
            (
                np.array(point.coords[0])
                - np.array(line.interpolate(nearest.at).coords[0])
            )
            @ np.array([-d[1], d[0]])
        )
        survey_bed = float(bed.sample(np.array(point.coords))[0])
    reasons = []
    if proof.reason():
        reasons.append(proof.reason())
    if not requested:
        reasons.append("undocumented bank")
    if not mapped:
        reasons.append("marker outside mapped water")
    if nearest is None or abs(nearest.at - s) > 25:
        reasons.append("no supporting cross section within 25 m")
    if survey_bed is None or not np.isfinite(survey_bed) or survey_bed >= 0.5:
        reasons.append("marker depth unsupported at reference plane")
    if nearest is not None and requested:
        low, high = nearest.left_limits if requested == "left" else nearest.right_limits
        if not low < offset < high:
            reasons.append("marker outside screened lane")
    return {
        "channel": j,
        "marker": site,
        "at_m": round(s, 2),
        "nearest_section_m": nearest.at if nearest else None,
        "side": requested if not reasons else None,
        "reason": ", ".join(reasons),
    }
