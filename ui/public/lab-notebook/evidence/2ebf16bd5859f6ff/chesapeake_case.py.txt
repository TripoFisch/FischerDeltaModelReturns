"""One historical physical tide proxy, on the unadjusted Bay research equations."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import rasterio
from pyproj import Transformer
from scipy.ndimage import label
from scipy.sparse.csgraph import connected_components

from chesapeake_source import BOTTOM, LEFT, NX, NY, PX, RECEIPT, STORE
from prism_balance import F38, Basin, G
from prism_domain import join
from prism_mesh import PIXEL, checksum, dump, patches

UTM = Transformer.from_crs(4326, 32618, always_xy=True)
LOCATIONS = {
    "Vienna": (-75.81833, 38.48333),
    "Sharptown": (-75.723, 38.545),
    "Seaford vicinity": (-75.61, 38.64),
    "Federalsburg vicinity": (-75.774, 38.677),
    "Mouth": (-76.18, 37.0),
}
RIGHT = LEFT + PX * NX
TOP = BOTTOM + PX * NY
GATES = {
    "base": (410400, 1200, 0.35),
    "coarse": (410400, 1800, 0.35),
    "chart": (410400, 1200, 0.0),
    "offshore": (411600, 1200, 0.35),
    "inshore": (409200, 1200, 0.35),
}
SHUT = 4120200
AMP = 1.3 * 0.3048
TARGET = 1.9
ASSUMED = 12.4206
CFS = 0.3048**3


def chart():
    """Independent tests on the delivered product before any hydraulic use."""
    assert PX == PIXEL
    events = json.loads(RECEIPT.read_bytes())["events"]
    assert len(events) == 3
    panels = []
    for i, a in enumerate(events):
        src = STORE / f"chesapeake-{i}.tif"
        assert a["sha256"] == checksum(src)
        expected = rasterio.transform.from_origin(
            LEFT, BOTTOM + PX * (i + 1) * (NY // 3), PX, PX
        )
        with rasterio.open(src) as f:
            assert f.crs.to_epsg() == 32618 and f.transform.almost_equals(expected)
            assert f.count == 1 and f.shape == (NY // 3, NX)
            panels.append(f.read(1))
    # Both axes reversed relative to easting/northing. Rotation retains its sign.
    z = np.vstack(panels[::-1])[:, ::-1].copy()
    assert (
        z.shape == (NY, NX)
        and np.isfinite(z).all()
        and -100 < z.min() < -20
        and z.max() < 10
    )
    assert z[rc(-76.2, 37.0)] < -5 and z[rc(-76.1, 37.04)] < -5
    return z


def rc(lon, lat):
    x, y = UTM.transform(lon, lat)
    return int((TOP - y) // PX), int((RIGHT - x) // PX)


def xy(i, j):
    return RIGHT - (j + 0.5) * PX, TOP - (i + 0.5) * PX


def probes(mask, ids, z):
    out = {}
    for name, position in LOCATIONS.items():
        x, y = UTM.transform(*position)
        a, b = rc(*position)
        lo = max(a - 150, 0)
        left = max(b - 150, 0)
        i, j = np.nonzero(mask[lo : a + 150, left : b + 150])
        if not i.size:
            out[name] = {"support": "no connection in search box", "lonlat": position}
            continue
        i += lo
        j += left
        east, north = xy(i, j)
        distance = np.hypot(east - x, north - y)
        p = distance.argmin()
        r, c = i[p], j[p]
        out[name] = {
            "support": "wet within 500 m" if distance[p] <= 500 else "too far",
            "lonlat": position,
            "at_proxy": bool(mask[a, b]),
            "row": int(r),
            "col": int(c),
            "offset_m": float(distance[p]),
            "mlw_depth_m": float(-z[r, c]),
            "patch": int(ids[r, c]),
            "within_km": np.unique(
                ids[i[distance <= 1000], j[distance <= 1000]]
            ).tolist(),
        }
    return out


def make(z, x, spacing, datum):
    k = spacing // PX
    assert spacing == k * PX and NX % k == NY % k == 0
    cut = (RIGHT - x) // PX
    depth = datum - z
    wet = (z < 0) & (depth > 0.1)
    rows = xy(np.arange(NY), 0)[1] < SHUT
    wet[rows, :cut] = False
    labels, n = label(wet)
    seed = labels[rc(*LOCATIONS["Mouth"])]
    assert seed > 0
    mask = labels == seed
    del labels
    gate = mask[:, cut] & rows
    at = np.flatnonzero(gate)
    pieces = int(np.sum(np.diff(at) > 1) + bool(at.size))
    assert at.size and not mask[gate, cut - 1].any()
    lead = (-cut) % k
    padded = np.pad(mask, ((0, 0), (lead, (-lead) % k)))
    ids, info = patches(padded, k, False)
    ids = ids[:, lead : lead + NX]
    i, j = np.nonzero(mask)
    v = ids[i, j]
    cells = np.bincount(v) * PX**2
    vol = np.bincount(v, weights=depth[mask]) * PX**2
    points = probes(mask, ids, z)
    face = join(
        SimpleNamespace(gate_index=cut), ids, depth, gate, np.zeros_like(gate), k
    )
    sea = face["a"] < 0
    assert np.sum(cells) == mask.sum() * PX**2 and (cells > 0).all() and (vol > 0).all()
    # Guard the horizontal return, not only the dry cells under the removed ocean.
    nside = int(mask[np.flatnonzero(rows)[0] - 1, :cut].sum())
    edge = sum(int(v.sum()) for v in (mask[0], mask[-1], mask[:, 0], mask[:, -1]))
    report = {
        **info,
        "ncomponents": int(n),
        "outer_edge_pixels": edge,
        "sea_cut_m": x,
        "spacing_m": spacing,
        "grid_cells_from_boundary": cut / k,
        "surface_shift_m": datum,
        "water_pixels": int(mask.sum()),
        "area_km2": float(cells.sum() / 1e6),
        "volume_km3": float(vol.sum() / 1e9),
        "wet_inlet_parts": pieces,
        "wet_on_return": nside,
        "inlet_length_m": int(gate.sum() * PX),
        "inlet_area_m2": float(face["section"][sea].sum()),
        "north_limits_m": [int(y) for y in xy(at[[-1, 0]], 0)[1]],
        "station": points,
        "accepted": bool(
            not edge
            and not nside
            and pieces == 1
            and points["Vienna"]["support"] == "wet within 500 m"
        ),
    }
    return dict(cells=cells, **face), report, ids


def domain():
    z = chart()
    rows = {}
    for case, g in GATES.items():
        terrain, report, ids = make(z, *g)
        dst = STORE / f"cb-{case}.npz"
        np.savez_compressed(dst, **terrain)
        rows[case] = {**report, "file": dst.name, "sha256": checksum(dst)}
        print(
            case,
            report["accepted"],
            report["patches"],
            report["area_km2"],
            report["wet_inlet_parts"],
            report["wet_on_return"],
            report["station"]["Vienna"].get("offset_m"),
        )
        if case == "base":
            np.savez_compressed(STORE / "cb-pixels.npz", ids=ids)
    assert rows["base"]["area_km2"] == rows["coarse"]["area_km2"]
    assert np.isclose(rows["base"]["volume_km3"], rows["coarse"]["volume_km3"])
    dump("chesapeake-route", rows)


def trial(terrain, case, period=ASSUMED, rotation=F38, speed=0.5):
    basin = Basin(terrain, rotation=rotation, speed=speed, coast="closed")
    assert (
        connected_components(basin.B @ basin.B.T, directed=False, return_labels=False)
        == 1
    )
    out = basin.solve(2 * np.pi / (period * 3600))
    gauge = case["station"]["Vienna"]
    response = out.level[gauge["patch"]]
    level_ft = 2 * abs(response) * 1.3
    local = 2 * abs(out.level[gauge["within_km"]]) * 1.3
    report = {
        "period_h": period,
        "rotation_rad_s": float(rotation),
        "speed_ms": speed,
        "estimated_range_ft": float(level_ft),
        "difference_ft": float(level_ft - TARGET),
        "difference_cm": float(30.48 * (level_ft - TARGET)),
        "ratio": float(abs(response)),
        "lag_hours_wrapped": float(-np.angle(response) * period / (2 * np.pi)),
        "nearby_km_minmax_ft": [float(local.min()), float(local.max())],
        "inlet_prism_m3": float(
            2 * abs(np.sum(out.flow[basin.west])) * AMP * period * 3600 / (2 * np.pi)
        ),
        "unit_boundary": out.budget,
    }
    return report, out


def comparison():
    cases = json.loads(Path("chesapeake-route.json").read_bytes())
    results = {}
    for name, case in cases.items():
        if not case["accepted"]:
            results[name] = {"withheld": "gate or station check failed"}
            continue
        src = STORE / case["file"]
        assert checksum(src) == case["sha256"]
        terrain = dict(np.load(src))
        runs = {name: {}}
        if name == "base":
            runs.update(
                {
                    "solar": {"period": 12.0},
                    "long": {"period": 12.5},
                    "nonrotating": {"rotation": 0.0},
                    "light": {"speed": 0.25},
                    "heavy": {"speed": 1.0},
                }
            )
        for key, params in runs.items():
            report, out = trial(terrain, case, **params)
            results[key] = {"geometry": name, **report}
            if key == "base":
                np.savez_compressed(
                    STORE / "cb-mode.npz", level=out.level * AMP, flow=out.flow * AMP
                )
            print(
                key,
                round(report["estimated_range_ft"], 3),
                round(report["lag_hours_wrapped"], 3),
                flush=True,
            )
    source = {
        "sea_range_ft": 2.6,
        "lab_range_ft": TARGET,
        "lab_ratio": TARGET / 2.6,
        "no_propagation_difference_ft": 2.6 - TARGET,
        "gravity": G,
        "table_nanticoke_m3_s": sum([403, 249, 196]) * CFS,
        "text_nanticoke_m3_s": sum([391, 253, 197]) * CFS,
        "bay_reported_m3_s": 70000 * CFS,
        "table_bay_sum_cfs": sum(
            [
                676,
                289,
                967,
                7249,
                2659,
                2842,
                412,
                2370,
                562,
                7699,
                881,
                231,
                613,
                802,
                37217,
                386,
                402,
                190,
                1216,
                403,
                249,
                196,
                1369,
            ]
        ),
    }
    dump("chesapeake-tide", {"case": source, "predictions": results})


if __name__ == "__main__":
    {"geometry": domain, "tide": comparison}[sys.argv[1]]()
