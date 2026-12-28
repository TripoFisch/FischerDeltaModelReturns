"""Compare the frozen directed axes with mapped water and 10 m DWR elevations."""

import hashlib
import json
import tomllib
import zipfile
from pathlib import Path

import numpy as np
import shapely as sh
import tifffile
from pyproj import Transformer
from scipy.ndimage import gaussian_filter1d
from shapely.geometry import shape

HERE = Path(__file__).resolve().parent
ROOT = Path("incoming/geom")
SITES = {
    "OBI": (106, "Bacon Island"),
    "OH4": (90, "Highway 4"),
    "VCU": (229, "Victoria Canal"),
    "MDM": (144, "Middle River"),
    "HOL": (117, "Holland Cut"),
    "EMM": (495, "Emmaton"),
    "FFFC1": (489, "First Mallard"),
    "RYEC1": (490, "Second Mallard"),
    "CLL": (436, "Collinsville"),
    "PCT": (438, "Port Chicago"),
}
DEM_SHA = "6cdda568e4d5ecd7d42d3c425a1e108fe487417eb8ca6b13319e967df3c7d06a"
ARCHIVE = "f6688061a9652f22e9724947c50f14d38b72a279355635c71a6ad5d2491c406b"
utm = Transformer.from_crs(4326, 26910, always_xy=True).transform
ll = Transformer.from_crs(26910, 4326, always_xy=True).transform


