"""Match Landsat-5 pixel centres and reported cell footprints. No cloud imputation."""

import hashlib
import json
from pathlib import Path

import numpy as np
from pyproj import Transformer
import rasterio
from rasterio.windows import Window
from fdmr_plugins.flooded import ground
from catalog import cache, root, scenes, url

HERE = Path(__file__).parent
REGION = Path("regions/sf-bay-delta")
BLOCK = dict(ground.load(REGION))["new_hope"]
IDS = np.flatnonzero(np.isfinite(BLOCK.bed))
# Freeze the public 2.1.4 Block.where convention, including its constant
# longitude scale. face_points uses a separate latitude-specific conversion.
KX, KY = 87_700.0, 111_000.0


def where(cell):
    return (
        BLOCK.lon0 + (cell % BLOCK.nx + 0.5) * BLOCK.dx / KX,
        BLOCK.lat0 + (cell // BLOCK.nx + 0.5) * BLOCK.dx / KY,
    )


CORNERS = np.array([where(i) for i in IDS])
MISSING = -1


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_pixels(src, margin=9, box=None):
    """For a raster over the real ground, find a small valid window in its own CRS."""
    corners = CORNERS if box is None else np.array(box)
    project = Transformer.from_crs(4326, src.crs, always_xy=True)
    inverse = Transformer.from_crs(src.crs, 4326, always_xy=True)
    x, y = project.transform(corners[:, 0], corners[:, 1])
    rr, cc = rasterio.transform.rowcol(src.transform, x, y)
    a, c = int(min(rr) - margin), int(min(cc) - margin)
    window = Window(c, a, int(max(cc) - c + margin + 1), int(max(rr) - a + margin + 1))
    # A cell partly outside the observed scene is still a complete footprint.
    q = src.read(1, window=window, boundless=True, fill_value=1)
    r, col = np.indices(q.shape)
    x, y = src.window_transform(window) * (col + 0.5, r + 0.5)
    lon, lat = inverse.transform(x, y)
    return lon, lat, q


def labels(item, untied=False):
    path = root / (item["id"] + ".tif")
    with rasterio.open(path) as src:
        assert np.allclose(src.res, [30, 30])
        lon, lat, q = read_pixels(src)
    i = np.floor((lon - BLOCK.lon0) * KX / BLOCK.dx).astype(int)
    j = np.floor((lat - BLOCK.lat0) * KY / BLOCK.dx).astype(int)
    inside = (i >= 0) & (i < BLOCK.nx) & (j >= 0) & (j < BLOCK.ny)
    index = i[inside] + j[inside] * BLOCK.nx
    q = q[inside]
    # Bits 0,1,3,4,5 are fill, dilated cloud, cloud, cloud shadow and snow.
    good = (q & 0b111011) == 0
    water = ((q & 128) != 0) & good

    def count(flags):
        return np.bincount(index, flags, minlength=len(BLOCK.bed))[IDS].astype(int)

    footprint, valid, wet = count(None), count(good), count(water)
    assert footprint.min() > 0 and np.all(wet <= valid)
    ok = valid * 2 >= footprint
    mark = np.where(ok, (wet * 2 > valid).astype(int), MISSING)
    core = np.where(ok, (wet * 10 >= valid * 9).astype(int), MISSING)
    row = dict(
        item=item["id"],
        acquisition=item["properties"]["datetime"],
        sha256=digest(path),
        pixels=int(footprint.sum()),
        clear=int(valid.sum()),
        usable=int(ok.sum()),
        sufficient=bool(10 * ok.sum() >= 9 * len(IDS)),
        water_pixels=int(wet.sum()),
        majority=int((mark == 1).sum()),
        core=int((core == 1).sum()),
    )
    if untied:
        mark[2 * wet == valid] = MISSING
    return row, np.stack((mark, core)).astype(np.int8)


def transitions(a):
    """Dry means positively majority land. 'Not core water' alone is not dry."""
    valid = np.all(a[:, 0] >= 0, axis=0)
    before, wet, after = a[:, 0]
    return dict(
        common=int(valid.sum()),
        unsupported=int((~valid).sum()),
        dry_wet_dry=int(((before == 0) & (wet == 1) & (after == 0)).sum()),
        dry_core_dry=int(((before == 0) & (a[1, 1] == 1) & (after == 0)).sum()),
        dry_wet_wet=int(((before == 0) & (wet == 1) & (after == 1)).sum()),
        dry_dry_dry=int(((before == 0) & (wet == 0) & (after == 0)).sum()),
    )


def main():
    result = dict(
        catalog=url,
        catalog_sha256=digest(cache),
        terrain_sha256=digest(REGION / "ground/new_hope.json"),
        cells=len(IDS),
        scenes=[],
        dates={},
        transitions=None,
    )
    states = {}
    for item in sorted(scenes, key=lambda s: s["properties"]["datetime"]):
        row, values = labels(item)
        result["scenes"].append(row)
        day = row["acquisition"][:10]
        print(day, row["usable"], row["majority"], row["core"])
        if row["sufficient"]:
            assert day not in states
            states[day] = values
    for label, start, end in [
        ("before", "1985-12-01", "1986-02-10"),
        ("after_breach", "1986-02-21", "1986-03-23"),
        ("late", "1986-04-01", "1986-05-31"),
    ]:
        eligible = [day for day in states if start <= day <= end]
        result["dates"][label] = (
            eligible[0 if label == "after_breach" else -1] if eligible else None
        )
    if all(result["dates"].values()):
        result["transitions"] = transitions(
            np.stack([states[k] for k in result["dates"].values()])
        )
    np.savez_compressed(root / "states.npz", **states)
    print(result["dates"], result["transitions"])
    (HERE / "imagery.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
