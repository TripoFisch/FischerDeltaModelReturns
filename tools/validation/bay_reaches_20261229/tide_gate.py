"""Post-breach DWR terrain connected to the dated Dutch Slough waterbody.

Conditional elevations in NAVD88, never reconstruct underwater beds from a
flattened water surface. The width buffer is deliberately high-water.
"""

from dutch_cut import ANCHORS
from dutch_storage import geometry, save, overlap
from dutch_map import HERE, SCR
from dwr_parcel import ft
import rasterio
import numpy as np
from scipy.ndimage import label, generate_binary_structure
import shapely as sh
import json, hashlib
from PIL import Image, ImageDraw, ImageFont
from matplotlib.font_manager import findfont


def profile():
    lines, tr, both, coarse, widths, at, poly = geometry()
    with rasterio.open(SCR / "parcel25.tif") as src:
        z = src.read(1)
        receipt = json.loads((HERE / "dutch-dwr-parcel.json").read_text())
        assert (
            receipt["data_sha"] == hashlib.sha256(z.astype("<f4").tobytes()).hexdigest()
        )
        z = z.astype(float) * ft
        t = src.transform
    assert np.abs(z).max() < 100 and t.a == 2 and t.e == -2
    v, u = np.indices(z.shape)
    e, n = t * (u + 0.5, v + 0.5)
    c, r = (~tr) * (e, n)
    col, row = c.astype(int), r.astype(int)
    assert np.min(col) >= 0 and np.min(row) >= 0
    guard = np.ones_like(z, dtype=bool)
    for k, l in lines.items():
        guard &= ~sh.contains_xy(l[1].buffer(widths[k] / 2 + 10), e, n)
    bins = {key: sh.contains_xy(p, e, n) & guard for key, p in poly.items()}
    marks = {}
    centers = {}
    for k, p in ANCHORS.items():
        x, y = at(*p)
        c, r = (~t) * (x, y)
        i, j = int(r), int(c)
        sample = z[i - 10 : i + 11, j - 10 : j + 11]
        centers[k] = i, j
        marks[k] = dict(
            utm=[x, y],
            center=z[i, j],
            local=np.percentile(sample, [0, 10, 50, 90, 100]).tolist(),
            optical={m: bool(b[row[i, j], col[i, j]]) for m, b in both.items()},
        )
    return z, t, (row, col), bins, centers, marks, both, poly


def fill(z, bins, centers, stage, axes=1):
    components, total = label(z <= stage, generate_binary_structure(2, axes))
    root = components[centers["section"]]
    ok = (components == root) & (root > 0)
    access = [
        k for k, (a, b) in centers.items() if ok[a - 5 : a + 6, b - 5 : b + 6].any()
    ]
    result = dict(
        stage_m=stage,
        adjacency=4 * axes,
        access=access,
        edge=bool(ok[[0, -1]].any() or ok[:, [0, -1]].any()),
    )
    for k, mask in bins.items():
        wet = mask & ok
        result[k] = dict(
            area_m2=int(wet.sum()) * 4,
            volume_above_surface_m3=float(np.sum(stage - z[wet]) * 4),
        )
    return result, ok


def picture(z, centers, bins, layer):
    im = np.zeros((*z.shape, 3), np.uint8)
    for i, col in zip([1, 2, 3], [111, 98, 83]):
        im[:, :, i - 1] = np.clip(col + z * 24, 25, 230)
    im[layer] = [30, 105, 161]
    im[layer & np.logical_or.reduce(list(bins.values()))] = [27, 179, 175]
    pic = Image.fromarray(im).resize((1161, 912))
    draw = ImageDraw.Draw(pic)
    for k, (r, c) in centers.items():
        x, y = 0.6 * c, 0.6 * r
        draw.ellipse((x - 4, y - 4, x + 4, y + 4), outline="#f1e981", width=2)
        draw.text(
            (x, y - 6),
            k,
            fill="white",
            font=ImageFont.truetype(findfont("DejaVu Sans"), 13),
            stroke_width=2,
            stroke_fill="#191c1f",
            anchor="ms",
        )
    pic.save(SCR / "tidal25.png")


def run():
    z, t, rc, bins, centers, marks, both, poly = profile()
    support = overlap(sh.union_all(list(poly.values())))
    areas = {}
    for k, mask in bins.items():
        areas[k] = dict(
            m2=4 * int(mask.sum()),
            lower=np.percentile(z[mask], [1, 10, 50, 90, 99]).tolist(),
            optical_m2={
                name: 4 * int((mask & v[rc]).sum()) for name, v in both.items()
            },
        )
    tables = []
    for s in np.arange(-10, 31):
        for diag in (1, 2):
            r, wet = fill(z, bins, centers, s / 10, diag)
            tables.append(r)
            if s == 15 and diag == 1:
                picture(z, centers, bins, wet)
            if s % 5 == 0 and diag == 1:
                print(
                    s / 10,
                    [r[k]["area_m2"] for k in bins],
                    len(r["access"]),
                    flush=True,
                )
    save(
        "dutch-lidar-connected.json",
        dict(areas=areas, support=support, marks=marks, steps=tables),
    )
    for k, v in marks.items():
        print(
            k,
            np.round(v["center"], 2),
            next((r["stage_m"] for r in tables if k in r["access"]), None),
        )


if __name__ == "__main__":
    run()
