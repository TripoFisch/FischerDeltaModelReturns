"""Inspect local raster sections for bank exposure, divided beds or shared corridors."""

from collections import defaultdict
from math import acos, degrees, hypot
from zipfile import ZipFile

import numpy as np
from rasterio.io import MemoryFile
from shapely.geometry import LineString, Point
from shapely.strtree import STRtree

from siting_map import require

HALF = 300
SITES = ("MDM", "VCU", "GLC", "OBI")
PLANES = (0.0, 0.5, 1.0)


def tangent(path, s):
    """Symmetric where possible. At endpoints take up to 20 m inside the path."""
    a, b = path.interpolate(max(s - 20, 0)), path.interpolate(min(path.length, s + 20))
    n = hypot(a.x - b.x, a.y - b.y)
    require(n > 0.1, "Degenerate path")
    return np.array([b.x - a.x, b.y - a.y]) / n


def boundaries(x, v, cell, base):
    """Intersect the raster grid with a transect, retaining exact distances."""
    if abs(v) < 1e-10:
        return []
    a, b = sorted(((x - HALF * v - base) / cell, (x + HALF * v - base) / cell))
    return [
        (k * cell + base - x) / v for k in range(int(np.floor(a)) + 1, int(np.ceil(b)))
    ]


class Bed:
    def __init__(self, path, member, res):
        with ZipFile(path) as zf, MemoryFile(zf.read(member)) as tif, tif.open() as src:
            require(
                src.crs.to_epsg() == 26910 and src.res == (res, res),
                "Check bed projection and units",
            )
            require(
                src.transform.b == src.transform.d == 0 and src.transform.e < 0,
                "Rotated grid",
            )
            self.z = src.read(1)
            self.z[self.z == src.nodata] = np.nan
            self.base = np.array([src.bounds.left, src.bounds.top])
            self.step = np.array([res, -res])

    def sample(self, xy):
        indices = np.floor((xy - self.base) / self.step).astype(int)
        cols, rows = indices.T
        z = np.full(len(indices), np.nan)
        ok = (
            (rows >= 0)
            & (rows < self.z.shape[0])
            & (cols >= 0)
            & (cols < self.z.shape[1])
        )
        z[ok] = self.z[rows[ok], cols[ok]]
        return z

    def cut(self, p, normal):
        # Each interval midpoint selects one native terrain cell. No interpolation.
        borders = [-HALF, HALF]
        for args in zip(p, normal, self.step, self.base, strict=True):
            borders.extend(boundaries(*args))
        bounds = np.unique(np.round(borders, 6))
        positions = (bounds[1:] + bounds[:-1]) / 2
        z = self.sample(p[None, :] + positions[:, None] * normal[None, :])
        return bounds, z


def intervals(mask):
    changes = np.flatnonzero(np.diff(np.r_[False, mask, False]))
    return list(zip(changes[::2], changes[1::2], strict=True))


def connected(bounds, z, plane):
    """Find the full wet interval containing the assigned path, if present."""
    for a, b in intervals(z < plane):
        if bounds[a] <= 0 < bounds[b]:
            closed = (
                a > 0 and b < len(z) and np.isfinite(z[a - 1]) and np.isfinite(z[b])
            )
            return bounds[a], bounds[b], bool(closed)
    return None


def divider_candidates(bounds, z, plane):
    """Internal high strips touching two sufficiently wide low areas, possibly dry fields."""
    lo, hi = np.maximum(bounds[:-1], -150.0), np.minimum(bounds[1:], 150.0)
    core = hi > lo
    wet = intervals(core & (z < plane))
    up = {b: hi[b - 1] - lo[a] for a, b in wet}
    down = {a: hi[b - 1] - lo[a] for a, b in wet}
    for a, b in intervals(core & (z >= plane)):
        center = (lo[a] + hi[b - 1]) / 2
        if b - a >= 2 and min(up.get(a, 0), down.get(b, 0)) >= 12:
            yield center, hi[b - 1] - lo[a], up[a], down[b]


def divider(bounds, z, plane, width):
    """Nearest apparent divider. Declaring no strip requires complete central data."""
    candidates = [
        d for d in divider_candidates(bounds, z, plane) if abs(d[0]) <= width / 2
    ]
    if candidates:
        return True, min(candidates, key=lambda d: abs(d[0]))
    if np.isfinite(z[(bounds[1:] > -150) & (bounds[:-1] < 150)]).all():
        return False, None
    return None, None


