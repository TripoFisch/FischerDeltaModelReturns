"""Check repeated Sentinel-2 mapped water inside two existing Delta pools."""

import calendar
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

import numpy as np
import rasterio as rio
from pyproj import Transformer
from rasterio.features import rasterize, shapes
from rasterio.windows import from_bounds
from scipy.ndimage import binary_erosion, label
from shapely import contains_xy
from shapely.geometry import MultiPoint, mapping, shape
from shapely.ops import transform

here = Path(__file__).resolve().parent
root = here.parents[2]
region = root / "regions/sf-bay-delta/display_water.json"
cache = Path(sys.argv[1]).resolve()
basin = "sf-bay-delta"
source = json.loads((cache / "data" / basin / "delta.json").read_text())
project = Transformer.from_crs(4326, 32610, always_xy=True).transform
back = Transformer.from_crs(32610, 4326, always_xy=True).transform
clearance = "--hull" in sys.argv
pools = {
    p["id"]: np.array([project(*a) for a in p["points"]])
    for p in source["pools"]
    if p["id"] in ["liberty", "mccormack_williamson"]
}
inputs = json.loads((here / "inputs.json").read_text())[basin]
base = json.loads(region.read_text())
base["geojson"]["features"] = [
    f
    for f in base["geojson"]["features"]
    if (f.get("properties") or {}).get("study") != "marsh-water-20261230"
]
base["provenance"].pop("marsh_water", None)


def encode(d):
    return json.dumps(d, separators=(",", ":")).encode()


assert hashlib.sha256(encode(base)).hexdigest() == inputs["map_sha256"]
assert (
    hashlib.sha256((cache / "data" / basin / "delta.json").read_bytes()).hexdigest()
    == inputs["geometry"]["delta"]
)
points = np.vstack(list(pools.values()))
xmin, ymin = 20 * np.floor(points.min(axis=0) / 20) - 60
xmax, ymax = 20 * np.ceil(points.max(axis=0) / 20) + 60
grid = rio.Affine(20, 0, xmin, 0, -20, ymax)
receipt = {}


def cached(url, path):
    if not path.exists():
        req = urllib.request.Request(
            url, headers={"User-Agent": "Sturgeon-local-geometry-review"}
        )
        with urllib.request.urlopen(req, timeout=35) as f:
            raw = f.read(25_000_000)
            assert len(raw) < 25_000_000
        path.write_bytes(raw)
    return path.read_bytes()


def water(year, month):
    last = calendar.monthrange(year, month)[1]
    day = f"{year}-{month:02}"
    q = f"https://earth-search.aws.element84.com/v1/search?collections=sentinel-2-l2a&bbox=-121.7,38.2,-121.44,38.3&datetime={day}-01T00:00:00Z/{day}-{last}T23:59:59Z&limit=100"
    records = json.loads(cached(q, cache / (day + ".json")))["features"]
    scenes = sorted(
        [f for f in records if "_10SFH_" in f["id"]],
        key=lambda f: (f["properties"]["eo:cloud_cover"], f["id"]),
    )
    skipped = []
    for f in scenes:
        key = f["id"]
        url = f["assets"]["scl"]["href"]
        assert (
            url.startswith("https://sentinel-cogs.s3.us-west-2.amazonaws.com/")
            and key.isascii()
            and key.replace("_", "").isalnum()
        )
        path = cache / (key + ".tif")
        try:
            raw = cached(url, path)
        except OSError:
            skipped.append(key)
            continue
        with rio.open(path) as ds:
            assert ds.crs.to_epsg() == 32610
            win = from_bounds(xmin, ymin, xmax, ymax, ds.transform)
            assert ds.window_transform(win) == grid
            a = ds.read(1, window=win)
        receipt[day] = {
            "item": key,
            "time": f["properties"]["datetime"],
            "url": url,
            "sha256": hashlib.sha256(raw).hexdigest(),
            "unavailable": skipped,
        }
        print(day, key, skipped, flush=True)
        return a
    raise RuntimeError(day)


def series(year):
    return np.stack([water(year, m) for m in [2, 3, 7, 9]])


core = binary_erosion(np.all(series(2025) == 6, axis=0), structure=np.ones((3, 3)))
labels, n = label(core)
area = np.bincount(labels.ravel())