def sha(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def sources():
    assert sha(ROOT / "extract.zip") == ARCHIVE and sha("delta-dem.zip") == DEM_SHA
    with zipfile.ZipFile(ROOT / "extract.zip") as z:
        g = json.loads(z.read("geometry.json"))
    p = json.loads((ROOT / "display_water.json").read_bytes())
    water = shape(p["geojson"]["features"][0]["geometry"])
    sh.prepare(water)
    stations = tomllib.loads((ROOT / "overlays.toml").read_text())["stations"]
    xy = {s["site"]: np.array(utm(s["lon"], s["lat"])) for s in stations}
    nodes = {n["id"]: np.array(utm(n["lon"], n["lat"])) for n in g["nodes"]}
    axes = {}
    for r, line in zip(g["elements"], g["lines"], strict=True):
        if len(line) < 2:
            continue
        a = np.array(utm(*np.array(line).T)).T
        if np.linalg.norm(a[-1] - nodes[r["up"]]) < np.linalg.norm(
            a[0] - nodes[r["up"]]
        ):
            a = a[::-1]
        axes[r["id"]] = (r, sh.LineString(a))
    tif = tifffile.TiffFile("grid.tif").pages[0]
    assert tif.tags["ModelTiepointTag"].value[3:5] == (561975.0, 4297615.0)
    assert tif.tags["ModelPixelScaleTag"].value[:2] == (10.0, 10.0)
    dem = tif.asarray(maxworkers=1)
    return water, xy, axes, dem


def sample(dem, x, y):
    i, j = (
        np.rint((4297610 - y) / 10).astype(int),
        np.rint((x - 561980) / 10).astype(int),
    )
    ok = (i >= 0) & (j >= 0) & (i < dem.shape[0]) & (j < dem.shape[1])
    z = np.where(ok, dem[i.clip(0, len(dem) - 1), j.clip(0, dem.shape[1] - 1)], np.nan)
    return np.where(abs(z) < 200, z, np.nan)


def curve(line, width):
    # Filter the directed heading on a fraction of a channel width.
    # No artificial turns to other branches at the ends.
    s = np.linspace(0, line.length, 1 + max(40, int(line.length / 5)))
    x, y = sh.get_coordinates(line.interpolate(s)).T
    ang = np.unwrap(np.arctan2(np.diff(y), np.diff(x)))
    ds = s[1]
    theta = gaussian_filter1d(
        ang, min(line.length / 6, max(20, width * 0.35)) / ds, mode="nearest"
    )
    return (s[1:] + s[:-1]) / 2, theta, np.gradient(theta, ds)


def turns(theta):
    # Collapse zero crossings smaller than 5 degrees, then require a
    # coherent change of at least 25 degrees for a substantial bend.
    a = np.rad2deg(np.diff(theta))
    groups = np.split(a, np.where(np.diff(np.sign(a)) != 0)[0] + 1)
    events = []
    for g in groups:
        x = float(g.sum())
        if abs(x) < 5:
            continue
        if events and x * events[-1] > 0:
            events[-1] += x
        else:
            events.append(x)
    n = sum(abs(x) >= 25 for x in events)
    return events, ["gentle", "single", "reverse"][min(2, n)]


def section(p, bearing, width, datum, dem, water):
    # A single connected section normal to the line. Do not count an
    # adjacent slough or low polder on the far side of a levee.
    d = np.arange(-np.ceil(width / 10) * 20, np.ceil(width / 10) * 20 + 5, 5)
    x, y = p[:, None] + np.array([-np.sin(bearing), np.cos(bearing)])[:, None] * d
    z = sample(dem, x, y)
    wet = np.isfinite(z) & (z < datum)
    if not wet.any():
        return None
    k = int(np.argmin(np.where(wet, abs(d), np.inf)))
    if abs(d[k]) > width * 0.25:
        return None
    a = b = k
    while a > 0 and wet[a - 1]:
        a -= 1
    while b < len(d) - 1 and wet[b + 1]:
        b += 1
    if a == 0 or b == len(d) - 1 or not np.isfinite(z[[a - 1, b + 1]]).all():
        return None
    depth = datum - z[a : b + 1].astype(float)
    n = len(depth)
    w = 5 * n

    # Integrate piecewise constant depth over equal horizontal thirds,
    # retaining fractional bins on narrow transects.
    def integral(q):
        return np.diff(
            np.interp(np.linspace(0, n, 4), np.arange(n + 1), np.r_[0, q.cumsum()])
        )

    A = integral(depth)
    K = integral(depth ** (5 / 3))
    return {
        "width": w,
        "mean": float(depth.mean()),
        "deepest": float(depth.max()),
        "centre": float((d[b] + d[a]) / 2),
        "coverage": float(
            np.mean(sh.contains_xy(water, *ll(x[a : b + 1], y[a : b + 1])))
        ),
        "area": (A / A.sum()).tolist(),
        "conveyance": (K / K.sum()).tolist(),
    }


def inspect(inputs, site, datum=1.0):
    water, xy, axes, dem = inputs
    ch, name = SITES[site]
    rec, line = axes[ch]
    width = rec["width_m"]
    s, theta, k = curve(line, width)
    turns_deg, kind = turns(theta)
    stations = np.linspace(0.025, 0.975, 20) * line.length
    points = sh.get_coordinates(line.interpolate(stations))
    cross = [
        section(p, t, width, datum, dem, water)
        for p, t in zip(points, np.interp(stations, s, theta))
    ]
    near = [
        i
        for i, (r, _) in axes.items()
        if i != ch and {r["up"], r["down"]}.intersection([rec["up"], rec["down"]])
    ]
    return {
        "channel": ch,
        "station": site,
        "title": name,
        "axis_length": line.length,
        "nominal_length": rec["end_m"],
        "nominal_width": width,
        "station_offset": line.distance(sh.Point(xy[site])),
        "station_fraction": line.project(sh.Point(xy[site]), normalized=True),
        "axis_in_water": float(np.mean(sh.contains_xy(water, *ll(*points.T)))),
        "station_in_water": bool(sh.contains_xy(water, *ll(*xy[site]))),
        "neighbours": near,
        "vertices": len(line.coords),
        "turns_deg": turns_deg,
        "kind": kind,
        "transects": cross,
        "k_m_inv": np.interp(stations, s, k).tolist(),
    }


def load_sections():
    import os

    from fdmr_plugins.dsm2 import network, output

    data = Path(os.environ["DWR_HISTORICAL_RUN"])
    net, _ = network.read(output.tidefile(data), 0, 1)
    profiles = {}
    for name, (ch, _) in SITES.items():
        j = net.channel_ids.index(ch)
        _u, _v, _length, n, sections = net.channels[j]

        def median_width(z, sections=sections):
            return float(np.median([np.interp(z, h, w) for h, w, _ in sections]))

        profiles[name] = {
            "n": n,
            "count": len(sections),
            "width_native_zero": median_width(0),
            "width_native_one": median_width(1),
        }
    return profiles


def shape_at(site, db):
    r, line = db[2][SITES[site][0]]
    w = r["width_m"]
    # Headings spanning less than one third of a channel width near a
    # node can be connection stubs. Use central chords for the model.
    s = np.linspace(0, line.length, 401)
    x = sh.get_coordinates(line.interpolate(s))
    span = int(np.ceil(min(w * 0.55, line.length * 0.12) / s[1]))
    delta = x[2 * span :] - x[: -2 * span]
    angle = np.unwrap(np.arctan2(delta[:, 1], delta[:, 0]))
    theta = gaussian_filter1d(
        angle, min(w * 0.25, line.length * 0.07) / s[1], mode="nearest"
    )
    k = np.gradient(theta, s[1])
    pos = s[span:-span]
    deg, kind = turns(theta)
    k = np.interp(s, pos, k, left=0, right=0)
    points = sh.get_coordinates(
        line.interpolate(np.linspace(0.025, 0.975, 20) * line.length)
    )
    z = sample(db[-1], *points.T)
    return {
        "classification": kind,
        "degrees": deg,
        "axis_below_zero": int((z < 0).sum()),
        "axis_below_one": int((z < 1).sum()),
        "curvature": k.tolist(),
        "length": float(line.length),
    }


if __name__ == "__main__":
    db = sources()
    raw = load_sections()
    for name in SITES:
        raw[name].update(shape_at(name, db))
        for h in (0, 1):
            raw[name][str(h)] = inspect(db, name, h)
        print(
            name,
            [round(x) for x in raw[name]["degrees"]],
            raw[name]["classification"],
            raw[name]["count"],
            round(raw[name]["width_native_zero"]),
        )
    (HERE / "sections.json").write_text(
        json.dumps(raw, indent=1, allow_nan=False) + "\n"
    )
