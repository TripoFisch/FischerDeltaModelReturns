"""Independent route and station controls at Dutch Slough and Big Break."""

import json, csv
import numpy as np
import habitat
from habitat import (
    XY,
    sg,
    rasterio,
    terrain,
    Image,
    ImageDraw,
    ImageFont,
    SCENES,
    observe,
    record,
)
from scipy.ndimage import distance_transform_edt
from matplotlib.font_manager import findfont
from sherman import SCR, HERE, save
from marsh_scenes import FOLDER

ROUTES = (215, 260, 274, 275, 273, 271)
SITES = {
    "DWR 2019": (-121.671, 38.013),
    "USGS flow": (-121.667731090825, 38.0135326217552),
}


def source():
    habitat.ROOT = FOLDER
    habitat.ROUTES = ROUTES
    lines = habitat.geometry()
    receipt = json.loads((FOLDER / "scenes.json").read_text())
    a, b = [receipt["selected"][name]["transform"] for name in SCENES]
    assert a == b
    tr = rasterio.Affine(*a[:6])
    scenes = [observe(name, receipt) for name in SCENES]
    dem = terrain(scenes[0][0].shape, tr)
    valid = scenes[0][0] & scenes[1][0]
    masks = {key: m & scenes[1][1][key] & valid for key, m in scenes[0][1].items()}
    return lines, scenes, tr, masks, dem


def sites(line):
    active = next(
        r
        for r in csv.DictReader((HERE / "aligned-locations.csv").open())
        if r["site"] == "DSJ"
    )
    p = line.interpolate(float(active["fraction"]), normalized=True)
    assert (
        p.distance(sg.Point(float(active["easting"]), float(active["northing"]))) < 0.05
    )
    return {"model": p, **{k: sg.Point(*XY.transform(*v)) for k, v in SITES.items()}}


def screenshot(img, file, caption, linepix, marks, style):
    pic = Image.fromarray(img)
    p = ImageDraw.Draw(pic)
    font = ImageFont.truetype(findfont("DejaVu Sans"), 15)

    def title(x, y, s, ink="white", anchor="mm"):
        p.text(
            (x, y),
            str(s),
            font=font,
            fill=ink,
            anchor=anchor,
            stroke_width=2,
            stroke_fill="black",
        )

    if style:
        for n, coords in linepix.items():
            p.line(coords, fill=("#bff9f8" if n != 274 else "#ffe66d"), width=1)
            x, y = coords[len(coords) // 3]
            title(x, y - 17, n)
        for (key, (x, y)), (dx, dy) in zip(
            marks.items(), [(0, 64), (-58, -52), (60, -45)]
        ):
            p.ellipse((x - 4, y - 4, x + 4, y + 4), fill="#ffad3c", outline="#0c0c0d")
            p.line(((x, y), (x + dx, y + dy)), fill="#fce4a9")
            title(x + dx, y + dy, key, "#fff6b0")
    title(12, 21, caption, anchor="lm")
    title(
        12,
        pic.height - 21,
        "Copernicus Sentinel-2 2025  |  UTM 10N  |  10 m pixels  |  1 km",
        anchor="lm",
    )
    p.line([(475, pic.height - 21), (575, pic.height - 21)], fill="white", width=3)
    pic.save(SCR / (file + ".png"))


def run():
    lines, scenes, tr, masks, z = source()
    wet = masks["positive"]
    distance = distance_transform_edt(~wet) * 10.0
    routes = {}
    linepix = {}
    for k, (r, line) in lines.items():
        coords = [
            (~tr) * line.interpolate(t).coords[0] for t in np.arange(5, line.length, 10)
        ]
        linepix[k] = coords
        cols, rows = np.floor(coords).astype(int).T
        assert (
            rows.min() >= 0
            and rows.max() < z.shape[0]
            and cols.min() >= 0
            and cols.max() < z.shape[1]
        )
        water = wet[rows, cols]
        routes[k] = dict(
            up=r["up"],
            down=r["down"],
            axis_m=line.length,
            model_m=r["end_m"],
            width_m=r["width_m"],
            open_water={p: float(m[rows, cols].mean()) for p, m in masks.items()},
            elevation_m=np.nanquantile(z[rows, cols], [0.1, 0.5, 0.9]).tolist(),
            max_gap_m=10 * habitat.longest_gap(water),
            distance_m=distance[rows, cols].max(),
        )
    values = {}
    pixels = {}
    line = lines[274][1]
    loc = sites(line)
    for name, point in loc.items():
        x, y = (~tr) * point.coords[0]
        pixels[name] = x, y
        values[name] = dict(
            pixel=[x, y],
            offset_m=point.distance(line),
            fraction=line.project(point, normalized=True),
            distance_from_sampler_m=point.distance(loc["model"]),
            nearest_open_m=distance[int(y), int(x)],
            bed_m=float(z[int(y), int(x)]),
        )
    save("dutch-paths.json", dict(lines=routes, sites=values))
    for label, s, caption, show in [
        (
            "dutchmap",
            scenes[0][2],
            "Dutch Slough and Big Break   |   18 August   |   Model centerlines and station references",
            True,
        ),
        (
            "dutchview",
            scenes[1][2],
            "Jersey Island   |   1 August   |   Visible spectrum",
            False,
        ),
    ]:
        screenshot(s, label, caption, linepix, pixels, show)
    print(values)


if __name__ == "__main__":
    run()
