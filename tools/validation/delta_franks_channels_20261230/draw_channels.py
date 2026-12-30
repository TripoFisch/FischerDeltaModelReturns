"""Draw the branch alternatives and both meeting locations on surveyed terrain."""

import json
import sys
from pathlib import Path

import numpy as np
from connection import ARMS, WINDOW
from passages import OLD
from PIL import Image, ImageDraw, ImageFont
from surveys import landscape, positions

INK = "#0a2b37"
NORTH = "#71185c"
SOUTH = "#a74108"
COST = "#19307c"
COLOR = {"264": NORTH, "265": SOUTH, "268": COST}


def draw(inputs, folder):
    saved = json.loads((folder / "tree.json").read_bytes())
    block = saved["masks"]["mapped"]
    x, y, z, _, _, _, lines, water, _, sha = landscape(inputs)
    assert sha == json.loads((OLD / "geometry.json").read_bytes())["receipt"]["water"]
    sy, sx = WINDOW
    x, y = x[sx], y[sy]
    z, water = z[sy, sx].astype(float), water[sy, sx]
    home = positions(x, y, *saved["center"])
    art = Image.new("RGB", (1530, 1130), "#fbfbf7")
    d = ImageDraw.Draw(art)

    def text(x0, y0, s, size=21, color=INK):
        d.text((x0, y0), s, font=ImageFont.load_default(size), fill=color)

    text(34, 22, "Which waterway connects the three channels?", 40)
    text(
        35,
        83,
        "Franks Tract. The two probes on 264 are separated by dry land. Both panels show the same 10 m terrain, north up.",
        23,
    )
    wet = water & (z < 0) & (z > -200)
    base = np.full((*z.shape, 3), [229, 221, 196], np.uint8)
    base[wet] = [189, 223, 231]
    base[wet & (z <= -1)] = [132, 192, 205]
    base[wet & (z <= -3)] = [82, 153, 174]
    plane = Image.fromarray(base)
    y0 = 190
    span = 700

    def panel(cx, cy, side, knot):
        top, left = round(cy - side / 2), round(cx - side / 2)
        image = plane.crop((left, top, left + side, top + side)).resize(
            (span, span), Image.Resampling.NEAREST
        )
        pen = ImageDraw.Draw(image)
        k = span / side

        def pos(point):
            r, c = point
            return round((c - left + 0.5) * k), round((r - top + 0.5) * k)

        for channel in ARMS:
            line = lines[int(channel)]
            ps = [pos(((y[0] - b) / 10, (a - x[0]) / 10)) for a, b in line.coords]
            pen.line(ps, fill="#faf6d9", width=5)
            pen.line(ps, fill="#64533f", width=2)

        def line(pts, color):
            ps = [pos(p) for p in pts]
            pen.line(ps, fill="white", width=8)
            pen.line(ps, fill=color, width=4)

        def mark(pt, style):
            a, b = pos(pt)
            if style == "probe":
                pen.ellipse(
                    (a - 7, b - 7, a + 7, b + 7), fill="white", outline=INK, width=3
                )
            if style == "bend":
                pen.ellipse(
                    (a - 9, b - 9, a + 9, b + 9), fill=INK, outline="white", width=3
                )
            if style == "corner":
                pen.rectangle(
                    (a - 7, b - 7, a + 7, b + 7), fill="white", outline=INK, width=3
                )
            if style == "home":
                pen.line((a - 9, b - 9, a + 9, b + 9), fill=INK, width=5)
                pen.line((a - 9, b + 9, a + 9, b - 9), fill=INK, width=5)

        start = 23 if knot == 200 else 575
        pen.line((start, 25, start + round(k * knot / 10), 25), fill=INK, width=5)
        pen.text(
            (start, 33),
            f"{knot} m",
            fill=INK,
            font=ImageFont.load_default(19),
            stroke_fill="white",
            stroke_width=2,
        )
        return image, line, mark

    strip = block["strip"]
    paths = [strip["between"][k + "-1"]["path_rc"] for k in ("northeast", "southwest")]
    pts = np.array(paths[0] + paths[1] + [home])
    center = 0.5 * (pts.min(axis=0) + pts.max(axis=0))
    image, line, mark = panel(
        center[1], center[0], int(np.max(np.ptp(pts, axis=0))) + 36, 200
    )
    line(paths[0], NORTH)
    line(paths[1], SOUTH)
    for p in strip["ends"]:
        mark(p, "probe")
    mark(home, "home")
    text(36, 141, "Passages around the land", 28)
    art.paste(image, (36, y0))
    text(36, 917, "Northeast, 370 m", 22, NORTH)
    text(351, 917, "Southwest, 1,543 m", 22, SOUTH)
    text(36, 962, "White dots mark the two wet endpoints. Each route stays", 20)
    text(36, 993, "in water at least one metre deep at 0 m NAVD88.", 20)
    right = block["tests"]["deep-1-end"]
    image, line, mark = panel(home[1], home[0], 79, 100)
    for n, v in right["arms"].items():
        line(v["path_rc"], COLOR[n])
    mark(home, "home")
    mark(right["arms"]["264"]["path_rc"][0], "bend")
    mark(block["tests"]["short-1-end"]["arms"]["264"]["path_rc"][0], "corner")
    text(792, 141, "Paths to the next model junctions", 28)
    art.paste(image, (792, y0))
    for i, n in enumerate(ARMS):
        text(792 + i * 216, 917, "Channel " + n, 22, COLOR[n])
    text(792, 962, "The dot favors deeper routes. The square minimizes length.", 20)
    text(792, 993, "The cross is the archived node. Thin lines show model axes.", 20)
    text(
        36,
        1062,
        "DWR survey below 0 m NAVD88. Darker water is deeper. Shoreline by © OpenStreetMap contributors via Protomaps.",
        19,
    )
    art.save(folder / "routes.png")


if __name__ == "__main__":
    draw(*map(Path, sys.argv[1:3]))
