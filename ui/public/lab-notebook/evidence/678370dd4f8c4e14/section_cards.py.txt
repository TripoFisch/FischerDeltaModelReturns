"""Compare registered intake positions, public station cards and public shoreline axes."""

import html
import json
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import shapely as sh
from cards import CODES, URL
from chainage import UTM, points
from clock_routes import OLD, SUPPORT, VAL, digest, graph, paths, table
from shapely.geometry import shape

PINS = {
    "SSI": "87f3f506fa9af780cbf1df69595d95581f9b80c17203f64b08a5d6818d48d67d",
    "EMM": "80f95c9ebce375c94ff63fbeb579630816b8cebd3c433ec5b10851704e0c85cb",
    "CSE": "d76aee954d9e7986af02b59d2f91ba843917acba329ec846a659014a59de4f39",
}


def card(folder, code):
    p = folder / (code + ".html")
    assert digest(p) == PINS[code]
    plain = " ".join(
        html.unescape(re.sub(r"<[^>]+>", " ", p.read_text(errors="ignore"))).split()
    )
    assert ("Station ID " + code + " ") in plain
    lat, lon = map(
        float,
        re.search(r"Latitude ([-.0-9]+).{1,3}Longitude ([-.0-9]+)", plain).groups(),
    )
    query = r"100 \( event \) \( EL COND \) (.{1,40}?) (\d\d/\d\d/\d{4}) to present"
    source, date = re.search(query, plain).groups()
    return {
        "url": URL + code,
        "sha256": PINS[code],
        "latitude": lat,
        "longitude": lon,
        "event100": source,
        "since": date,
        "timing_words": re.findall(
            r"\b(?:PST|PDT|Pacific|time zone)\b", plain, re.IGNORECASE
        ),
    }


def cross(axis, position, water, radius=3000):
    distance = axis.project(position)
    center = axis.interpolate(distance)

    def xy(s):
        return np.array(axis.interpolate(np.clip(s, 0, axis.length)).coords[0])

    tangent = xy(distance + 25) - xy(distance - 25)
    normal = np.array([-tangent[1], tangent[0]]) / np.linalg.norm(tangent)
    pt = np.array(center.coords[0])
    cut = sh.LineString([pt - normal * radius, pt + normal * radius])
    parts = [
        g
        for g in sh.get_parts(water.intersection(cut))
        if g.geom_type == "LineString" and g.distance(center) < 1.0e-5
    ]
    lateral = float(normal @ (np.array(position.coords[0]) - pt))
    row = {
        "axis_water": bool(water.covers(center)),
        "left_m": lateral,
        "fraction": distance / axis.length,
        "axis_distance_m": position.distance(center),
        "same_segment": None,
        "cross_width_m": None,
        "banks_m": None,
    }
    if parts:
        assert len(parts) == 1
        sides = sorted(float(normal @ (np.array(k) - pt)) for k in parts[0].coords)
        if max(abs(sides[0]), abs(sides[-1])) < radius - 0.01:
            row.update(
                cross_width_m=parts[0].length,
                banks_m=[sides[0], sides[-1]],
                same_segment=sides[0] <= lateral <= sides[-1],
            )
    return row


def survey(folder, file):
    axes, lengths = points(file)
    shore = VAL.parents[1] / "regions/sf-bay-delta/display_water.json"
    src = OLD / "aligned-locations.csv"
    before = {r["site"]: r for r in table(SUPPORT)}
    samples = table(src)
    info = json.loads(shore.read_bytes())
    mapping = sh.transform(
        shape(info["geojson"]["features"][0]["geometry"]), UTM, interleaved=False
    )
    # Each component is valid. Intersecting their overlapping MultiPolygon is undefined.
    parts = sh.get_parts(mapping)
    assert sh.is_valid(parts).all()
    with zipfile.ZipFile(file) as z:
        elements = json.loads(z.read("geometry.json"))["elements"]
    entries = {e["id"]: e for e in elements}
    original = graph(elements, samples)
    alternative = []
    sites = {}
    for r in samples:
        name = r["site"]
        if name not in CODES:
            alternative.append(r)
            continue
        coords = card(folder, name)
        pt = sh.Point(*UTM(coords["longitude"], coords["latitude"]))
        # Include every component within range of the normal transect plus margin.
        water = sh.union_all(
            parts[sh.dwithin(parts, pt, axes[int(r["channel"])].distance(pt) + 3500.0)]
        )
        assert not water.is_empty and water.is_valid
        old = sh.Point(float(r["easting"]), float(r["northing"]))
        past = before[name]
        ch = int(r["channel"])
        assert int(past["channel"]) == ch
        trace = cross(axes[ch], pt, water)
        alternative.append({**r, "fraction": trace["fraction"]})
        nearby = sorted((a.distance(pt), i) for i, a in axes.items())[:4]
        row = {
            "metadata": coords,
            "channel": ch,
            "section": entries[ch],
            "nearest_m_channel": nearby,
            "water": bool(water.covers(pt)),
            "bank_m": pt.distance(water.boundary),
            "mapped_water_m": pt.distance(water),
            "registered_fraction": float(r["fraction"]),
            "registered_distance_m": pt.distance(old),
            "along_m": (trace["fraction"] - float(r["fraction"])) * lengths[ch],
            "cross_section": trace,
            "anchor_distance_m": pt.distance(
                sh.Point(*UTM(float(past["lon"]), float(past["lat"])))
            )
            if past["lon"]
            else None,
        }
        sites[name] = row
    newer = graph(elements, alternative)
    pairs = {}
    for u, v in (("CSE", "SSI"), ("SSI", "EMM"), ("CSE", "EMM")):
        path = paths(original, u)[v]
        alt = paths(newer, u)[v]
        pairs[u + "-" + v] = {"registered_m_path": path, "projection_m_path": alt}
    touching = [r for r in elements if 353 in (r["up"], r["down"])]
    return {
        "inputs": {p.name: digest(p) for p in (file, src, SUPPORT, shore)},
        "stations": sites,
        "junction_353": touching,
        "pairs": pairs,
    }


if __name__ == "__main__":
    print(
        json.dumps(
            survey(Path(sys.argv[1]), Path(sys.argv[2])), indent=1, allow_nan=False
        )
    )
