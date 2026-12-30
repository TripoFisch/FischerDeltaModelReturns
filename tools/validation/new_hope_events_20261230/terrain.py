"""Resolve a missing strip with the public survey. No edits to regional data."""

import json
import numpy as np
import rasterio
from rasterio.features import rasterize
from scipy import ndimage
from imagery import KX, KY
from imagery import HERE, IDS, BLOCK, CORNERS, digest, REGION
from elevation import BBOX, path
from path import site, bed
from recession import times, states, level, tile

water_path = REGION / "display_water.json"
geo = json.loads(water_path.read_bytes())
# The vector file marks today's permanent water. It cannot locate a 1986 channel precisely.
with rasterio.open(path) as src:
    assert src.crs.to_epsg() == 4326 and np.allclose(src.bounds, BBOX)
    z = src.read(1, masked=True).filled(np.nan).astype(float)
    assert np.all(np.isfinite(z))
    row, col = np.indices(z.shape)
    x, y = src.transform * (col + 0.5, row + 0.5)
    water = rasterize(
        [f["geometry"] for f in geo["geojson"]["features"]],
        out_shape=src.shape,
        transform=src.transform,
    ).astype(bool)
    jj, ii = rasterio.transform.rowcol(src.transform, CORNERS[:, 0], CORNERS[:, 1])
    sr, sc = src.index(*site)
    pixel_area = src.res[0] * KX * src.res[1] * KY

station_data = json.loads((HERE / "stations.json").read_bytes())
geom = json.loads((HERE / "path.json").read_bytes())
assert digest(path) == json.loads((HERE / "elevation.json").read_bytes())["sha256"]
q = int(np.flatnonzero(IDS == geom["nearest_site_cell"])[0])
tr = (jj[q], ii[q])
distance = np.hypot((x - site[0]) * KX, (y - site[1]) * KY)
wc = np.unravel_index(np.argmin(np.where(water, distance, np.inf)), z.shape)
# Compare current surface between the nearest mapped water and active ground.
# Report both straight profile extremes and the least saddle over a local strip.
r, c = np.rint(np.linspace(wc, tr, 300)).astype(int).T
transect = z[r, c]
# Retain the surveyed cell closest to the historical record even if the point
# falls on mapped water. Exclude other mapped water from the search.
interior = ~water
domain = (distance <= geom["ground_centre_distance_m"] + BLOCK.dx) & interior
domain[sr, sc] = True


def flood(seed, mask):
    init = np.zeros_like(mask)
    init[seed] = True
    assert mask[seed]
    return ndimage.binary_propagation(init, mask=mask)


def saddle(start, end, domain, values):
    """Minimum connected level for a four-neighbour path across land."""
    if not domain[start] or not domain[end] or not flood(start, domain)[end]:
        return None
    heights = np.unique(values[domain])
    lo, hi = -1, len(heights) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        subset = domain & (values <= heights[mid])
        if subset[start] and subset[end] and flood(start, subset)[end]:
            hi = mid
        else:
            lo = mid
    return float(heights[hi])


def at_stage(h):
    # Use the largest connected group by model cell centres, without
    # considering the observed wet/dry labels. Ignore diagonal corner contacts.
    low = (z < h) & interior
    label, _ = ndimage.label(low)
    counts = np.bincount(label[jj, ii])
    dominant = int(np.argmax(counts[1:]) + 1) if len(counts) > 1 else None
    if dominant is None:
        return np.zeros_like(low), 0
    return label == dominant, int(np.count_nonzero(counts[1:]))


i = np.floor((x - BLOCK.lon0) * KX / BLOCK.dx).astype(int)
j = np.floor((y - BLOCK.lat0) * KY / BLOCK.dx).astype(int)
assert i.min() >= 0 and i.max() < BLOCK.nx and j.min() >= 0 and j.max() < BLOCK.ny
index = i + j * BLOCK.nx
active = np.isin(index, IDS)


def total(weight):
    return np.bincount(index.ravel(), weight.ravel(), minlength=len(BLOCK.bed))[IDS]


denominator = total(np.ones(z.shape))
mean = total(z) / denominator
inside = active & interior


def main():
    control = dict(
        survey_sha256=digest(path),
        water_sha256=digest(water_path),
        slip_point_on_current_water=bool(water[sr, sc]),
        point_today_m=float(z[sr, sc]),
        water_distance_m=float(distance[wc]),
        nearest_water=[float(x[wc]), float(y[wc])],
        ground_centre_today_m=float(z[tr]),
        direct_line_peak_m=float(transect.max()),
        direct_line_peak_distance_m=float(distance[r, c][transect.argmax()]),
        threshold_from_historical_point_m=saddle((sr, sc), tr, domain, z),
        mapped_interior_km2=float(inside.sum() * pixel_area / 1e6),
        distance_to_intact_bank_m=geom["nearest_bank_distance_m"],
        bed_difference_median_m=float(np.median(mean - bed)),
        bed_abs_difference_median_m=float(np.median(np.abs(mean - bed))),
        days={},
    )

    # A local opening could cross the intact ridge, so compute a geometric
    # distance to the low land connected to the model from the interior side.
    # This is not a breach width or excavation recommendation.
    for key in (
        "recorded_peak_adjusted",
        "breach_day_high_adjusted",
        "breach_day_low_adjusted",
    ):
        h = geom["stage_reference"][key]["level_m"]
        low = (z < h) & interior
        if low[tr]:
            conn = flood(tr, low)
            control[key] = dict(
                reference_m=h,
                nearest_low_ground_m=float(distance[conn].min()),
                connected_centres=int(conn[jj, ii].sum()),
            )
        else:
            control[key] = None

    for day in ("1986-03-21", "1986-04-22"):
        actual = states[day][0]
        assert np.all(actual >= 0)
        h = level(bed, actual)
        group, number = at_stage(h)
        predicted = 2 * total(group) > denominator
        # Whole-scene estimates are descriptive only. The checkerboard checks
        # below fit a height on one half and score solely on the other half.
        row = dict(
            inferred_m=h,
            groups_with_centres=number,
            wet_cells=int(predicted.sum()),
            missed_water=int(((actual == 1) & ~predicted).sum()),
            false_water=int(((actual == 0) & predicted).sum()),
            total_grounded_m3=float(np.maximum(h - z[inside], 0).sum() * pixel_area),
            dominant_connected_m3=float((h - z[inside & group]).sum() * pixel_area),
            folds=[],
        )
        for train in (0, 1):
            use = tile == train
            hl = level(bed[use], actual[use])
            large, _ = at_stage(hl)
            fine = 2 * total((z < hl) & interior) > denominator
            connected = 2 * total(large) > denominator
            errors = {
                label: int(np.count_nonzero(estimate[~use] != actual[~use]))
                for label, estimate in (
                    ("coarse", bed < hl),
                    ("fine", fine),
                    ("connected", connected),
                )
            }
            row["folds"].append(dict(train=train, errors=errors))
        control["days"][day] = row

    a, b = control["days"].values()
    elapsed = (times["1986-04-22"] - times["1986-03-21"]).total_seconds()
    for name in ("total_grounded_m3", "dominant_connected_m3"):
        control[name + "_loss_m3_s"] = (a[name] - b[name]) / elapsed

    (HERE / "terrain.json").write_text(
        json.dumps(control, indent=2, allow_nan=False) + "\n"
    )
    print(json.dumps(control, indent=2))


if __name__ == "__main__":
    main()
