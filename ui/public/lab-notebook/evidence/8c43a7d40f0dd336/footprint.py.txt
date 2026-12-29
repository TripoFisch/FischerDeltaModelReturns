"""Coarse cartographic support for pressure points and proposed shelf paths."""

from __future__ import annotations

import datetime as dt
import itertools
import json
import struct
import sys
import time
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import ZipFile

import numpy as np
from shapely import make_valid, transform, union_all
from shapely.geometry import LineString, Point, Polygon, box
from support_strait import dump

from archive_shelf import BAR, ST, sha
from shelf_fronts import PROJECT, SHELF, SITES_ALONG

SOURCES = {
    "ne_10m_land.zip": "https://naturalearth.s3.amazonaws.com/10m_physical/ne_10m_land.zip",
    "california.jpeg": "https://assets.science.nasa.gov/content/dam/science/esd/eo/images/imagerecords/84000/84032/california_amo_2014175.jpg/jcr%3Acontent/renditions/cq5dam.web.1280.1280.jpeg",
}
WINDOW = box(-129, 32, -117, 41)
BUFFER = 2000.0


def collect():
    for name, url in SOURCES.items():
        p = ST / name
        if p.exists():
            continue
        time.sleep(1)
        cap = 5_000_000 if name.endswith(".zip") else 1_500_000
        receipt = {"url": url, "retrieved": dt.datetime.now(dt.UTC).isoformat()}
        try:
            with urlopen(
                Request(url, headers={"User-Agent": "Sturgeon coastal study"}),
                timeout=30,
            ) as r:
                data = r.read(cap + 1)
                assert 0 < len(data) <= cap and r.status == 200
                assert data.startswith(b"PK" if name.endswith("zip") else b"\xff\xd8")
                receipt.update(sha256=sha(data), bytes=len(data))
                p.write_bytes(data)
        except (OSError, AssertionError) as e:
            if getattr(e, "code", None) == 429:
                raise
            receipt["failed"] = str(e)
        (ST / (name + ".stamp")).write_text(json.dumps(receipt))
        print(receipt)


def land():
    # Read only shape type 5 (polygon) records. XOR of the clipped rings
    # preserves holes without assuming one island or one winding convention.
    source = ST / "ne_10m_land.zip"
    receipt = json.loads((ST / "ne_10m_land.zip.stamp").read_bytes())
    assert receipt["url"] == SOURCES["ne_10m_land.zip"] and receipt["sha256"] == sha(
        source.read_bytes()
    )
    with ZipFile(source) as z:
        member = z.getinfo("ne_10m_land.shp")
        assert member.file_size < 30_000_000
        content = z.read(member)
    assert struct.unpack_from(">i", content)[0] == 9994
    assert struct.unpack_from("<i", content, 32)[0] == 5
    offset = 100
    records = []
    while offset < len(content):
        _, words = struct.unpack_from(">ii", content, offset)
        cur = offset + 8
        offset = cur + words * 2
        kind, left, low, right, top, nparts, count = struct.unpack_from(
            "<i4dii", content, cur
        )
        assert kind == 5 and nparts > 0 and count >= 4
        if not WINDOW.intersects(box(left, low, right, top)):
            continue
        start = cur + 44
        indices = np.r_[np.frombuffer(content, "<i4", nparts, start), count]
        points = np.frombuffer(content, "<f8", 2 * count, start + 4 * nparts).reshape(
            (-1, 2)
        )
        assert indices[0] == 0 and np.all(np.diff(indices) >= 4)
        x = Polygon()
        for i, j in itertools.pairwise(indices):
            coords = points[i:j]
            a, b = coords.min(0)
            c, d = coords.max(0)
            if c < -129 or d < 32 or a > -117 or b > 41:
                continue
            ring = Polygon(coords)
            if not ring.is_valid:
                ring = make_valid(ring, method="structure", keep_collapsed=False)
            x = x.symmetric_difference(ring.intersection(WINDOW))
        if not x.is_empty:
            records.append(x)
    assert offset == len(content)
    return union_all(records)


def metric(g):
    return transform(g, PROJECT.transform, interleaved=False)


def section(terrain, xy):
    rows = []
    for item in xy:
        x, y = item
        p = metric(Point(item))
        footprint = metric(box(x - 0.25, y - 0.25, x + 0.25, y + 0.25))
        rows.append(
            {
                "position": [x, y],
                "land": terrain.covers(p),
                "distance_m": p.distance(terrain.boundary),
                "land_fraction": terrain.intersection(footprint).area / footprint.area,
            }
        )
    legs = []
    for start, end in itertools.pairwise(xy):
        path = metric(LineString([start, end]))
        legs.append(
            {
                "length_m": path.length,
                "land_m": path.intersection(terrain).length,
                "nearest_m": path.distance(terrain),
            }
        )
    ready = all(not item["land"] and item["distance_m"] >= BUFFER for item in rows)
    ready &= all(s["nearest_m"] >= BUFFER for s in legs)
    return {"points": rows, "legs": legs, "clearance": bool(ready)}


