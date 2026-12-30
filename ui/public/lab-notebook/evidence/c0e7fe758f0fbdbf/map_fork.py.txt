"""Overlay the sampled transects on the independently mapped water and show paired medians."""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from terrain import prepare

INK = "#142d40"
DARK = "#0e4358"
BLUE = "#256684"
ORANGE = "#a14120"


def label(d, p, text, size, color=INK, outline=False):
    d.text(
        p,
        text,
        font=ImageFont.load_default(size),
        fill=color,
        stroke_width=2 if outline else 0,
        stroke_fill="#ffffff",
    )


def draw(info, report):
    x, y, lines, sites, masks, _, _ = info
    canvas = Image.new("RGB", (1450, 830), "#faf8f2")
    d = ImageDraw.Draw(canvas)
    label(
        d,
        (30, 19),
        "Turner Cut    /    The fork reduces the flow error but worsens timing",
        34,
    )
    label(
        d,
        (31, 69),
        "A frequency response test against seven historical periods. No station clock adjustments.",
        20,
    )
    grid = np.full((len(y), len(x), 3), [231, 226, 213], np.uint8)
    grid[masks["mapped"]] = [38, 98, 119]
    basin = (
        Image.fromarray(grid)
        .crop((350, 215, 525, 355))
        .resize((700, 560), Image.Resampling.NEAREST)
    )
    m = ImageDraw.Draw(basin)

    def xy(point):
        u, v = point
        return ((u - x[0]) / 10 - 350 + 0.5) * 4, ((y[0] - v) / 10 - 215 + 0.5) * 4

    geometry = json.loads((report / "paths.json").read_bytes())["dem_zero"]
    m.line([xy(p) for p in lines[172].coords], fill="#b35035", width=3)
    for name, color in (
        ("approach", "#f3f8f8"),
        ("east", "#ffc156"),
        ("west", "#6eedc1"),
    ):
        path = geometry["paths"][name]
        m.line([xy(p) for p in path["trace"]], fill=color, width=5)
        for section in path["sections"]:
            m.line([xy(p) for p in section["endpoints"]], fill=color, width=2)
    point = xy(sites["USGS"].coords[0])
    m.ellipse(
        (point[0] - 6, point[1] - 6, point[0] + 6, point[1] + 6),
        fill=INK,
        outline="#ffffff",
        width=2,
    )
    label(m, (50, 377), "Gauge", 17, INK, True)
    m.line((105, 390, *point), fill=INK, width=2)
    label(m, (267, 214), "West", 19, INK, True)
    label(m, (525, 373), "East", 19, INK, True)
    label(m, (425, 243), "Island", 19, INK, True)
    label(m, (647, 16), "N", 18, INK, True)
    m.polygon([(653, 42), (646, 66), (660, 66)], fill=INK)
    label(m, (568, 493), "200 m", 17, INK, True)
    m.rectangle((570, 518, 650, 522), fill=INK)
    canvas.paste(basin, (30, 119))
    label(d, (30, 694), "Green and gold show the two paths at 0 m NAVD88.", 18)
    label(
        d,
        (30, 721),
        "The red line is the published trace. Short bars mark sections.",
        18,
    )
    label(d, (769, 119), "Turner Cut discharge", 24)
    label(d, (769, 163), "Timing lead, minutes", 20)
    label(d, (769, 414), "Root mean square error, cubic metres per second", 20)
    summary = json.loads((report / "summary.json").read_bytes())
    separate = json.loads((report / "ports.json").read_bytes())["summary"]
    rows = [
        (
            "Original",
            summary["dem_zero_existing_K0"]["network"]["TRN"]["flow"],
            "old_median",
        ),
        (
            "Length only",
            summary["dem_zero_length"]["network"]["TRN"]["flow"],
            "new_median",
        ),
        (
            "Two paths",
            summary["dem_zero_existing_K0"]["network"]["TRN"]["flow"],
            "new_median",
        ),
        (
            "Two outlet levels",
            separate["dem_zero_gradient"]["TRN"]["flow"],
            "new_median",
        ),
    ]
    for metric, y0, limit, color in (
        ("delay_min", 208, 100, ORANGE),
        ("rmse", 460, 50, BLUE),
    ):
        for i, (name, values, field) in enumerate(rows):
            y1 = y0 + i * 44
            val = abs(values[metric][field])
            label(d, (770, y1 - 1), name, 17)
            d.rectangle((950, y1, 1320, y1 + 17), fill="#e8e7e0")
            d.rectangle(
                (950, y1, 950 + val / limit * 370, y1 + 17),
                fill=color if i else "#6b797f",
            )
            label(d, (1335, y1 - 4), f"{val:.2f}", 20)
    label(d, (769, 662), "Shorter bars mean less error. The fork lowers overall", 19)
    label(d, (769, 690), "error, but it worsens timing on every replay.", 19)
    label(
        d,
        (30, 781),
        "DWR 10 m terrain and archived channel geometry   ·   © OpenStreetMap contributors via Protomaps   ·   CDEC discharge",
        17,
    )
    return canvas


if __name__ == "__main__":
    draw(prepare(Path(sys.argv[1]), Path(sys.argv[2])), Path(sys.argv[3])).save(
        sys.argv[4]
    )
