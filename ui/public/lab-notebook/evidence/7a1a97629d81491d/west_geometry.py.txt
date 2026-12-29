"""Western Delta gauge support at +1 m NAVD88, before any EC scoring.

Run in bay_hybrid_20261228 with the same RESEARCH and PYTHONPATH as
bay_tidal_reach_20261228, passing the frozen package or its HYDRO tidefile.
Only the channel input table is read from HYDRO. The station names, channel
numbers and historic distances come from the six archived station ledgers.

Looking along the directed channel, positive offset is left. The three
equal-width strips run right to left (0, 1, 2), exactly as in lanes.py.
No coordinate moves the measured series or changes its benchmark position.
"""

import argparse
import hashlib
import json
import tomllib
from pathlib import Path

import h5py
import numpy as np
import rasterio
import shapely as sh
from rasterio.windows import Window, from_bounds
from scipy.ndimage import gaussian_filter1d

from flow_truth import ROOT, TRANSFORM, channels

HERE = Path(__file__).resolve().parent
TIDE = HERE.parent / "bay_tidal_reach_20261228"
OVERLAYS = HERE.parents[2] / "regions/sf-bay-delta/overlays.toml"
CASES = ("aug19", "sep03", "oct03", "oct18", "nov02", "nov19")
CHANNEL = {"ANH": 51, "PCT": 438, "CSE": 436, "PPT": 41}
DATUM = 1.0
STEP = 5.0  # quadrature spacing, not the DEM's 10 m resolution
DEM_SHA = "6cdda568e4d5ecd7d42d3c425a1e108fe487417eb8ca6b13319e967df3c7d06a"
EXTRACT_SHA = "f6688061a9652f22e9724947c50f14d38b72a279355635c71a6ad5d2491c406b"

REPORT = (
    "https://www.waterboards.ca.gov/waterrights/water_issues/programs/drought/"
    "tucp/docs/2022/20221101_cond9_usbr.pdf#page="
)
PLAN = (
    "https://waterboards.ca.gov/waterrights/water_issues/programs/bay_delta/"
    "docs/2026/2026-fnl-bdplan-app-a.pdf#page="
)
TABLE = (
    "https://www.water.ca.gov/-/media/DWR-Website/Web-Pages/Programs/"
    "State-Water-Project/Endangered-Species-Protection/"
    "SFHA-Synthesis-Report-Final-Version.pdf#page=28"
)
MOVE = (
    "https://www.waterboards.ca.gov/waterrights/water_issues/programs/"
    "compliance_monitoring/sacramento_sanjoaquin/docs/2019/port_chicago_64km_update.pdf"
)

# Coordinates always (longitude, latitude). Select the continuous record
# before seeing any terrain, residual or relative distance to the axis.
AGENCY = {
    "ANH": ((-121.8030, 38.01783), "DWR 2026 ANH", TABLE),
    "PCT": ((-121.9999, 38.05679), "DWR 2026 PCT66", TABLE),
    "CSE": ((-121.8501, 38.0740), "DWR 2026 CSE", TABLE),
    "PPT": ((-121.55736, 38.05793), "October 2026 D29 and CEMP GPS", PLAN + "8"),
}
ALTERNATIVES = {
    "ANH": [
        ((-121.802939, 38.017854), "DWR 2022 ANH", REPORT + "21", "continuous"),
        ((-121.80273, 38.01770), "October 2026 D12", PLAN + "7", "continuous"),
        ((-121.8063, 38.01770), "CEMP GPS D12A", REPORT + "196", "continuous"),
        ((-121.8063, 38.02161), "DWR 2022 D12 discrete", REPORT + "21", "discrete"),
    ],
    "PCT": [
        ((-122.02607, 38.05881), "October 2026 PCT64", PLAN + "7", "compliance"),
    ],
    "PPT": [
        ((-121.549973, 38.056296), "DWR 2022 PPT", REPORT + "21", "continuous"),
    ],
}
PROBE = {
    "ANH": "CEMP records upper and bottom probes. The coordinate cannot select a depth.",
    "PCT": "PCT is upper. PCB is lower. PCT64 is a separate compliance location.",
    "CSE": "CSE is a separate program from CLL upper and CVB lower.",
    "PPT": "CEMP D29 lists an upper probe. Mount depth is unknown.",
}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def station_table():
    """Keep the existing distance, even at a reach endpoint."""
    table = {}
    for case in CASES:
        data = json.loads((TIDE / (case + "-flags.json")).read_bytes())
        for site, channel in CHANNEL.items():
            [(name, r)] = [
                (s, row)
                for s, row in data.items()
                if row["site"] == site and row["source"] == "cdec"
            ]
            block = {"name": name, "channel": channel, "x": float(r["x"])}
            if r["channel"] != channel or block != table.setdefault(site, block):
                raise ValueError(f"Review the station support for {site} in {case}")
    return table