def water_test(water, p, normal, bounds, z, original):
    """Reject low fields using two alternate map tests. No adjustment of forecast EC."""

    def banks(strip):
        at, width, right, left = strip
        a, b = at - width / 2, at + width / 2
        return [(a - right, a), (b, b + left)]

    def check(strip):
        for a, b in banks(strip):
            if not water.covers(Point(p + normal * ((a + b) * 0.5))):
                return False
        return True

    def longest(a, b):
        segment = LineString([p + normal * a, p + normal * b]).intersection(water)
        return max(
            (g.length for g in getattr(segment, "geoms", [segment])), default=0.0
        )

    accepted = []
    for strip in divider_candidates(bounds, z, 0.5):
        smaller = min(longest(a, b) for a, b in banks(strip))
        if smaller >= 12.0:
            accepted.append((-smaller, abs(strip[0]), strip))
    midpoint = original if original and check(original) else None
    best = min(accepted)[2] if accepted else None
    return midpoint, best


class Sections:
    def __init__(self, net):
        self.net = net
        self.ids = list(net.lines)
        self.tree = STRtree(list(net.lines.values()))

    def crossings(self, j, p, axis, normal):
        # Count a channel at most once per lateral section.
        cut = LineString([p - HALF * normal, p + HALF * normal])
        for ix in self.tree.query(cut, predicate="intersects"):
            k = self.ids[ix]
            if j == k:
                continue
            path = self.net.lines[k]
            cross = path.intersection(cut)
            hits = [q for q in getattr(cross, "geoms", [cross]) if isinstance(q, Point)]
            if not hits:
                continue
            q = min(hits, key=Point(p).distance)
            dot = float(axis @ tangent(path, path.project(q)))
            if degrees(acos(min(abs(dot), 1.0))) <= 30:
                yield k, float(normal @ (np.array(q.coords[0]) - p)), int(np.sign(dot))

    def survey(self, bed, j, point):
        line = self.net.lines[j]
        center = line.project(point)
        width = self.net.elem[j]["width_m"]
        for step in range(-250, 251, 50):
            s = center + step
            if not 0 <= s <= line.length:
                continue
            p = np.array(line.interpolate(s).coords[0])
            axis = tangent(line, s)
            normal = np.array([-axis[1], axis[0]])
            bounds, z = bed.cut(p, normal)
            offset = float(normal @ (np.array(point.coords[0]) - p))
            cross = list(self.crossings(j, p, axis, normal))
            for level in PLANES:
                high, details = divider(bounds, z, level, width)
                seg = connected(bounds, z, level)
                shared = {}
                span = margin = None
                if seg:
                    left, right, closed = seg
                    if closed:
                        span = right - left
                        if abs(float(axis @ (np.array(point.coords[0]) - p))) < 1:
                            margin = min(offset - left, right - offset)
                    for other, at, sign in cross:
                        if left <= at < right:
                            shared[other] = (abs(at), sign)
                yield {
                    "step": step,
                    "plane": level,
                    "high": high,
                    "details": details,
                    "support": bool(
                        np.isfinite(z[np.searchsorted(bounds, 0, side="right") - 1])
                    ),
                    "wet": seg is not None,
                    "span": span,
                    "margin": margin,
                    "shared": shared,
                    "center_offset": offset,
                }


def rounded(value):
    return round(float(value), 2) if value is not None and np.isfinite(value) else None


def summarize(net, bed, locs, res):
    sites = Sections(net)
    records = []
    for (site, source), (point, j) in locs.items():
        if source != "overlay" and site not in SITES and source != "ccwd-intake":
            continue
        marker = rounded(bed.sample(np.array(point.coords))[0])
        rows = list(sites.survey(bed, j, point))
        for level in PLANES:
            sample = [r for r in rows if r["plane"] == level]
            mid = next(r for r in sample if r["step"] == 0)
            partners = defaultdict(list)
            for row in sample:
                for other, (d, sign) in row["shared"].items():
                    partners[other].append((d, sign, row["span"]))
            k = min(partners, key=lambda k: (-len(partners[k]), k), default=None)
            joint = partners.get(k, [])
            span = [m for _, _, m in joint if m is not None]
            widths = net.elem[j]["width_m"] + net.elem[k]["width_m"] if k else None
            high = [r["details"] for r in sample if r["high"]]
            nearest = mid["details"] or [None] * 4
            records.append(
                {
                    "site": site,
                    "source": source,
                    "channel": j,
                    "grid_m": res,
                    "plane_navd88_m": level,
                    "marker_elevation_m": marker,
                    "marker_left_m": rounded(mid["center_offset"]),
                    "axis_wet_span_m": rounded(mid["span"]),
                    "marker_in_axis_span_margin_m": rounded(mid["margin"]),
                    "sections": len(sample),
                    "axis_valid": sum(r["support"] for r in sample),
                    "axis_wet": sum(r["wet"] for r in sample),
                    "shared_with": k,
                    "shared": len(joint),
                    "opposite_axis": sum(d < 0 for _, d, _ in joint),
                    "median_separation_m": rounded(np.median([d for d, _, _ in joint]))
                    if joint
                    else None,
                    "combined_model_width_m": rounded(widths),
                    "closed_shared": len(span),
                    "median_closed_shared_width_m": rounded(np.median(span))
                    if span
                    else None,
                    "strip_tests": sum(r["high"] is not None for r in sample),
                    "strip_seen": len(high),
                    "median_strip_m": rounded(np.median([h[1] for h in high]))
                    if high
                    else None,
                    "local_strip_left_m": rounded(nearest[0]),
                    "local_strip_width_m": rounded(nearest[1]),
                    "local_lane_right_m": rounded(nearest[2]),
                    "local_lane_left_m": rounded(nearest[3]),
                }
            )
    return records


