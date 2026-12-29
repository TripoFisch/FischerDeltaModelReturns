"""Recheck physical cut placement independently of the first rectangular guard."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass

import numpy as np
import shapely
from scipy.ndimage import label
from scipy.spatial import cKDTree
from shapely.geometry import LineString, box, shape

from prism_mesh import (
    BOTTOM,
    DIGEST,
    GEO,
    GRID,
    LEFT,
    NY,
    OLDER,
    PIXEL,
    PROJ,
    REGION,
    SFMSL,
    SOURCE,
    STORE,
    VALID,
    X_END,
    X_GATE,
    checksum,
    dump,
    patches,
    seabed,
)


@dataclass(frozen=True)
class Grid:
    west: int = LEFT - 6000
    east: int = X_END + 3000
    south: int = BOTTOM
    north: int = BOTTOM + NY * PIXEL + 18000
    mouth: int = X_GATE
    short: bool = False

    @property
    def gate_index(self):
        return (self.mouth - self.west) // PIXEL

    @property
    def size(self):
        return (self.north - self.south) // PIXEL, (self.east - self.west) // PIXEL

    def xy(self, i, j):
        return self.west + PIXEL * (j + 0.5), self.south + PIXEL * (i + 0.5)

    def geo(self, i, j):
        return GEO.transform(*self.xy(i, j))

    def coords(self):
        ny, nx = self.size
        return self.geo(
            *np.broadcast_arrays(np.arange(ny)[:, None], np.arange(nx)[None, :])
        )


EXTENDED = Grid()
SHORT = Grid(LEFT, X_END, BOTTOM, BOTTOM + NY * PIXEL, X_GATE, True)
THROAT = Grid(mouth=X_GATE + 1800)
MESH = {
    "parts": (EXTENDED, 600),
    "fine": (EXTENDED, 300),
    "shortcut": (EXTENDED, 600),
    "mapped": (EXTENDED, 600),
    "limited": (SHORT, 600),
    "throat": (THROAT, 600),
}


def shoreline():
    data = json.loads((REGION / "display_water.json").read_bytes())["geojson"]
    coast = shape(data["features"][0]["geometry"])
    if not coast.is_valid:
        coast = shapely.make_valid(coast, method="structure", keep_collapsed=False)
    wet = shapely.transform(
        coast.intersection(box(-123.12, 37.35, -121.83, 38.55)),
        PROJ.transform,
        interleaved=False,
    )
    shapely.prepare(wet)
    return wet


def bed(water, build=False):
    name = STORE / "extended.npz"
    if build:
        assert checksum(SOURCE) == DIGEST
        lon, lat = EXTENDED.coords()
        active = (np.arange(EXTENDED.size[1])[None, :] >= EXTENDED.gate_index) | (
            lat >= 37.85
        )
        samples = seabed.Built(SOURCE)
        depth = np.full(lon.shape, np.nan)
        depth[active] = SFMSL - np.fromiter(
            (samples.at(a, b, 14) for a, b in zip(lon[active], lat[active])),
            dtype=float,
            count=int(active.sum()),
        )
        mapped = shapely.contains_xy(water, *PROJ.transform(lon, lat))
        np.savez_compressed(name, depth=depth, wet=mapped)
    full = dict(np.load(name))
    old = dict(np.load(STORE / "bed.npz"))
    for key in ("depth", "wet"):
        overlap = restrict(SHORT, full[key])
        np.testing.assert_array_equal(overlap, old[key])
    return full


def restrict(g, full):
    r, c = (g.south - EXTENDED.south) // PIXEL, (g.west - EXTENDED.west) // PIXEL
    ny, nx = g.size
    return full[r : r + ny, c : c + nx]


def contact(g, depth, mapped, use_map):
    wet = np.isfinite(depth) & (depth > 0.1)
    lat = np.array(g.geo(np.arange(g.size[0]), np.full(g.size[0], g.gate_index))[1])
    if g.mouth != X_GATE:
        i, j = np.nonzero(wet[:, : g.gate_index])
        y = np.array(g.geo(i, j)[1])
        wet[i[y < 37.85], j[y < 37.85]] = False
    if use_map:
        wet &= mapped
    ids, n = label(wet)
    x, y = GRID.transform(-122.427, 37.915)
    j, i = int((x - g.west) // PIXEL), int((y - g.south) // PIXEL)
    assert ids[i, j] > 0
    mask = ids == ids[i, j]
    west = np.nonzero(mask[:, 0])[0]
    edge = np.array(g.geo(west, np.zeros(len(west), dtype=int))[1])
    gate = mask[:, g.gate_index] & (lat >= 37.77) & (lat < 37.845)
    arrivals = np.nonzero(gate)[0]
    assert np.all(~mask[gate, g.gate_index - 1])
    # No other adjoining sea bay may leak around the mouth barrier.
    iy, jx = np.nonzero(mask[:, : g.gate_index])
    coastal_escape = np.count_nonzero(np.array(g.geo(iy, jx)[1]) < 37.85)
    east_lat = g.geo(np.arange(g.size[0]), np.full(g.size[0], g.size[1] - 1))[1]
    low, high = (38.0, 38.10) if g.short else (38.03, 38.06)
    east = mask[:, -1] & (east_lat >= low) & (east_lat <= high)
    diagnostic = {
        "components": int(n),
        "excluded_pixels": int(wet.sum() - mask.sum()),
        "western_contacts": len(west),
        "west_limits": [float(edge.min()), float(edge.max())] if edge.size else [],
        "south": int(mask[0].sum()),
        "north": int(mask[-1].sum()),
        "east_closed": int((mask[:, -1] & ~east).sum()),
        "ocean_leak": int(coastal_escape),
        "gate_segments": int(np.sum(np.diff(arrivals) > 1) + 1) if len(arrivals) else 0,
        "truncated_gate_pixels": int((gate & (lat < 37.795)).sum()),
    }
    assert coastal_escape == 0 and (not edge.size or edge.min() > 38)
    return mask, diagnostic, gate, east


def join(g, ids, d, gate, east, k):
    """Group only contiguous pairs of open samples on the shared face."""
    pairs = []

    def collect(a, b, axis, h):
        if len(a):
            pairs.append((a, b, np.full_like(a, axis), h))

    for axis, (f, t) in enumerate(
        ((np.s_[:, :-1], np.s_[:, 1:]), (np.s_[:-1, :], np.s_[1:, :]))
    ):
        ok = (ids[f] >= 0) & (ids[t] >= 0) & (ids[f] != ids[t])
        x, y = d[f][ok], d[t][ok]
        collect(ids[f][ok], ids[t][ok], axis, 2 * x * y / (x + y))
    inlet = ids[gate, g.gate_index]
    outlet = ids[east, -1]
    collect(np.full_like(inlet, -1), inlet, 0, d[gate, g.gate_index])
    collect(outlet, np.full_like(outlet, -1), 0, d[east, -1])
    a, b, axis, h = map(np.concatenate, zip(*pairs))
    stamp, ix = np.unique(np.column_stack([a, b, axis]), axis=0, return_inverse=True)
    ix = ix.reshape(-1)
    a, b, axis = stamp.T
    width = np.bincount(ix) * PIXEL
    area = np.bincount(ix, weights=h) * PIXEL
    dist = k * PIXEL * np.where((a == -1) | (b == -1), 0.5, 1.0)
    assert np.all(area > 0) and np.all(a != b)
    return {
        "a": a,
        "b": b,
        "axis": axis,
        "width": width,
        "section": area,
        "length": dist,
    }


def stations(g, wet, ids, depth):
    old = json.loads((OLDER / "shore.json").read_bytes())
    i, j = np.nonzero(ids >= 0)
    tree = cKDTree(np.column_stack(g.xy(i, j)))
    result = {}
    for key in VALID:
        m = old[key]
        p = GRID.transform(m["lon"], m["lat"])
        d, a = tree.query(p)
        x, y = g.geo(i[a], j[a])
        segment = LineString([PROJ.transform(m["lon"], m["lat"]), PROJ.transform(x, y)])
        land = segment.difference(wet).length
        col, row = int((p[0] - g.west) // PIXEL), int((p[1] - g.south) // PIXEL)
        assert 0 <= col < g.size[1] and 0 <= row < g.size[0]
        result[key] = {
            "place": m["place"],
            "lon": m["lon"],
            "lat": m["lat"],
            "wet_at_probe": bool(ids[row, col] >= 0),
            "nearest": [x, y],
            "offset_m": float(d),
            "mapped_land_m": float(land),
            "accepted": bool(d <= 500),
            "close_and_wet": bool(ids[row, col] >= 0 and d <= 150 and land < 1e-3),
            "pixel": [int(i[a]), int(j[a])],
            "patch": int(ids[i[a], j[a]]),
            "depth_m": float(depth[i[a], j[a]]),
        }
    return result


def geometry(name, water, raw):
    g, spacing = MESH[name]
    k = spacing // PIXEL
    d = restrict(g, raw["depth"])
    mapped = restrict(g, raw["wet"])
    mask, edges, gate, east = contact(g, d, mapped, name == "mapped")
    ids, info = patches(mask, k, name == "shortcut")
    i, j = np.nonzero(mask)
    r = ids[mask]
    n = np.bincount(r)
    cells = n * PIXEL**2
    volumes = np.bincount(r, weights=d[mask]) * PIXEL**2
    centers = np.column_stack([np.bincount(r, weights=z) / n for z in g.xy(i, j)])
    assert np.all(cells > 0) and np.all(volumes > 0)
    assert cells.sum() == mask.sum() * PIXEL**2
    np.testing.assert_allclose(
        volumes.sum(), np.sum(d[mask]) * PIXEL**2, rtol=1e-12, atol=0
    )
    faces = join(g, ids, d, gate, east, k)
    sites = stations(g, water, ids, d)

    def connection(ix):
        return {
            "width_m": int(faces["width"][ix].sum()),
            "section_m2": float(faces["section"][ix].sum()),
        }

    file = STORE / (name + ".npz")
    np.savez_compressed(
        file, cells=cells, volume=volumes, centers=centers, ids=ids, **faces
    )
    report = {
        "sha256": checksum(file),
        "grid": asdict(g),
        "spacing": spacing,
        **edges,
        **info,
        "wet_m2": int(cells.sum()),
        "volume_m3": float(volumes.sum()),
        "offmap_m2": int((mask & ~mapped).sum() * PIXEL**2),
        "mouth": connection(faces["a"] < 0),
        "east": connection(faces["b"] < 0),
        "faces": len(faces["a"]),
        "stations": sites,
    }
    report["usable"] = bool(
        report["gate_segments"] == 1
        and report["east"]["width_m"] > 0
        and all(sites[q]["accepted"] for q in ("9414290", "9415102", "9415144"))
    )
    return report


def main():
    import sys

    water = shoreline()
    raw = bed(water, "build" in sys.argv)
    reports = {}
    for name in MESH:
        r = geometry(name, water, raw)
        print(
            name,
            r["usable"],
            r["patches"],
            r["split_squares"],
            r["wet_m2"],
            r["mouth"],
            r["east"],
            r["western_contacts"],
            r["north"],
            r["east_closed"],
            flush=True,
        )
        reports[name] = r
    for key in ("wet_m2", "volume_m3"):
        for variant in ("fine", "shortcut"):
            np.testing.assert_allclose(
                reports["parts"][key], reports[variant][key], rtol=1e-12, atol=0
            )
    dump("geometry", reports)
    assert reports["parts"]["usable"]


if __name__ == "__main__":
    main()
