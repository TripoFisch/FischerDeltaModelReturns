"""Reproduce 49 archived section locations and actual contiguous numerical widths."""

from types import SimpleNamespace

import numpy as np
import shapely
from acquire import ensure
from audit import save, stat
from corridor_flux import setup
from corridor_inputs import parser
from support_grid import water_segments


def sections(points):
    vec = points[:, 1] - points[:, 0]
    length = np.linalg.norm(vec, axis=1)
    tangent = vec / length[:, None]
    return SimpleNamespace(
        points=points, L=length, tangent=tangent, n=np.column_stack((tangent[:, 1], -tangent[:, 0]))
    )


def intersect(lines, g):
    index = shapely.STRtree(shapely.polygons(g.xy[g.tri]))
    return water_segments(lines, g, index)


def scope(mesh, survey, lines, raw):
    i = raw.edge
    xy = mesh.xy[raw.nodes]

    def station(w):
        anchor = np.einsum("ki,kij->kj", w, xy)
        return np.sum((anchor - survey.center[i]) * lines.tangent[i], axis=1)

    a, b = station(raw.a), station(raw.b)
    ensure(np.all(b > a), "reversed section")
    pieces = []
    tol = 1e-6
    for k in range(len(lines.L)):
        use = i == k
        intervals = []
        for left, right in sorted(zip(a[use], b[use], strict=True)):
            if not intervals or left > intervals[-1][1] + tol:
                intervals.append([left, right])
            else:
                intervals[-1][1] = max(right, intervals[-1][1])
        centre = [v for v in intervals if v[0] <= 0 <= v[1]]
        if not centre:
            pieces.append(None)
            continue
        left, right = centre[0]
        inside = use & (a >= left - tol) & (b <= right + tol)
        width = raw.L[inside].sum()
        ensure(abs(width - (right - left)) < 1e-4, "different aperture length")
        bed = mesh.bed[raw.nodes[inside]]
        h = (bed * (raw.a[inside] + raw.b[inside]) * 0.5).sum(1)
        area = raw.L[inside] @ h
        at_end = abs(left - survey.bounds[k, 0]) < tol or abs(right - survey.bounds[k, 1]) < tol
        pieces.append(
            {
                "left": float(left),
                "right": float(right),
                "width": float(width),
                "area": float(area),
                "depth": float(area / width),
                "edge": bool(at_end),
            }
        )
    return pieces


def geometry(env):
    d = env.data
    points = np.concatenate([r.sections for r in env.routes])
    centers = np.concatenate([r.center for r in env.routes])
    lines = sections(points)
    # Use distance along the straight projected section. The survey was
    # originally straight in UTM, so also check the tiny transverse shift.
    offsets = np.einsum("kni,ki->kn", points - centers[:, None], lines.tangent)
    lateral = np.abs(np.sum((points[:, 0] - centers) * lines.n, axis=1))
    ensure(np.max(lateral) < 5, "curved projection materially changes this section")
    center = points[:, 0] - offsets[:, 0, None] * lines.tangent
    survey = SimpleNamespace(center=center, bounds=offsets)
    fixed = [s for r in env.routes for s in r.survey]
    reference = scope(d.fine, survey, lines, intersect(lines, d.fine))
    model = SimpleNamespace(xy=d.mesh.xy, tri=d.mesh.tri, bed=env.published_bed)
    retained = scope(model, survey, lines, intersect(lines, model))
    endpoints = []
    accepted = []
    detail = []
    for k, (raw, small, legacy) in enumerate(zip(reference, retained, fixed, strict=True)):
        reason = []
        route = env.routes[k // 7]
        if not route.mapped:
            reason.append("disconnected_survey_route")
        observed = legacy["connected"]
        if observed["edge"]:
            reason.append("survey_extent")
        for group, value in [("source", raw), ("retained", small)]:
            if value is None:
                reason.append(group + "_dry_centre")
            elif value["edge"]:
                reason.append(group + "_extent")
        common = 0.0
        if not reason:
            x = max(raw["left"], small["left"])
            y = min(raw["right"], small["right"])
            ensure(y > x, "no common width")
            common = y - x
            endpoints.append(center[k] + np.array([x, y])[:, None] * lines.tangent[k])
            accepted.append(k)
        detail.append(
            {
                "index": k,
                "region": route.name,
                "station": k % 7,
                "lon": legacy["lon"],
                "lat": legacy["lat"],
                "observed": observed,
                "source": raw,
                "retained": small,
                "common_m": float(common),
                "excluded": reason,
            }
        )
    section = sections(np.stack(endpoints))
    return SimpleNamespace(
        accepted=np.array(accepted), section=section, rows=detail, offset=lateral
    )


def groups(geo):
    out = {}
    for k in geo.accepted:
        data = geo.rows[k]
        out.setdefault(data["region"], []).append(data)
        if k // 7 in [2, 3, 4, 5]:
            out.setdefault("transfer", []).append(data)
    return out


def geometry_report(env):
    geo = geometry(env)
    errors = {}
    for name, rows in groups(geo).items():
        metrics = {}
        for key in ["width", "area", "depth"]:
            measured = np.array([r["observed"][key] for r in rows])
            info = {}
            for kind in ["source", "retained"]:
                model = np.array([r[kind][key] for r in rows])
                info[kind] = {
                    "difference": stat(model - measured),
                    "combined_ratio": float(model.sum() / measured.sum()),
                    "absolute_percent": stat(100 * abs(model - measured) / measured),
                }
            metrics[key] = info
        errors[name] = {
            "sections": len(rows),
            "common_m": float(sum(v["common_m"] for v in rows)),
            "metrics": metrics,
        }
    return {
        "sections": len(geo.rows),
        "admissible": len(geo.accepted),
        "results": errors,
        "maximum_route_point_offset_m": float(geo.offset.max()),
        "records": geo.rows,
    }


if __name__ == "__main__":
    a = parser().parse_args()
    save(a.out, geometry_report(setup(a)))