def lane_levels(network, bed, channels, stage, res):
    """Conditional height screen for fixed terrain strips. Include both alternative methods."""
    rows = []
    for j in channels:
        path = network.lines[j]
        heights = stage[:, network.slots[j]]
        require(
            len(heights) == 24 and np.isfinite(heights).all(),
            "Unexpected level support",
        )
        water = network.water.intersection(path.buffer(200))
        for s in range(50, int(path.length - 50) + 1, 50):
            p = np.array(path.interpolate(s).coords[0])
            axis = tangent(path, s)
            normal = np.array([-axis[1], axis[0]])
            bounds, z = bed.cut(p, normal)
            present, des = divider(bounds, z, 0.5, network.elem[j]["width_m"])
            midpoint, best = water_test(water, p, normal, bounds, z, des)
            record = {
                "channel": j,
                "grid_m": res,
                "from_start_m": s,
                "complete": int(
                    np.isfinite(z[(bounds[1:] > -150) & (bounds[:-1] < 150)]).all()
                ),
                "min_level_m": rounded(heights.min()),
                "max_level_m": rounded(heights.max()),
                "raw_tested": int(present is not None),
                "raw_midpoint_ok": int(midpoint is not None),
            }
            for key, section in (("raw", des), ("mapped", best)):
                center, width, right, left = section or (None,) * 4
                crest = None
                if section:
                    a, b = center - width * 0.5, center + width * 0.5
                    ridge = z[(bounds[:-1] >= a - 1e-5) & (bounds[1:] <= b + 1e-5)]
                    require(
                        len(ridge) >= 2
                        and np.isfinite(ridge).all()
                        and np.min(ridge) >= 0.5,
                        "Incomplete divider",
                    )
                    crest = ridge.max()
                record.update(
                    {
                        key + "_left_of_axis_m": rounded(center),
                        key + "_strip_m": rounded(width),
                        key + "_crest_m": rounded(crest),
                        key + "_right_low_m": rounded(right),
                        key + "_left_low_m": rounded(left),
                    }
                )
                for tag, dh in (
                    ("minus25", -0.25),
                    ("unshifted", 0.0),
                    ("plus25", 0.25),
                ):
                    record[key + "_" + tag] = (
                        int((heights + dh > crest).sum()) if section else None
                    )
            rows.append(record)
    return rows


def lane_summary(records):
    out = []
    for res, j in sorted({(r["grid_m"], r["channel"]) for r in records}):
        rows = [r for r in records if (r["grid_m"], r["channel"]) == (res, j)]
        for mode in ("raw", "midpoints", "mapped"):
            prefix = "mapped_" if mode == "mapped" else "raw_"
            sample = [
                r
                for r in rows
                if r[prefix + "crest_m"] is not None
                and (mode != "midpoints" or r["raw_midpoint_ok"])
            ]
            row = {
                "grid_m": res,
                "channel": j,
                "method": mode,
                "sections": len(rows),
                "full_core": sum(r["complete"] for r in rows),
                "found": len(sample),
                "found_partial": sum(not r["complete"] for r in sample),
                "median_crest_m": rounded(
                    np.median([r[prefix + "crest_m"] for r in sample])
                )
                if sample
                else None,
                "median_strip_m": rounded(
                    np.median([r[prefix + "strip_m"] for r in sample])
                )
                if sample
                else None,
                "section_hours": len(sample) * 24,
            }
            for label in ("minus25", "unshifted", "plus25"):
                row[label] = sum(r[prefix + label] for r in sample) if sample else None
            out.append(row)
    return out
