"""Two independent wet paths and a three-arm depth test at the far endpoint."""

import json
import sys
from pathlib import Path

import numpy as np
from passages import OLD
from PIL import Image, ImageDraw, ImageFont
from surveys import landscape, positions
from terrain import UTM

INK = "#0c2934"
NORTH = "#9e3f0b"
SOUTH = "#163482"
AXIS = "#6c305f"


def draw(inputs, folder):
    results = json.loads((folder / "passages.json").read_text())
    junction = json.loads((folder / "junction_depth.json").read_text())
    previous = json.loads((OLD / "junction.json").read_text())
    x, y, z, _, _, _, lines, water, _, sha = landscape(inputs)
    assert sha == results["water"]
    art = Image.new("RGB", (1540, 998), "#fbfbf7")
    d = ImageDraw.Draw(art)

    def text(x0, y0, s, size=21, c=INK, halo=False):
        d.text(
            (x0, y0),
            s,
            font=ImageFont.load_default(size),
            fill=c,
            stroke_width=2 if halo else 0,
            stroke_fill="white",
        )

    text(33, 20, "Two wet paths around the island on channel 264", 39)
    text(
        34,
        82,
        "The split and the junction farther southwest are separate locations. Both panels show water below 0 m NAVD88.",
        22,
    )
    base = np.full((*z.shape, 3), [226, 217, 189], np.uint8)
    wet = water & (z < 0.0) & (z > -200)
    base[wet] = [187, 221, 228]
    base[wet & (z < -1.5)] = [126, 187, 198]
    base[wet & (z < -3.0)] = [82, 154, 173]
    raster = Image.fromarray(base)

    def panel(x0, y0, cx, cy, side, new, scale):
        row, col = positions(x, y, cx, cy)
        top, left = row - side // 2, col - side // 2
        k = new / side
        plane = raster.crop((left, top, left + side, top + side)).resize(
            (new, new), Image.Resampling.NEAREST
        )
        art.paste(plane, (x0, y0))
        layer = ImageDraw.Draw(plane)

        def local(i, j):
            return round((j - left + 0.5) * k), round((i - top + 0.5) * k)

        def pixel(i, j):
            a, b = local(i, j)
            return a + x0, b + y0

        for n in (264,) if x0 < 400 else (264, 265, 268):
            points = [
                local((y[0] - t) / 10, (s - x[0]) / 10) for s, t in lines[n].coords
            ]
            layer.line(points, fill=AXIS, width=3)
        art.paste(plane, (x0, y0))
        d.line((x0 + 25, y0 + 35, x0 + 25 + scale / 10 * k, y0 + 35), fill=INK, width=5)
        text(x0 + 25, y0 + 41, f"{scale} m", 17, INK, True)
        return pixel

    text(32, 142, "Where the paths separate", 25)
    left = panel(32, 185, 623100.0, 4209400.0, 85, 675, 150)
    for tag, color in (("outer", NORTH), ("main", SOUTH)):
        pts = [left(*v) for v in results["fork"][tag]]
        d.line(pts, fill=color, width=5)
        for u, v in (pts[0], pts[-1]):
            d.ellipse((u - 7, v - 7, u + 7, v + 7), fill="white", outline=INK, width=2)
    text(100, 379, "Route by the pool", 21, NORTH, True)
    text(456, 652, "Deeper route", 21, SOUTH, True)
    text(760, 142, "Where 264 meets 265 and 268 at node 216", 25)
    cx, cy = UTM(*previous["position"])
    right = panel(760, 185, cx, cy, 94, 525, 200)
    through = json.loads((folder / "access.json").read_bytes())["mapped"][0]
    for name, col in (("264-265", NORTH), ("265-268", SOUTH)):
        points = [right(*v) for v in through[name]["route"]]
        d.line(points, fill="white", width=7)
        d.line(points, fill=col, width=4)
    xy = positions(x, y, cx, cy)
    a, b = right(*xy)
    d.line((a - 9, b - 9, a + 9, b + 9), fill=INK, width=5)
    d.line((a - 9, b + 9, a + 9, b - 9), fill=INK, width=5)
    text(a + 16, b - 14, "216", 17, INK, True)
    samples = junction["mapped"][0]["deep"]
    for n, v in samples["points"].items():
        a, b = right(*v)
        d.ellipse((a - 8, b - 8, a + 8, b + 8), fill="white", outline=INK, width=3)
        text(a + 12, b - 18, str(n), 19, INK, True)
    text(1307, 230, "Archived axes", 19, AXIS)
    d.line((1307, 267, 1440, 267), fill=AXIS, width=3)
    text(1307, 310, "Depth", 20)
    for j, (col, s) in enumerate(
        (("#bbdde4", "0 to 1.5 m"), ("#7ebbc6", "1.5 to 3 m"), ("#529aad", "Over 3 m"))
    ):
        q = 350 + 43 * j
        d.rectangle((1307, q, 1335, q + 23), fill=col)
        text(1349, q, s, 18)
    text(1307, 506, "Wet routes", 20)
    text(1307, 541, "264 to 265    857 m", 19, NORTH)
    text(1307, 578, "265 to 268    191 m", 19, SOUTH)
    text(1307, 638, "North up", 19)
    text(760, 736, "The cross marks the archived node on dry ground.", 21)
    text(760, 775, "White dots mark deep samples by each arm. Both routes", 21)
    text(
        760,
        808,
        "stay in at least 1 m of water. The 264 route must go around dry ground.",
        21,
    )
    text(
        32,
        899,
        "The routes describe possible passages through wet terrain. They do not establish the amount of water flowing in each direction.",
        20,
    )
    text(
        32,
        949,
        "DWR terrain at 10 m spacing. Water mapping by © OpenStreetMap contributors via Protomaps.",
        19,
    )
    art.save(folder / "island.png")


if __name__ == "__main__":
    draw(*map(Path, sys.argv[1:3]))