def hydraulics(package):
    path = package / "run/output/hist_fc_mss.h5" if package.is_dir() else package
    with h5py.File(path, "r") as f:
        rows = f["hydro/input/channel"][:]
    return {
        int(r["chan_no"]): (float(r["length"]) * 0.3048, float(r["manning"]))
        for r in rows
        if int(r["chan_no"]) in CHANNEL.values()
    }


def terrain(dem, line, width, coords):
    """Read one bounded raster window per reach. Preserve gaps as missing."""
    xy = np.vstack([np.asarray(line.coords), [TRANSFORM(*p) for p in coords]])
    pad = 2 * width + 50
    bounds = [*(xy.min(axis=0) - pad), *(xy.max(axis=0) + pad)]
    window = (
        from_bounds(*bounds, transform=dem.transform).round_offsets().round_lengths()
    )
    window = window.intersection(Window(0, 0, dem.width, dem.height))
    z = dem.read(1, window=window, masked=True, out_dtype="float32").filled(np.nan)
    z[abs(z) >= 200] = np.nan
    transform = ~dem.window_transform(window)

    def sample(points):
        j, i = np.floor(transform * tuple(np.asarray(points).T)).astype(int)
        mask = (i >= 0) & (i < len(z)) & (j >= 0) & (j < z.shape[1])
        zz = z[i.clip(0, len(z) - 1), j.clip(0, z.shape[1] - 1)]
        return np.where(mask, zz, np.nan).astype(float)

    return sample


def headings(line, width):
    """Heading for transects and smoothed central chords for lane curvature.

    These follow survey.curve and survey.shape_at in bay_channel_shapes_20261228.
    Curvature is zero near nodes, where digitised ends can be connection stubs.
    """
    length = line.length
    s = np.linspace(0, length, 1 + max(40, int(length / 5)))
    x, y = sh.get_coordinates(line.interpolate(s)).T
    theta = gaussian_filter1d(
        np.unwrap(np.arctan2(np.diff(y), np.diff(x))),
        min(length / 6, max(20, width * 0.35)) / s[1],
        mode="nearest",
    )
    places = np.linspace(0.025, 0.975, 20) * length
    bearing = np.interp(places, (s[:-1] + s[1:]) / 2, theta)
    s = np.linspace(0, length, 401)
    p = sh.get_coordinates(line.interpolate(s))
    span = int(np.ceil(min(width * 0.55, length * 0.12) / s[1]))
    dx, dy = (p[2 * span :] - p[: -2 * span]).T
    angle = gaussian_filter1d(
        np.unwrap(np.arctan2(dy, dx)),
        min(width * 0.25, length * 0.07) / s[1],
        mode="nearest",
    )
    k = np.interp(s, s[span:-span], np.gradient(angle, s[1]), left=0, right=0)
    return places, bearing, k


