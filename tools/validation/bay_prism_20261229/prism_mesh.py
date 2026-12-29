"""Connected survey patches. Map pixels support the geometry, not calibration."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import shapely
from collect_strait import LEVELS, METERS
from scipy.ndimage import label
from scipy.spatial import cKDTree
from sections import GEO, GRID, SFMSL, checksum, seabed
from shapely.geometry import LineString
from shore import PROJ, geodata
from support_strait import REGION, ROOT, dump

STORE = Path(os.environ["ST"])
OLDER = Path(os.environ["STRAIT"])
SOURCE = Path(os.environ["RESEARCH"]) / "build/strait/survey.pmtiles"
DIGEST = "170daac4e68ea17b2e9e4871c5ea83da6a18e589a5c546222fd95d7ab3464766"
PIXEL = 60
NX, NY = 910, 1500
LEFT, BOTTOM = 540000, 4135800
X_GATE = 544200
WEST = (X_GATE - LEFT) // PIXEL
X_END = LEFT + PIXEL * NX
GRID_INFO = {
    "step_m": PIXEL,
    "west_m": LEFT,
    "south_m": BOTTOM,
    "east_m": X_END,
    "north_m": BOTTOM + PIXEL * NY,
    "gate_m": X_GATE,
    "limit_m": 0.1,
    "reference_NAVD88_m": SFMSL,
    "crs": "EPSG:26910",
}
SPACING = {"parts": 600, "fine": 300, "shortcut": 600, "mapped": 600}
VALID = (*LEVELS[1:], *METERS)


def physical(row, col):
    return LEFT + (np.asarray(col) + 0.5) * PIXEL, BOTTOM + (
        np.asarray(row) + 0.5
    ) * PIXEL


def world(row, col):
    return GEO.transform(*physical(row, col))


def source_grid():
    assert checksum(SOURCE) == DIGEST
    chart = seabed.Built(SOURCE)
    wet, _ = geodata()
    shapely.prepare(wet)
    x, y = physical(np.arange(NY)[:, None], np.arange(NX)[None, :])
    x, y = np.broadcast_arrays(x, y)
    lon, lat = GEO.transform(x, y)
    gx, gy = PROJ.transform(lon, lat)
    mapped = shapely.contains_xy(wet, gx, gy)
    # Use the same tile selection and zoom as the earlier transects.
    # Mask the outer ocean west of the vertical entrance cut.
    active = (x >= X_GATE) | (lat >= 37.85)
    depth = np.full(lon.shape, np.nan)
    depth[active] = SFMSL - np.fromiter(
        (chart.at(a, b, 14) for a, b in zip(lon[active], lat[active])),
        dtype=float,
        count=int(active.sum()),
    )
    gate = (lat[:, WEST] >= 37.795) & (lat[:, WEST] < 37.845)
    east = (lat[:, -1] >= 38.0) & (lat[:, -1] <= 38.10)
    np.savez_compressed(
        STORE / "bed.npz", depth=depth, wet=mapped, gate=gate, east=east
    )
    receipts = {
        "survey": DIGEST,
        "inputs_reference": checksum(
            ROOT / "tools/validation/scorecard_20261225/second/inputs.json"
        ),
        "mapped": checksum(REGION / "display_water.json"),
        "atlas": checksum(REGION / "shoreline_esi.json"),
        "stations": checksum(OLDER / "shore.json"),
        "pixel_data": checksum(STORE / "bed.npz"),
    }
    dump("survey", {"grid": GRID_INFO, "sha256": receipts})


def connected(wet):
    ids, total = label(wet)
    # Seed on the ship channel north of Angel Island.
    sx, sy = GRID.transform(-122.427, 37.915)
    row, col = np.nonzero(wet)
    x, y = physical(row, col)
    d = np.hypot(x - sx, y - sy)
    i = d.argmin()
    assert d[i] < 1000
    result = ids == ids[row[i], col[i]]
    assert not result[:, 0].any()
    return result, {
        "components": int(total),
        "seed_m": float(d[i]),
        "disconnected": int(wet.sum() - result.sum()),
    }


def patches(mask, k, shortcut):
    # Label independent water patches within each cell only. A split cell can
    # carry two channels that meet again downstream but do not mix here.
    ny, nx = mask.shape
    assert nx % k == ny % k == 0
    regions = np.zeros(mask.shape, dtype=np.int32)
    n = 0
    split = []
    active = mask.reshape(ny // k, k, nx // k, k).any((1, 3))
    for r, c in zip(*np.nonzero(active)):
        sl = np.s_[r * k : (r + 1) * k, c * k : (c + 1) * k]
        water = mask[sl]
        if shortcut:
            local, count = water.astype(np.int32), 1
        else:
            local, count = label(water)
        regions[sl] = np.where(water, local + n, 0)
        n += count
        if count > 1:
            split.append(int(count))
    return regions - 1, {
        "occupied_squares": int(active.sum()),
        "split_squares": len(split),
        "max_patches": max(split, default=1),
        "patches": int(n),
    }


def segments(depth, ids, gate, east, k):
    # The listed internal faces always point east or north. q is positive
    # east and north on inflow/outflow edges too. a=-1 for the western
    # exterior, b=-1 for the eastern one. Boundary faces have half a cell.
    pieces = []

    def add(a, b, axis, d):
        if a.size:
            pieces.append((a, b, np.full(len(a), axis), d))

    for axis, (a, b) in enumerate(
        ((np.s_[:, :-1], np.s_[:, 1:]), (np.s_[:-1, :], np.s_[1:, :]))
    ):
        alive = (ids[a] >= 0) & (ids[b] >= 0) & (ids[a] != ids[b])
        h1, h2 = depth[a][alive], depth[b][alive]
        add(ids[a][alive], ids[b][alive], axis, 2 * h1 * h2 / (h1 + h2))
    ix = gate & (ids[:, WEST] >= 0)
    y = ids[ix, WEST]
    assert np.all(ids[ix, WEST - 1] < 0)
    add(y * 0 - 1, y, 0, depth[ix, WEST])
    ix = east & (ids[:, -1] >= 0)
    y = ids[ix, -1]
    add(y, y * 0 - 1, 0, depth[ix, -1])
    a, b, axis, d = [np.concatenate(q) for q in zip(*pieces)]
    keys, inv = np.unique(np.column_stack([a, b, axis]), axis=0, return_inverse=True)
    a, b, axis = keys.T
    inv = inv.reshape(-1)
    width = np.bincount(inv) * PIXEL
    area = np.bincount(inv, weights=d) * PIXEL
    length = k * PIXEL * np.where((a < 0) | (b < 0), 0.5, 1.0)
    assert np.all(area > 0) and np.all(a != b)
    return {
        "a": a,
        "b": b,
        "axis": axis,
        "width": width,
        "section": area,
        "length": length,
    }


def meters(ids, depth):
    old = json.loads((OLDER / "shore.json").read_bytes())
    wet, _ = geodata()
    i, j = np.nonzero(ids >= 0)
    x, y = physical(i, j)
    tree = cKDTree(np.column_stack([x, y]))
    report = {}
    for key in VALID:
        rec = old[key]
        p = GRID.transform(rec["lon"], rec["lat"])
        distance, index = tree.query(p)
        row, col = int(i[index]), int(j[index])
        lon, lat = world(row, col)
        segment = LineString(
            [PROJ.transform(rec["lon"], rec["lat"]), PROJ.transform(lon, lat)]
        )
        r, c = int((p[1] - BOTTOM) // PIXEL), int((p[0] - LEFT) // PIXEL)
        assert 0 <= r < NY and 0 <= c < NX
        dry = segment.difference(wet).length
        report[key] = {
            "lon": rec["lon"],
            "lat": rec["lat"],
            "place": rec["place"],
            "accepted": bool(distance <= 500),
            "nearest": [lon, lat],
            "offset_m": float(distance),
            "mapped_land_m": dry,
            "local_wet": bool(ids[r, c] >= 0),
            "close_and_wet": bool(ids[r, c] >= 0 and distance <= 150 and dry < 1e-3),
            "pixel": [row, col],
            "patch": int(ids[row, col]),
            "depth_m": float(depth[row, col]),
        }
    return report


def mesh(name, source):
    depth = source["depth"]
    pixels = np.isfinite(depth) & (depth > 0.1)
    if name == "mapped":
        pixels &= source["wet"]
    mask, stats = connected(pixels)
    k = SPACING[name] // PIXEL
    ids, split = patches(mask, k, name == "shortcut")
    i, j = np.nonzero(mask)
    x, y = physical(i, j)
    label_index = ids[mask]
    count = np.bincount(label_index)
    area = count * PIXEL**2
    volume = np.bincount(label_index, weights=depth[mask]) * PIXEL**2
    cell_mean = np.column_stack(
        [np.bincount(label_index, weights=v) / count for v in (x, y)]
    )
    assert np.array_equal(area.sum(), mask.sum() * PIXEL**2)
    np.testing.assert_allclose(volume.sum(), np.sum(depth[mask]) * PIXEL**2, rtol=1e-12)
    faces = segments(depth, ids, source["gate"], source["east"], k)
    sites = meters(ids, depth)
    west = faces["a"] < 0
    east = faces["b"] < 0

    def boundary(ix):
        return {
            "faces": int(ix.sum()),
            "width_m": float(faces["width"][ix].sum()),
            "section_m2": float(faces["section"][ix].sum()),
        }

    record = {
        "spacing": SPACING[name],
        **stats,
        **split,
        "wet_m2": int(area.sum()),
        "volume_m3": float(volume.sum()),
        "offmap_m2": int((mask & ~source["wet"]).sum() * PIXEL**2),
        "faces": len(west),
        "mouth": boundary(west),
        "east": boundary(east),
        "stations": sites,
        "end_pixels": {
            "top": int(mask[-1].sum()),
            "bottom": int(mask[0].sum()),
            "east_closed": int((mask[:, -1] & ~source["east"]).sum()),
        },
    }
    record["usable"] = bool(
        west.any()
        and east.any()
        and sites["9414290"]["accepted"]
        and sites["9415102"]["accepted"]
        and sites["9415144"]["accepted"]
    )
    np.savez_compressed(
        STORE / (name + ".npz"),
        cells=area,
        volume=volume,
        centers=cell_mean,
        ids=ids,
        **faces,
    )
    return record


def main():
    if "build" in sys.argv:
        source_grid()
    rec = json.loads(Path("survey.json").read_bytes())["sha256"]
    assert rec["pixel_data"] == checksum(STORE / "bed.npz")
    data = dict(np.load(STORE / "bed.npz"))
    reports = {}
    for name in SPACING:
        row = mesh(name, data)
        print(
            name,
            row["usable"],
            row["patches"],
            row["split_squares"],
            row["wet_m2"],
            row["mouth"],
            row["east"],
            flush=True,
        )
        reports[name] = row
    for key in ("wet_m2", "volume_m3"):
        for variant in ("fine", "shortcut"):
            np.testing.assert_allclose(
                reports["parts"][key], reports[variant][key], rtol=1e-12, atol=0
            )
    dump("geometry", reports)


def test_inside_island():
    grid = np.ones((10, 20), dtype=bool)
    grid[4:6, :10] = False
    ids, info = patches(grid, 10, False)
    assert info["split_squares"] == 1 and info["patches"] == 3
    assert ids[0, 0] != ids[9, 0]
    assert ids[0, -1] == ids[9, -1]
    ids, info = patches(grid, 10, True)
    assert ids[0, 0] == ids[9, 0]


if __name__ == "__main__":
    main()
