"""Show where dry ground intersects channel 264 and why the bank evidence is incomplete."""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from surveys import landscape

INK = "#152b40"
BASE = "#b43a27"
DEEP = "#04465f"
SHORT = "#ad7206"


def render(inputs, out):
    x, y, z, ch, _, _, lines, mapped, _, sha = landscape(inputs)
    refs = {
        name: json.loads((out / (name + ".json")).read_bytes())
        for name in ("geometry", "deep", "short")
    }
    g = refs["geometry"]
    assert g["receipt"]["water"] == sha
    pic = Image.new("RGB", (1550, 1000), "#f9faf8")
    d = ImageDraw.Draw(pic)

    def text(x0, y0, s, size=19, col=INK, stroke=0):
        d.text(
            (x0, y0),
            s,
            fill=col,
            font=ImageFont.load_default(size),
            stroke_width=stroke,
            stroke_fill="white",
        )

    text(32, 20, "Two parts of channel 264 cross high ground", 40)
    text(
        34,
        81,
        "Southern edge of Franks Tract    /    DWR 10 m terrain at 0 m NAVD88    /    North up",
        23,
    )
    axis = lines[264]
    xx0, yy0, xx1, yy1 = axis.bounds
    left = round((xx0 - x[0] - 315) / 10)
    top = round((y[0] - yy1 - 315) / 10)
    ncol = round((xx1 - xx0 + 630) / 10)
    nrow = round((yy1 - yy0 + 630) / 10)
    mag = min(895 / ncol, 685 / nrow)
    mapw, maph = round(ncol * mag), round(nrow * mag)
    img = np.full((*z.shape, 3), [235, 227, 199], dtype=np.uint8)
    img[mapped] = [203, 207, 191]
    img[mapped & (z < 0.0) & (z > -200)] = [179, 218, 230]
    img[mapped & (z < -1.5) & (z > -200)] = [124, 187, 202]
    img[mapped & (z < -3.0) & (z > -200)] = [77, 156, 181]
    xbase, ybase = 32 + (895 - mapw) // 2, 139 + (685 - maph) // 2
    pic.paste(
        Image.fromarray(img)
        .crop((left, top, left + ncol, top + nrow))
        .resize((mapw, maph), Image.Resampling.NEAREST),
        (xbase, ybase),
    )

    def xy(r, c):
        return round(xbase + (c - left + 0.5) * mag), round(
            ybase + (r - top + 0.5) * mag
        )

    def place(a, b):
        return xy((y[0] - b) / 10, (a - x[0]) / 10)

    for k, col in (("short", SHORT), ("deep", DEEP)):
        meta = refs[k]["routes"]["264"]
        d.line(
            [xy(a, b) for a, b in zip(meta["rows"], meta["cols"], strict=True)],
            fill=col,
            width=4,
        )
    d.line([place(a, b) for a, b in axis.coords], fill=BASE, width=4)
    for i, row in enumerate(g["tables"]["264"]):
        spot = axis.interpolate(row["station"], normalized=True)
        u, v = place(spot.x, spot.y)
        dry = g["crossings"]["264"][i]["zero"]["terrain"]["axis_dry"]
        rad = 13 if dry else 5
        d.ellipse(
            (u - rad, v - rad, u + rad, v + rad),
            fill=BASE if dry else "white",
            outline=INK,
            width=2,
        )
        text(u + 10, v + 10, str(i + 1), 22 if dry else 17, INK, 2)
    for is_end, tag in ((0, "up"), (-1, "down")):
        u, v = place(*axis.coords[is_end])
        text(
            u - 42,
            v - 34 if is_end == 0 else v + 31,
            "Node " + str(ch[264][tag]),
            20,
            INK,
            2,
        )
    d.line(
        (xbase + 22, ybase + 35, xbase + 22 + mag * 50, ybase + 35), fill=INK, width=5
    )
    text(xbase + 28, ybase + 43, "500 m", 17, INK, 2)
    for k, (color, label) in enumerate(
        (
            (BASE, "Archived axis"),
            (DEEP, "Deeper passage"),
            (SHORT, "Shortest wet route"),
        )
    ):
        a = 39 + k * 287
        d.line((a, 866, a + 45, 866), fill=color, width=5)
        text(a + 55, 852, label, 21)
    text(952, 137, "Width at the archived midpoints", 28)
    text(953, 189, "Capped by the first dry bank in DWR terrain", 20)
    text(953, 221, "Each dark tick marks the model's width.", 20)
    start = 1020
    for j, (row, readings) in enumerate(
        zip(g["tables"]["264"], g["crossings"]["264"], strict=True)
    ):
        yp = 290 + 43 * j
        val = readings["zero"]["terrain"]
        ext = row["elevations"]["zero"]["top_m"]
        scale = 0.51
        color = BASE if val["axis_dry"] else INK
        text(962, yp - 11, str(j + 1), 19, color)
        d.rectangle(
            (start, yp - 8, start + scale * val["span_m"], yp + 9), fill="#6baaba"
        )
        pos = start + scale * ext
        d.line((pos, yp - 14, pos, yp + 14), fill=INK, width=4)
        text(
            1405,
            yp - 13,
            (">" if val["censored"] else "") + str(val["span_m"]) + " m",
            19,
            color,
        )
    text(955, 825, "Red numbers mean the midpoint is dry.", 19, BASE)
    text(955, 854, "Large spans can include the flooded tract.", 19)
    text(
        33,
        914,
        "Blue shows mapped water shading darker with depth. Tan or gray marks dry or unmapped cells. Routes are diagnostic.",
        21,
    )
    text(
        33,
        957,
        "Water from © OpenStreetMap contributors via Protomaps. A > marks a lower bound where the transect ran out before a bank.",
        19,
    )
    pic.save(out / "channel.png")


if __name__ == "__main__":
    render(*map(Path, sys.argv[1:3]))