def transect(point, left, width, sample, others):
    """First connected wet interval by the axis. Never bridge missing terrain."""
    limit = np.ceil(width / 10) * 20
    d = np.arange(-limit, limit + STEP, STEP)
    coords = point + np.outer(d, left)
    z = sample(coords)
    wet = z < DATUM
    if not wet.any():
        return None, "terrain missing" if np.isnan(z).all() else "no wet sample"
    a = b = int(np.argmin(np.where(wet, abs(d), np.inf)))
    if abs(d[a]) > 0.25 * width:
        return None, "wet interval too far from axis"
    while a > 0 and wet[a - 1]:
        a -= 1
    while b < len(wet) - 1 and wet[b + 1]:
        b += 1
    if a == 0 or b == len(wet) - 1:
        return None, "open edge within twice the nominal width"
    if not np.isfinite(z[[a - 1, b + 1]]).all():
        return None, "missing terrain at wet edge"
    depth = DATUM - z[a : b + 1]
    n = len(depth)

    def shares(q):
        # Split bins straddling a strip boundary, as in survey.section.
        sums = np.interp(np.linspace(0, n, 4), np.arange(n + 1), np.r_[0, q.cumsum()])
        return (np.diff(sums) / sums[-1]).tolist()

    right, left_edge = d[a] - STEP / 2, d[b] + STEP / 2
    cross = sh.LineString(point + np.outer([right, left_edge], left))
    return {
        "width": STEP * n,
        "centre": float((right + left_edge) / 2),
        "right_m": float(right),
        "left_m": float(left_edge),
        "mean": float(depth.mean()),
        "deepest": float(depth.max()),
        "area_m2": float(STEP * depth.sum()),
        "area": shares(depth),
        "conveyance": shares(depth ** (5 / 3)),
        "crossed_channels": sorted(c for c, axis in others if axis.intersects(cross)),
    }, None


def locate(coords, label, source, kind, axes, channel, length, width, sample, others):
    p = np.array(TRANSFORM(*coords))
    pt = sh.Point(p)
    line = axes[channel][1]
    s = float(line.project(pt))
    origin = np.array(line.interpolate(s).coords[0])
    step = np.array(line.interpolate(min(line.length, s + 20)).coords[0])
    step -= np.array(line.interpolate(max(0, s - 20)).coords[0])
    left = np.array([-step[1], step[0]]) / np.linalg.norm(step)
    offset = float((p - origin) @ left)
    distances = sorted((axis.distance(pt), c) for c, (_, axis) in axes.items())
    dist, nearest = distances[0]
    axis_distance = line.distance(pt)
    bed = float(sample(p))
    wet = bool(bed < DATUM)
    local, gap = transect(origin, left, width, sample, others)
    column = None
    if local and wet and local["right_m"] <= offset <= local["left_m"]:
        column = min(2, int(3 * (offset - local["right_m"]) / local["width"]))
    # Check the direct path as well. A wet pixel across a levee can be near
    # this axis but in another waterway. Never snap it to a different channel.
    path = sample(
        np.linspace(origin, p, 1 + max(1, int(np.ceil(axis_distance / STEP))))
    )
    connected = bool((path < DATUM).all())
    eligible = kind == "continuous" and nearest == channel and wet
    flags = []
    if distances[1][0] - dist <= 10:
        flags.append("two nearest axes within one terrain pixel in distance")
    if s == 0 or s == line.length:
        flags.append("projection at endpoint")
    if np.isnan(path).any():
        flags.append("missing terrain on path")
    elif not connected:
        flags.append("dry terrain on path")
    if local and local["crossed_channels"]:
        flags.append("multiple axes on wet transect")
    return {
        "coords": list(coords),
        "label": label,
        "source": source,
        "kind": kind,
        "projected": s / line.length,
        "x": s / line.length * length,
        "axis_m": axis_distance,
        "offset": offset,
        "left": offset > 0,
        "nearest": nearest,
        "nearest_m": dist,
        "same_channel": nearest == channel,
        "neighbors_m": [[c, d] for d, c in distances[:4]],
        "bed": bed if np.isfinite(bed) else None,
        "depth": DATUM - bed if wet else None,
        "wet": wet,
        "connected": connected,
        "column": column,
        "section": local,
        "gap": gap,
        "flags": flags,
        "eligible": eligible,
        "diagnostic_only": not eligible or bool(flags),
    }


