"""Geometry from flags before inspecting temperature. No thermal array needed."""

import json

import numpy as np
from pyproj import Transformer
from scipy import ndimage as ndi

from lt_catalog import CACHE, REF, check, digest, read, save
from lt_fetch import accounting, rectangle
from lt_select import ASSETS


def retrieve(k, scene):
    p = CACHE / ("tile-" + k + ".npz")
    rec = json.loads(p.with_suffix(".receipt").read_bytes())
    assert rec["id"] == scene["id"] and rec["product"] == scene["product"]
    assert rec["status"] == "ok" and rec["sha256"] == digest(p)
    assert rec["window"] == list(rectangle(scene))
    assert set(rec["transactions"]) == set(ASSETS)
    for rows in rec["transactions"].values():
        assert all(r["status"] == 206 and len(r["sha256"]) == 64 for r in rows)
        assert len({r["etag"] for r in rows}) == 1
    return p, rec


def mesh(scene):
    west, north, east, south = rectangle(scene)
    a, _b, c, _d, e, f = scene["transform"]
    x, y = np.meshgrid(
        c + a * (np.arange(west, east) + 0.5), f + e * (np.arange(north, south) + 0.5)
    )
    xs, ys = Transformer.from_crs(4326, scene["epsg"], always_xy=True).transform(*REF)
    return x - xs, y - ys


def quality(qa, strict=False):
    good = (qa & 63) == 0
    if strict:
        # Reject medium and high confidence or reserved flags.
        for i in (8, 10, 12, 14):
            good &= ((qa >> i) & 3) < 2
    return good & ((qa & 128) != 0)


def points(x, y, labels):
    # Two reservoir reference positions from the Geographic Names Information System.
    points = {"Biggs": (-121.682167, 39.475293), "Shippee": (-121.671658, 39.504404)}
    utm = Transformer.from_crs(4326, 32610, always_xy=True)
    xs, ys = utm.transform(*REF)
    summary = {}
    for k, point in points.items():
        ex, ey = utm.transform(*point)
        distance = np.hypot(x - (ex - xs), y - (ey - ys))
        local = np.where(labels != 0, distance, np.inf)
        row = np.unravel_index(local.argmin(), local.shape)
        summary[k] = {
            "point": point,
            "nearest_label": int(labels[row]),
            "water_m": local[row],
            "closest_large_m": {
                str(i): float(distance[labels == i].min())
                for i in np.argsort(-np.bincount(labels.ravel())[1:])[:4] + 1
            },
        }
    return summary


def geography():
    scenes = read("scenes")
    ref = None
    masks = []
    totals = {}
    for k, scene in scenes.items():
        x, y = mesh(scene)
        if ref is None:
            ref = (x, y)
        else:
            np.testing.assert_allclose(ref, (x, y), rtol=0, atol=1e-6)
        p, rec = retrieve(k, scene)
        with np.load(p, allow_pickle=False) as z:
            qa = z["qa_pixel"]
            assert qa.dtype == np.uint16 and qa.shape == x.shape
        ok = quality(qa)
        masks.append(ok)
        totals[k] = {
            "reference_relative_to_corner_m": [-x[0, 0], -y[0, 0]],
            "pixels": qa.size,
            "clear_water": ok.sum(),
            "strict_water": quality(qa, True).sum(),
            "requests": rec["requests"],
            "byte_ranges": rec["transferred"],
            "modification_dates": {
                item: lines[0]["modified"]
                for item, lines in rec["transactions"].items()
            },
        }
    # Water appearing on at least two-thirds of selected scenes limits transient pools.
    votes = np.stack(masks).sum(axis=0)
    labels, n = ndi.label((3 * votes >= 2 * len(masks)) & (y >= 0))
    counts = np.bincount(labels.ravel())
    indices = np.argsort(-counts[1:]) + 1
    groups = []
    for i in indices[:15]:
        u = labels == i
        dist = np.hypot(x[u], y[u])
        groups.append(
            {
                "label": i,
                "area_km2": counts[i] * 0.0009,
                "distance_km": [dist.min() * 0.001, dist.max() * 0.001],
                "x_km": [x[u].min() * 0.001, x[u].max() * 0.001],
                "y_km": [y[u].min() * 0.001, y[u].max() * 0.001],
            }
        )
    return (
        x,
        y,
        labels,
        {
            "totals": totals,
            "names": points(x, y, labels),
            "large_components": groups,
            "requests": accounting(),
            "count": n,
        },
    )


if __name__ == "__main__":
    check("chosen")
    x, y, labels, report = geography()
    save("geometry", report)
    print("Transactions", report["requests"], report["names"])
    for item in report["large_components"][:8]:
        print(item)
    # Coarse QA labels only, for geographical inspection.
    ids = [i["label"] for i in report["large_components"][:8]]
    for line in labels[::8, ::6]:
        print(
            "".join(
                "ABCDEFGH"[ids.index(i)] if i in ids else ("." if i else " ")
                for i in line
            )
        )