def route(terrain, baseline):
    # Dynamic programming retains one best prefix per endpoint.
    states = {}
    for idx, (x, y) in enumerate(baseline):
        actions = []
        for step in range(5):
            p = metric(Point(x - 0.5 * step, y))
            if p.distance(terrain) < BUFFER:
                continue
            if idx == 0:
                actions.append((step, (step,), p))
                continue
            eligible = [
                (total + step, history + (step,), p)
                for total, history, q in states.values()
                if LineString([p, q]).distance(terrain) >= BUFFER
            ]
            if eligible:
                actions.append(min(eligible, key=lambda v: v[:2]))
        states = {row[1][-1]: row for row in actions}
    if not states:
        return None
    _, steps, _ = min(states.values(), key=lambda row: row[:2])
    corrected = baseline.copy()
    corrected[:, 0] -= 0.5 * np.array(steps)
    return corrected


def plot(g, locations, x):
    import matplotlib

    matplotlib.use("Agg")
    from matplotlib import pyplot as plt
    from matplotlib.ticker import FuncFormatter

    fig, ax = plt.subplots(figsize=(10, 9))
    ax.set_facecolor("#deedf7")
    for p in g.geoms if hasattr(g, "geoms") else (g,):
        if p.geom_type != "Polygon":
            continue
        ax.fill(*p.exterior.xy, fc="#dce0cc", ec="#67735a", lw=0.8, zorder=2)
        for hole in p.interiors:
            ax.fill(*hole.xy, fc="#deedf7", ec="#67735a", lw=0.4, zorder=2)
    for name, color, symbol, label in (
        ("outer", "#4c4e99", "--v", "Extra half degree west"),
        ("connected", "#036c67", "-o", "Connected offshore line"),
        ("original", "#bb5908", ":s", "Original air samples"),
    ):
        if name in x and (name != "outer" or x[name]["clearance"]):
            points = np.array([s["position"] for s in x[name]["points"]])
            ax.plot(
                *points.T, symbol, c=color, markersize=6, lw=1.8, label=label, zorder=4
            )
    for title, (lon, lat) in locations.items():
        ax.scatter([lon], [lat], s=45, c="#192c38", marker="D", zorder=5)
        ax.text(lon + 0.1, lat + 0.025, title, fontsize=10, color="#192c38", zorder=5)
    ax.set_xlim(-125.3, -119.5)
    ax.set_ylim(34.6, 39.4)
    ax.set_aspect(1 / np.cos(np.radians(37)))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{-v:.0f}°W"))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}°N"))
    ax.legend(loc="lower left", fontsize=10)
    ax.grid(alpha=0.4)
    ax.set_title("Central California pressure samples and coastal gauges", pad=14)
    fig.text(
        0.51,
        0.017,
        "Natural Earth land at 1:10 million   •   NOAA stations and GEFS grid   •   Air samples are cell centers",
        ha="center",
        fontsize=9,
    )
    fig.tight_layout(rect=(0, 0.033, 1, 1))
    fig.savefig("shelf.png", dpi=120)
    plt.close(fig)


def main():
    raw = land()
    terrain = metric(raw)
    assert terrain.contains(metric(Point(-121.0, 37.0)))
    assert not terrain.intersects(metric(Point(-125.0, 37.0)))
    original = section(terrain, SHELF)
    alt = route(terrain, SHELF)
    profiles = {"original": original}
    if alt is not None:
        profiles["connected"] = section(terrain, alt)
        profiles["outer"] = section(terrain, alt - [0.5, 0])
        assert profiles["connected"]["clearance"]
    data = json.loads(Path("support.json").read_bytes())
    points = {
        k: (m["station"]["lon"], m["station"]["lat"])
        for k, m in data["stations"].items()
    }
    donor = section(terrain, [points[k] for k in SITES_ALONG])
    cells = {}
    for s, point in zip(BAR, data["weather"]["cells"]):
        segment = metric(LineString([points[s], point]))
        cells[s] = {
            "separation_m": segment.length,
            **section(terrain, [point])["points"][0],
        }
    selected = {
        "Port San Luis": points["9412110"],
        "Monterey": points["9413450"],
        "San Francisco": points["9414290"],
        "Point Reyes": points["9415020"],
        "Arena Cove": points["9416841"],
    }
    plot(raw, selected, profiles)
    sources = {k: json.loads((ST / (k + ".stamp")).read_bytes()) for k in SOURCES}
    dump(
        "footprint",
        {"sources": sources, "profiles": profiles, "donors": donor, "barometer": cells},
    )
    for k, q in profiles.items():
        print(
            k,
            q["clearance"],
            sum(z["land"] for z in q["points"]),
            sum(z["land_m"] for z in q["legs"]),
        )


def test_clearance():
    baseline = np.array([[-121.0, 36.0], [-121.0, 37.0], [-121.0, 38.0]])
    terrain = metric(box(-121.21, 36.5, -121.0, 37.5))
    x = route(terrain, baseline)
    np.testing.assert_allclose(x[:, 0], [-121.0, -121.5, -121.0])


if __name__ == "__main__":
    if "fetch" in sys.argv:
        collect()
    main()