def survey(package):
    gauges = station_table()
    overlay = {
        row["site"]: (row["lon"], row["lat"])
        for row in tomllib.loads(OVERLAYS.read_text(encoding="utf-8"))["stations"]
    }
    axes = channels()
    table = hydraulics(package)
    sections = {}
    path = ROOT / "dem.zip"
    if digest(path) != DEM_SHA:
        raise ValueError("Unexpected DWR DEM archive")
    with rasterio.open("zip://" + str(path) + "!dem_delta_10m_20250312.tif") as dem:
        if dem.crs.to_epsg() != 26910 or dem.res != (10, 10):
            raise ValueError("Expected the DWR 10 m UTM zone 10N grid")
        for site, ch in CHANNEL.items():
            row = gauges[site]
            geom, line = axes[ch]
            width = float(geom["width_m"])
            length, manning = table[ch]
            if not (
                length > 0
                and width > 0
                and manning > 0
                and line.length > 0
                and abs(length - geom["end_m"]) < 0.1
                and 0 <= row["x"] <= length
            ):
                raise ValueError(f"Review geometry of {site} on {ch}")
            key = "CLL" if site == "CSE" else site
            pins = [
                (
                    overlay[key],
                    key,
                    "regions/sf-bay-delta/overlays.toml",
                    "continuous" if key == site else "different program",
                ),
                (*AGENCY[site], "continuous"),
                *ALTERNATIVES.get(site, []),
            ]
            sample = terrain(dem, line, width, [p[0] for p in pins])
            others = [
                (c, axis)
                for c, (_, axis) in axes.items()
                if c != ch and axis.distance(line) <= 2 * width + 25
            ]
            places, bearings, curvature = headings(line, width)
            points = sh.get_coordinates(line.interpolate(places))
            records, gaps = zip(
                *[
                    transect(
                        p, np.array([-np.sin(t), np.cos(t)]), width, sample, others
                    )
                    for p, t in zip(points, bearings, strict=True)
                ],
                strict=True,
            )
            count = sum(r is not None for r in records)
            sections[site] = {
                "n": manning,
                "curvature": curvature.tolist(),
                "length": line.length,
                "1": {
                    "channel": ch,
                    "station": site,
                    "title": row["name"],
                    "nominal_length": length,
                    "nominal_width": width,
                    "axis_length": line.length,
                    "fractions": (places / line.length).tolist(),
                    "transects": records,
                    "gaps": gaps,
                    "complete": count,
                    "unambiguous": sum(
                        bool(r) and not r["crossed_channels"] for r in records
                    ),
                },
            }
            locations = []
            for pin in pins:
                item = locate(*pin, axes, ch, length, width, sample, others)
                item["change"] = item["x"] - row["x"]
                item["section_eligible"] = (
                    item["eligible"] and item["column"] is not None and count >= 15
                )
                locations.append(item)
            row.update(
                original=locations[0],
                agency=locations[1],
                alternatives=locations[2:],
                length=length,
                complete=count,
                probe=PROBE[site],
            )
    return gauges, sections


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    args = parser.parse_args()
    gauges, sections = survey(args.package)
    metadata = {
        "datum_m_NAVD88": DATUM,
        "lon_lat": "WGS84. Offsets in metres from directed axis, positive left.",
        "strips": ["right", "centre", "left"],
        "section": "20 normal transects per axis, 5 m integration on a 10 m DEM.",
        "support": "Eligible means continuous, wet and on this reach. Keep flagged cases diagnostic.",
        "probes": [REPORT + "208", "https://www.usbr.gov/mp/cvo/wqrpt.html"],
        "PCT66": MOVE,
        "D29_GPS": REPORT + "196",
        "sha256": {
            "dem.zip": DEM_SHA,
            "extract.zip": EXTRACT_SHA,
            "overlays.toml": digest(OVERLAYS),
            **{c + "-flags.json": digest(TIDE / (c + "-flags.json")) for c in CASES},
        },
    }
    for name, value in (
        ("west-pins", gauges),
        ("sections", sections),
        ("west-geometry-sources", metadata),
    ):
        (HERE / (name + ".json")).write_text(
            json.dumps(value, indent=1, allow_nan=False) + "\n", encoding="utf-8"
        )


if __name__ == "__main__":
    main()
