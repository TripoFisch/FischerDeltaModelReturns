"""Exploratory terrain storage check. This does not run or change hydraulics."""

import numpy as np
from scipy.ndimage import label
from shapely import distance, points, union_all

from siting_bed import PLANES, connected, rounded, tangent
from siting_fields import fields
from siting_map import require

GROUPS = (
    (144,),
    (145,),
    (144, 145),
    (144, 145, 146),
    (143, 144, 145, 146, 147, 148, 258),
    (258,),
    (106,),
    (213,),
    (90,),
    (229,),
    (229, 230),
)
SCENARIOS = ((150, 0.0), (250, -0.25), (250, 0.0), (250, 0.25), (400, 0.0))


def footprint(network, bed, ids):
    """Return cropped elevation, distance to group and nearest-path membership."""
    require(bed.step.tolist() == [10, -10], "Volume check uses the Delta 10 m grid")
    group = union_all([network.lines[j] for j in ids])
    west, south, east, north = group.bounds
    xs = np.arange(west - 420, east + 420, 10)
    ys = np.arange(south - 420, north + 420, 10)

    def centers(axis, i):
        return bed.base[i] + (np.floor((axis - bed.base[i]) / 10) + 0.5) * 10

    xy = np.stack(np.meshgrid(centers(xs, 0), centers(ys, 1)), axis=-1)
    p = points(xy)
    d = distance(group, p)
    z = bed.sample(xy.reshape(-1, 2)).reshape(d.shape)
    mask = d <= 400
    crop = p[mask]
    # All omitted paths are >800 m from the group. None could win within 400 m.
    nearest = np.zeros(d.shape, dtype=bool)
    owner = np.zeros(len(crop), dtype=int)
    minimum = np.full(len(crop), np.inf)
    for j, path in sorted(network.lines.items()):
        if path.distance(group) > 800.001:
            continue
        candidate = distance(path, crop)
        update = candidate < minimum
        owner[update] = j
        minimum[update] = candidate[update]
    require(np.all(owner > 0), "Unallocated terrain pixel")
    nearest[mask] = np.isin(owner, ids)
    return z, d, nearest


def wet_volume(z, d, nearest, radius, stage):
    # Label rook-connected components. A low polder behind a levee stays out.
    within = d <= radius
    lower = within & np.isfinite(z) & (z < stage)
    tags, n = label(lower)
    keep = np.zeros(n + 1, dtype=bool)
    keep[tags[lower & (d <= 25)]] = True
    wet = keep[tags]
    area = 100.0  # m² per 10 m pixel
    nearby = area * np.sum(stage - z[wet])
    exclusive = area * np.sum(stage - z[wet & nearest])
    return float(nearby), float(exclusive)


def compare_volume(network, bed, issued):
    data = fields(issued, "", len(network.elem), ["area", "level"])
    report = []
    for ids in GROUPS:
        slots = [network.slots[j] for j in ids]
        lengths = np.array(
            [network.elem[j]["end_m"] - network.elem[j]["start_m"] for j in ids]
        )
        area = data["area"][:, slots]
        levels = data["level"][:, slots]
        require(
            np.isfinite(levels).all() and np.isfinite(area).all() and (area > 0).all(),
            "Missing volume or level",
        )
        model = area @ lengths
        surface = np.average(levels, axis=1, weights=lengths)
        z, d, exclusive = footprint(network, bed, ids)
        for radius, offset in SCENARIOS:
            near, owned = np.asarray(
                [wet_volume(z, d, exclusive, radius, h + offset) for h in surface]
            ).T
            require((owned > 0).all() and (near >= owned).all(), "Unsupported volume")
            report.append(
                {
                    "channels": " ".join(map(str, ids)),
                    "radius_m": radius,
                    "offset_m": offset,
                    "valid_pct": rounded(100 * np.isfinite(z[d <= radius]).mean()),
                    "median_stage_m": rounded(np.median(surface)),
                    "max_between_channel_stage_m": round(
                        float(np.ptp(levels, axis=1).max()), 4
                    ),
                    "median_model_m3": round(float(np.median(model))),
                    "median_near_m3": round(float(np.median(near))),
                    "median_exclusive_m3": round(float(np.median(owned))),
                    "median_model_over_near": round(float(np.median(model / near)), 4),
                    "median_model_over_exclusive": round(
                        float(np.median(model / owned)), 4
                    ),
                    "hours_above_near": int(np.sum(model > near)),
                }
            )
    return report


def railroad(network, bed, label):
    """Repeat at 50 m steps from node 121 in both regional and local grids."""
    require(network.elem[258]["up"] == 121, "Unexpected channel direction")
    path = network.lines[258]
    out = []
    for at in range(0, int(path.length) + 1, 50):
        origin = np.array(path.interpolate(at).coords[0])
        axis = tangent(path, at)
        bounds, z = bed.cut(origin, np.array([-axis[1], axis[0]]))
        center = bed.sample(origin[None, :])[0]
        for h in PLANES:
            seg = connected(bounds, z, h)
            out.append(
                {
                    "grid": label,
                    "drawn_distance_m": at,
                    "stage_m": h,
                    "axis_elevation_m": rounded(center),
                    "axis_valid": int(np.isfinite(center)),
                    "axis_wet": int(seg is not None),
                    "closed_span_m": rounded(seg[1] - seg[0])
                    if seg and seg[2]
                    else None,
                }
            )
    return out
