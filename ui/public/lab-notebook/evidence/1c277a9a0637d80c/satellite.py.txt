"""Satellite support check for the 21-day hydraulic replay only."""
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
import hashlib
import json
import sys

import numpy as np
import rasterio
from pyproj import Transformer
from rasterio.windows import Window
from fdmr_plugins.flooded import KX, KY, ground
from stages import REGION

expanded = len(sys.argv) > 2
cache = Path(sys.argv[1])
cache.mkdir(exist_ok=True)
plan = Path(__file__).parent
issued = 1795089600
model = json.loads((plan / "archive.json").read_bytes())
project = Transformer.from_crs(4326, 32610, always_xy=True).transform
inverse = Transformer.from_crs(32610, 4326, always_xy=True).transform


def data(url, path):
    if not path.exists():
        req = Request(url, headers={"User-Agent": "Sturgeon-local-geometry-review"})
        with urlopen(req, timeout=30) as f:
            raw = f.read(25_000_000)
            assert len(raw) < 25_000_000
        path.write_bytes(raw)
    return path.read_bytes()


def cells(ds, b):
    """Assign 20 m pixel centres to the same grid as Block.where."""
    grid = np.flatnonzero(np.isfinite(b.bed))
    dx = b.dx / KX
    dy = b.dx / KY
    xy = np.array([b.where(int(i)) for i in grid])
    x, y = project(xy[:, 0], xy[:, 1])
    rr, cc = rasterio.transform.rowcol(ds.transform, x, y)
    a, c = int(min(rr)-6), int(min(cc)-6)
    w = Window(c, a, int(max(cc)-c+7), int(max(rr)-a+7))
    assert w.col_off >= 0 and w.row_off >= 0 and w.col_off+w.width <= ds.width and w.row_off+w.height <= ds.height
    mask = ds.read(1, window=w)
    row, col = np.indices(mask.shape)
    x, y = ds.window_transform(w) * (col+.5, row+.5)
    lon, lat = inverse(x, y)
    i, j = np.floor((lon - b.lon0) / dx).astype(int), np.floor((lat - b.lat0) / dy).astype(int)
    inside = (i >= 0) & (i < b.nx) & (j >= 0) & (j < b.ny)
    index = i[inside]+b.nx*j[inside]
    v = mask[inside]
    totals = np.bincount(index, minlength=len(b.bed))[grid]
    wet = np.bincount(index, v == 6, minlength=len(b.bed))[grid]
    observed = np.bincount(index, np.isin(v, [4, 5, 6]), minlength=len(b.bed))[grid]
    assert totals.min() > 0
    ok = observed*2 >= totals
    marked = grid[ok & (2*wet > observed)].tolist()
    core = grid[ok & (10*wet >= 9*observed)].tolist()
    return dict(cells=len(grid), enough_clear=int(ok.sum()), omitted=int(sum(~ok)),
                pixel_centres=int(totals.sum()), clear_pixels=int(observed.sum()), water_pixels=int(wet.sum()),
                majority_water=len(marked), core_water=len(core), majority_ids=marked, core_ids=core)


def measure(item):
    name = item["id"]
    url = item["assets"]["scl"]["href"]
    assert url.startswith("https://sentinel-cogs.s3.us-west-2.amazonaws.com/") and name.replace("_","").isalnum()
    path = cache / (name+".tif")
    raw = data(url, path)
    source = dict(item=name, url=url, time=item["properties"]["datetime"],
                  sha256=hashlib.sha256(raw).hexdigest())
    with rasterio.open(path) as ds:
        assert ds.crs.to_epsg() == 32610
        for name, b in ground.load(REGION):
            assert model[name]["volume_max_m3"] == 0
            source[name] = cells(ds, b)
    return source


def when(f):
    return datetime.fromisoformat(f["properties"]["datetime"]).astimezone(timezone.utc).timestamp()


q = ("https://earth-search.aws.element84.com/v1/search?collections=sentinel-2-l2a"
     "&bbox=-121.53,38.20,-121.45,38.25&datetime=2026-11-12T08:00:00Z/2026-12-03T08:00:00Z&limit=100")
catalog = data(q, cache / "items.json")
out = dict(query=q, catalog_sha256=hashlib.sha256(catalog).hexdigest(), unavailable=[], scenes=[])
found = [x for x in json.loads(catalog)["features"] if "_10SFH_" in x["id"]]
for post in [False, True]:
    dates = set()
    for item in sorted(found, key=lambda x:(x["properties"]["eo:cloud_cover"],x["id"])):
        t = when(item)
        day = int(t//86400)
        if day in dates or not model["start"] <= t <= model["end"] or (t>issued) != post:
            continue
        try:
            result = measure(item)
        except OSError as e:
            out["unavailable"].append([item["id"],str(e)[:150]])
            continue
        out["scenes"].append(result)
        dates.add(day)
        print(result["item"], result["new_hope"]["enough_clear"], result["new_hope"]["majority_water"], flush=True)
        if not expanded and len(dates)==2:
            break
if expanded:
    prior = json.loads((plan / "satellite.json").read_bytes())
    previous = {x["item"] for x in prior["scenes"]}
    out["additional_items"] = [x["item"] for x in out["scenes"] if x["item"] not in previous]
    cache = Path(sys.argv[2])
    historic = json.loads((plan.parent / 'water_support_20261230' / 'hull-results.json').read_bytes())
    out["seasonal_only"] = []
    for p in sorted(cache.glob("202?-??.json")):
        scene = next(x for x in json.loads(p.read_bytes())["features"] if x["id"] in str(historic))
        m = measure(scene)
        assert m["sha256"] in str(historic)
        out["seasonal_only"].append(m)
        print(m["item"], m["new_hope"]["enough_clear"], m["new_hope"]["majority_water"], flush=True)

(plan / ("all-scenes.json" if expanded else "satellite.json")).write_text(json.dumps(out,indent=2)+"\n")
