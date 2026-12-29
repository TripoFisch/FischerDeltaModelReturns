"""Resolve the actual bank-divided control volume at the San Joaquin fork."""

from habitat import ROOT, SCENES, XY, terrain, observe, json, np, rasterio, IN
import zipfile
from shapely.geometry import LineString
from scipy.ndimage import label
from sherman import save
from pathlib import Path


def gate():
    intake = json.loads((ROOT / "scenes.json").read_text())
    tr = rasterio.Affine(*intake["selected"][SCENES[0]]["transform"][:6])
    a, b = (observe(n, intake) for n in SCENES)
    valid = a[0] & b[0]
    wet = a[1]["positive"] & b[1]["positive"] & valid
    x, y = (~tr) * XY.transform(-121.76356, 38.02845)
    i, j = round(y), round(x)
    z = terrain(valid.shape, tr)
    return wet, z, a[2], i, j


def vectors():
    with zipfile.ZipFile(IN / "extract.zip") as f:
        x = json.loads(f.read("geometry.json"))
    ans = {}
    for e, l in zip(x["elements"], x["lines"], strict=True):
        k = e["id"]
        if k not in (50, 51, 283, 284):
            continue
        if e["down"] == 461:
            l = l[::-1]
        else:
            assert e["up"] == 461
        line = LineString(list(zip(*XY.transform(*zip(*l)))))
        ans[k] = {}
        for d in (100, 400, 1000):
            v = np.array(line.interpolate(d).coords[0]) - line.coords[0]
            ans[k][d] = (v / np.linalg.norm(v)).tolist()
    return ans


def extents(mask):
    idx = np.flatnonzero(mask)
    return [
        (int(a[0]), int(a[-1]))
        for a in np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1)
        if len(a) > 0
    ]


if __name__ == "__main__":
    wet, z, rgb, i, j = gate()
    from PIL import Image, ImageDraw
    from matplotlib.font_manager import findfont
    from PIL import ImageFont

    m = np.s_[i - 80 : i + 180, j - 160 : j + 160]
    colors = np.where(wet[m][..., None], np.array([0, 48, 76]), rgb[m])
    im = Image.fromarray(np.uint8(colors)).resize(
        (960, 780), resample=Image.Resampling.NEAREST
    )
    p = ImageDraw.Draw(im)
    font = ImageFont.truetype(findfont("DejaVu Sans"), 13)
    for x in range(-140, 151, 20):
        for y in range(-160, 71, 20):
            a, b = 3 * (160 + x), 3 * (80 - y)
            p.ellipse([a - 1, b - 1, a + 1, b + 1], fill="yellow")
            if x == -140 or y == 60:
                p.text(
                    (a - 12, b + 3),
                    str((x if y == 60 else y) * 10),
                    fill="white",
                    font=font,
                    stroke_width=1,
                    stroke_fill="black",
                )
    im.save(ROOT / "shore-gates.png")
    save("tangents.json", vectors())
    for x in [-110, -95, -80, -60, -40, -20, 0, 20, 80, 110]:
        print(
            x * 10,
            [
                (800 - a * 10, 800 - b * 10)
                for a, b in extents(wet[i - 80 : i + 180, j + x])
            ],
        )
