"""Plot the surveyed branch, archive alignment and an example of the actual hydraulic response."""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

INK = "#173748"
ORANGE = "#c94e13"
PURPLE = "#66278a"
GREEN = "#047269"


def draw(work, out):
    with np.load(work / "ground.npz") as src:
        g = dict(src)
    with np.load(work / "support-100.npz") as src:
        region = src["region"]
        touch = src["pool"]
    wet = g["mapped"] & (g["bed"] < 1.5) & (g["bed"] > -200)
    path = g["mapped_meeting_deep"]
    axis = g["axis"]
    img = Image.new("RGB", (1720, 1220), "#faf9f4")
    pen = ImageDraw.Draw(img)

    def text(x, y, s, size=22, color=INK):
        pen.text((x, y), s, fill=color, font=ImageFont.load_default(size))

    text(40, 17, "Franks Tract   /   Can the tide carry the modeled exchange?", 40)
    text(
        41,
        78,
        "A pressure test on surveyed terrain. Both channel endpoints connect separately to the reservoir.",
        24,
    )
    text(40, 146, "Channel 268 and the reservoir", 27)
    canvas = np.full((*wet.shape, 3), [228, 220, 201], np.uint8)
    canvas[wet] = [180, 217, 225]
    canvas[wet & touch] = [105, 183, 152]
    canvas[region] = [28, 92, 150]
    canvas[region & touch] = [194, 102, 154]
    r, c = np.floor(0.5 * (path.max(axis=0) + path.min(axis=0))).astype(int)
    top, left = r - 145, c - 128
    tile = Image.fromarray(canvas[top : top + 290, left : left + 256]).resize(
        (768, 870), Image.Resampling.NEAREST
    )
    layer = ImageDraw.Draw(tile)

    def xy(p):
        return (round((p[1] - left + 0.5) * 3), round((p[0] - top + 0.5) * 3))

    layer.line([xy(p) for p in path], fill="#ffffff", width=4)
    for i in range(0, len(axis) - 4, 9):
        layer.line([xy(p) for p in axis[i : i + 5]], fill="#ffb637", width=5)
    for p, tag in ((path[0], "216 area"), (path[-1], "219"), (g["D"], "D")):
        x, y = xy(p)
        layer.ellipse((x - 7, y - 7, x + 7, y + 7), fill="white", outline=INK, width=2)
        layer.text(
            (x + 11, y - 11),
            tag,
            font=ImageFont.load_default(21),
            fill=INK,
            stroke_width=2,
            stroke_fill="white",
        )
    layer.line((38, 804, 188, 804), fill=INK, width=5)
    layer.text(
        (40, 812),
        "500 m",
        fill=INK,
        font=ImageFont.load_default(20),
        stroke_width=1,
        stroke_fill="white",
    )
    layer.text(
        (581, 29),
        "North ↑",
        fill=INK,
        font=ImageFont.load_default(21),
        stroke_width=1,
        stroke_fill="white",
    )
    img.paste(tile, (40, 194))
    text(
        40, 1079, "White path follows deep water. Gold dashes show the model line.", 20
    )
    text(
        40, 1113, "Blue marks the 100 m corridor. Green marks nearby acoustic bins.", 20
    )
    text(40, 1146, "Pink marks overlap at 1.5 m NAVD88.", 20)

    def grid(x0, x1, y0, y1, xlimit, lo, hi, series, labels, xticks):
        def loc(x, y):
            return x0 + x * (x1 - x0) / xlimit, y1 - (y - lo) * (y1 - y0) / (hi - lo)

        for v in labels:
            x, y = loc(0, v)
            pen.line((x, y, x1, y), fill="#c2d5d6" if v else INK, width=2)
            text(x0 - 55, y - 10, f"{v:g}", 18)
        for x in xticks:
            u, v = loc(x, lo)
            text(u - 8, v + 9, f"{x:g}", 18)
        for x, y, col in series:
            pen.line([loc(a, b) for a, b in zip(x, y, strict=True)], fill=col, width=3)

    text(855, 146, "Bed and water levels, metres NAVD88", 27)
    length = np.r_[0.0, 10 * np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    bed = g["bed"][tuple(path.T)]
    floor = float(2 * np.floor(bed.min() / 2.0))
    grid(
        923,
        1650,
        223,
        490,
        length[-1],
        floor,
        3.0,
        [(length, bed, PURPLE), (length, np.full(len(path), 1.5), GREEN)],
        np.arange(floor, 2.5, 2.0),
        (0, 500, 1000, 1500, 2000, 2500),
    )
    text(872, 547, "Distance from 216 along the reconstructed route in metres", 20)
    text(871, 589, "Surveyed bed on wet path", 20, PURPLE)
    text(1260, 589, "Example stage, 1.5 m", 20, GREEN)
    text(855, 664, "Discharge at 216 toward 219, m³/s", 27)
    with np.load(work / "10-18.npz") as a:
        flow = a["q"][:288, 0]
    with np.load(work / "10-18-series.npz") as a:
        stage = a["potential"][:288, 0]
    limit = 20 * np.ceil(max(abs(np.r_[flow, stage])) / 20)
    t = np.arange(1, 289) / 12
    grid(
        923,
        1650,
        740,
        994,
        24.0,
        -limit,
        limit,
        [(t, flow, INK), (t, stage, ORANGE)],
        np.linspace(-limit, limit, 5),
        (0, 4, 8, 12, 16, 20, 24),
    )
    text(872, 1050, "Hours after October 18 at 08:00 UTC, 2026", 20)
    text(870, 1094, "Archived simulation", 20)
    text(1130, 1094, "100 m terrain with momentum and storage", 20, ORANGE)
    text(
        40,
        1180,
        "DWR 10 m bed grid and 2018 acoustic bins. Shoreline © OpenStreetMap contributors via Protomaps. Both flow curves are simulations.",
        18,
    )
    img.save(out / "branch.png")


if __name__ == "__main__":
    draw(*map(Path, sys.argv[1:3]))
