"""Locate Sugar Cut SGA without reading hydrodynamic or instrument outcomes."""
from __future__ import annotations

import argparse
import html
from io import BytesIO
from pathlib import Path
import re
import sys
import time
from urllib.parse import urlencode
from urllib.request import urlopen

import numpy as np
from PIL import Image
import rasterio
from rasterio.windows import Window

HERE = Path(__file__).resolve().parent
SURVEY = HERE.parent / "delta_survey_sections_20261231"
sys.path.insert(0, str(SURVEY))
from aerial_sections import NAIP, USGS
from sections import CRS, DEM, LEVELS, cross_section, digest, locate, read, require, write
from fine_sections import measure

COORD = (-121.421495, 37.792860)
META = "https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=SGA"


def fetch(path, url, image=False):
    with urlopen(url, timeout=30) as f:
        body = f.read(5000001)
    require(0 < len(body) <= 5000000, "unexpected response length")
    if image:
        with Image.open(BytesIO(body)) as im:
            require(im.format == "JPEG" and im.size == (1200, 800), "aerial image")
            im.verify()
    with path.open("xb") as stream:
        stream.write(body)
    return dict(url=url, file=path.name, sha256=digest(path), bytes=len(body), received=int(time.time()))


def select(field, marker):
    rows = []
    for el, line in zip(field["elements"], field["lines"], strict=True):
        poly = np.column_stack(CRS.transform(*np.asarray(line).T))
        if not np.all(np.min(abs(poly - marker), axis=0) <= 5000):
            # Retain long segments passing through the local rectangle.
            if np.any((poly.max(axis=0) < marker - 5000) | (poly.min(axis=0) > marker + 5000)):
                continue
        origin, normal, at, length = locate(poly, marker)
        offset = float(np.linalg.norm(origin - marker))
        rows.append((offset, el["id"], at / length, poly, el))
    rows.sort(key=lambda x: x[:2])
    nearest, code, fraction, line, element = rows[0]
    require(nearest <= 100 < rows[1][0] and code == 183, "ambiguous site")
    require(line[0, 1] < marker[1] < line[-1, 1], "wrong discharge sign")
    require((element["up"], element["down"]) == (149, 58), "network direction")
    ends = {e["id"] for e in field["elements"] if e["down"] == 149}
    require(ends == {194, 820}, "junction")
    return line, dict(channel=code, up=149, down=58, fraction=fraction, offset_m=nearest,
                      approach=sorted(ends), length_m=element["end_m"] - element["start_m"],
                      nearby=[[n, off] for off, n, *_ in rows[:4]])


def survey10m(raster, line, marker):
    require(raster.crs.to_epsg() == 26910 and raster.res == (10., 10.), "raster CRS")
    origin, normal, _, _ = locate(line, marker)
    offset = float((marker - origin) @ normal)
    x = np.arange(-1000., 1001., 2.)
    xy = origin + x[:, None] * normal
    rows = np.floor((raster.bounds.top - xy[:, 1]) / 10).astype(int)
    cols = np.floor((xy[:, 0] - raster.bounds.left) / 10).astype(int)
    require(0 <= rows.min() <= rows.max() < raster.height and 0 <= cols.min() <= cols.max() < raster.width,
            "grid edge")
    tile = Window(cols.min(), rows.min(), np.ptp(cols) + 1, np.ptp(rows) + 1)
    z = raster.read(1, window=tile, masked=True).astype(float).filled(np.nan)
    bed = z[rows - rows.min(), cols - cols.min()]
    cells = rows * raster.width + cols
    return {k: cross_section(x, bed, cells, offset, h) for k, h in LEVELS.items()}


def inspect(cycle, dem, sheets, out):
    out.mkdir(exist_ok=False)
    metadata = out / "SGA.html"
    record = fetch(metadata, META)
    cleaned = " ".join(html.unescape(re.sub("<[^>]*>", " ", metadata.read_text(errors="replace"))).split())
    require(all(s in cleaned for s in ("Station ID SGA", "37.792860", "-121.421495", "NAVD88",
                                       "CFS 20 ( event )", "FEET 1 ( event )", "FT/SEC 21 ( event )",
                                       "uS/cm 100 ( event )")), "station metadata")
    marker = np.array(CRS.transform(*COORD))
    views = {}
    x, y = marker
    query = urlencode(dict(bbox=f"{x-600:.3f},{y-400:.3f},{x+600:.3f},{y+400:.3f}",
                           bboxSR=26910, imageSR=26910, size="1200,800", format="jpg", f="image"), safe=",")
    for name, base in (("naip", NAIP), ("usgs", USGS)):
        views[name] = fetch(out / (name + ".jpg"), base + "?" + query, True)
    lines, registrations = [], {}
    for name, root in (("reference", cycle), ("model", cycle / "versions/ours")):
        path = root / "geometry/delta.json"
        line, row = select(read(path), marker)
        lines.append(line)
        registrations[name] = dict(field=digest(path), **row)
    np.testing.assert_array_equal(*lines)
    require(digest(dem) == DEM, "Delta DEM")
    with rasterio.open("zip://" + str(dem.resolve()) + "!dem_delta_10m_20250312.tif") as ds:
        survey = survey10m(ds, lines[0], marker)
    fine = {}
    for label, subdir in (("initial", "fine-public"), ("supplement", "fine-edge")):
        source = read(SURVEY / "corroboration.json")[label + "_TPP"]["source"]
        path = sheets / subdir / Path(source["url"]).name
        require(digest(path) == source["sha256"], "South Delta terrain")
        with rasterio.open("zip://" + str(path.resolve()) + "!" + source["geotiffs"][0]) as ds:
            fine[label] = dict(source=source, **measure(ds, lines[0], marker))
    result = dict(coordinates=COORD, metadata=record, imagery=views, axes=registrations, terrain=DEM,
                  level_navd88_m=LEVELS, primary=survey, fine=fine)
    write(out / "crossing.json", result)
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("cycle", "dem", "sheets", "out"):
        p.add_argument(arg, type=Path)
    inspect(**vars(p.parse_args()))
