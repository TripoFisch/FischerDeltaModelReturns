"""The channel mouths under two profile placements in the same terrain."""

import json
import sys
from pathlib import Path

import numpy as np
from passages import OLD
from PIL import Image, ImageDraw, ImageFont
from profile216 import ARMS
from surveys import landscape, positions
from terrain import UTM

INK = "#072f3d"
COLORS = {"264": "#792367", "265": "#a54013", "268": "#173482"}


def stripe(position, axis, width, x, y, wet):
    """Recover contiguous sampled cells and the metric transect limits."""
    east, north = position
    row, col = positions(x, y, east, north)
    nx, ny = -axis[1], axis[0]
    bounds = []
    for sign in (-1, 1):
        offset = 0.0
        for j in range(1, 1 + int(width / 2.5)):
            move = sign * j * 2.5
            if not wet[
                row + round(move * ny / (y[1] - y[0])),
                col + round(move * nx / (x[1] - x[0])),
            ]:
                break
            offset = move
        bounds.append((east + offset * nx, north + offset * ny))
    return bounds


def draw(inputs, folder):
    profiles = json.loads((folder / "sections.json").read_bytes())["mapped"]
    cx, cy = UTM(*json.loads((OLD / "junction.json").read_bytes())["position"])
    x, y, z, _, _, _, lines, water, _, sha = landscape(inputs)
    assert sha == json.loads((OLD / "geometry.json").read_bytes())["receipt"]["water"]
    art = Image.new("RGB", (1490, 1110), "#fbfbf7")
    pen = ImageDraw.Draw(art)

    def text(x0, y0, s, size=21, color=INK):
        pen.text((x0, y0), s, font=ImageFont.load_default(size), fill=color)

    text(32, 18, "Where should we measure the incoming current?", 38)
    text(
        33,
        76,
        "Franks Tract at node 216. Both panels show the same ground. North is up. Darker blue means deeper water.",
        22,
    )
    wet = water & (z < 0.0) & (z > -200)
    base = np.full((*z.shape, 3), [226, 217, 189], np.uint8)
    base[wet] = [187, 221, 228]
    base[wet & (z < -1.5)] = [126, 187, 198]
    base[wet & (z < -3.0)] = [82, 154, 173]
    row, col = positions(x, y, cx, cy)
    size = 68
    k = 10
    top, left = row - size // 2, col - size // 2
    image = Image.fromarray(base[top : top + size, left : left + size]).resize(
        (size * k, size * k), Image.Resampling.NEAREST
    )

    def point(e, n):
        return round((0.5 + (e - x[left]) / (x[1] - x[0])) * k), round(
            (0.5 + (n - y[top]) / (y[1] - y[0])) * k
        )

    for name, x0, title in (
        ("nearest", 32, "Nearest water beside each model line"),
        ("deep", 773, "Deep water beside each model line"),
    ):
        text(x0, 134, title, 26)
        panel = image.copy()
        d = ImageDraw.Draw(panel)
        for n in ARMS:
            pts = [point(*v) for v in lines[int(n)].coords]
            d.line(pts, fill="#faf6d9", width=6)
            d.line(pts, fill="#5b4f41", width=2)
        for n in ARMS:
            arm = profiles[name][n]
            color = COLORS[n]
            for v, section in zip(arm["position_m"], arm["sections"], strict=True):
                ends = stripe(v, arm["axis"], arm["nominal_width_m"], x, y, wet)
                assert (
                    abs(
                        np.linalg.norm(np.subtract(*ends))
                        + 2.5
                        - section["wet_width_m"]
                    )
                    < 1e-6
                )
                pp = [point(*e) for e in ends]
                d.line(pp, fill="white", width=8)
                d.line(pp, fill=color, width=5)
                a, b = point(*v)
                d.ellipse(
                    (a - 7, b - 7, a + 7, b + 7), fill="white", outline=color, width=4
                )
        a, b = point(cx, cy)
        d.line((a - 8, b - 8, a + 8, b + 8), fill=INK, width=5)
        d.line((a - 8, b + 8, a + 8, b - 8), fill=INK, width=5)
        d.line((24, 35, 124, 35), fill=INK, width=5)
        d.text(
            (24, 42),
            "100 m",
            font=ImageFont.load_default(18),
            fill=INK,
            stroke_fill="white",
            stroke_width=2,
        )
        art.paste(panel, (x0, 183))
        for i, n in enumerate(ARMS):
            arm = profiles[name][n]
            a, b = [round(t["area_m2"]) for t in arm["sections"]]
            text(x0 + i * 224, 891, f"{n}   {a} / {b} sq m", 21, COLORS[n])
    text(
        33,
        946,
        "Colored cuts show the sections at the 100 m and 200 m probes. Their wet areas appear in that order. White dots mark probes.",
        21,
    )
    text(
        33,
        985,
        "Thin lines trace the model. The cross marks its dry junction. Both deep probes on 265 fall on the same cell.",
        21,
    )
    text(
        33,
        1057,
        "DWR terrain at 10 m spacing below 0 m NAVD88. Water mapping by © OpenStreetMap contributors via Protomaps.",
        18,
    )
    art.save(folder / "sections.png")


if __name__ == "__main__":
    draw(*map(Path, sys.argv[1:3]))