def indices(xy):
    return ((ymax - xy[:, 1]) // 20).astype(int), ((xy[:, 0] - xmin) // 20).astype(int)


polys = {}
for name, xy in pools.items():
    hull = MultiPoint(xy).convex_hull
    if clearance:
        hull = hull.buffer(-1)
    ids = [i for i in np.unique(labels[indices(xy)]) if i and area[i] >= 25]
    features = []
    for poly, _ in shapes(
        np.isin(labels, ids).astype("uint8"), mask=np.isin(labels, ids), transform=grid
    ):
        clipped = shape(poly).buffer(0).intersection(hull)
        parts = [clipped] if clipped.geom_type == "Polygon" else list(clipped.geoms)
        for part in parts:
            if part.area >= 25 * 400 and np.any(contains_xy(part, *xy.T)):
                features.append(part)
    polys[name] = features
    print("candidate", name, len(features), sum(x.area for x in features))
from shapely import intersects_xy
from shapely.geometry import box
from shapely.ops import unary_union

# Register the complete candidate mask independently of the check months.
fixed = {k: [mapping(x) for x in v] for k, v in polys.items()}
frozen_hash = hashlib.sha256(encode(fixed)).hexdigest()
confirm = series(2026)
report = {
    "source": "Contains modified Copernicus Sentinel data 2025 and 2026",
    "acquisitions": receipt,
    "mask_utm_sha256": frozen_hash,
    "areas": {},
}
retained = []


def assess(a):
    by_date = []
    for row in a:
        seen = np.isin(row, [4, 5, 6])
        by_date.append(
            {
                "water": int(np.sum(row == 6)),
                "other": int(np.sum(seen & (row != 6))),
                "missing": int(np.sum(~seen)),
            }
        )
    w = sum(t["water"] for t in by_date)
    count = w + sum(t["other"] for t in by_date)
    valid = bool(
        count > a.size / 2
        and w >= count * 0.95
        and all(t["water"] >= 0.9 * (t["water"] + t["other"]) for t in by_date)
    )
    return {"views": by_date, "count": count, "possible": a.size, "pass": valid}


for name, xy in pools.items():
    new = unary_union(polys[name])
    pixels = (
        rasterize(
            [(mapping(x), 1) for x in polys[name]], core.shape, transform=grid
        ).astype(bool)
        if polys[name]
        else np.zeros(core.shape, bool)
    )
    lon, lat = back(*xy.T)
    bounds = box(min(lon), min(lat), max(lon), max(lat))
    prior = np.zeros(len(xy), dtype=bool)
    for feature in base["geojson"]["features"]:
        region_part = shape(feature["geometry"])
        if bounds.intersects(region_part):
            prior |= intersects_xy(region_part, lon, lat)
    new_seeds = contains_xy(new, *xy.T) & ~prior
    i, j = indices(xy[new_seeds])
    seeds = assess(confirm[:, i, j])
    cell = assess(confirm[:, pixels])
    keep = bool(len(i) >= 50 and seeds["pass"] and cell["pass"])
    report["areas"][name] = {
        "prior": int(prior.sum()),
        "added": len(i),
        "candidates": len(polys[name]),
        "m2": round(new.area),
        "seeds": seeds,
        "pixels": cell,
        "keep": keep,
    }
    if clearance:
        report["areas"][name]["new_indices"] = np.flatnonzero(new_seeds).tolist()
    print(name, report["areas"][name])
    if keep:
        retained.append(name)
        for geom in polys[name]:
            geo = transform(back, geom)
            assert geo.is_valid
            base["geojson"]["features"].append(
                {
                    "type": "Feature",
                    "properties": {"study": "marsh-water-20261230", "pool": name},
                    "geometry": mapping(geo),
                }
            )
if retained:
    base["provenance"]["marsh_water"] = {
        "source": "Contains modified Copernicus Sentinel data 2025 and 2026",
        "url": "https://earth-search.aws.element84.com/v1",
        "study": "marsh-water-20261230",
        "method": "Four 2025 scenes with Sentinel-2 SCL 6 and a 20 m interior margin. Four 2026 checks. Static open-water support only.",
        "items": [r["item"] for r in receipt.values()],
    }
    if clearance:
        base["provenance"]["marsh_water"]["projection"] = (
            "marsh-projection-20261230, 1 m inside seed envelope"
        )
report["candidate_map_sha256"] = hashlib.sha256(encode(base)).hexdigest()
(cache / "candidate.json").write_bytes(encode(base))
output = here / ("hull-results.json" if clearance else "marsh-results.json")
if output.exists():
    assert report == json.loads(output.read_bytes()), "Evidence changed"
else:
    output.write_text(json.dumps(report, indent=2) + "\n")
