"""Draw true-scale survey and gauge context from local gridded evidence."""

import sys
from pathlib import Path

import numpy as np
import shapely as sh
from PIL import Image, ImageDraw, ImageFont
from terrain import TRNFRAC, connected, prepare

INK = "#122c38"
RED = "#c9432d"
GOLD = "#ffbe41"


def text(draw, point, s, size, fill=INK, halo=False):
    draw.text(
        point,
        s,
        font=ImageFont.load_default(size),
        fill=fill,
        stroke_width=2 if halo else 0,
        stroke_fill="#ffffff",
    )


def render(info):
    x, y, traces, sites, masks, _, _ = info
    base = Image.new("RGB", (1380, 876), "#fbfaf6")
    d = ImageDraw.Draw(base)
    text(d, (30, 18), "Turner Cut    /    A single model path crosses an island", 34)
    text(
        d,
        (31, 66),
        "Water wraps both sides of an 18 to 20 hectare island. Two station pins 43 m apart select different low areas.",
        21,
    )
    # Allocate visible map and the two connected components of the zero elevation cut independently.
    cdec, _ = connected(masks["dem_zero"], x, y, sites["CDEC"])
    usgs, _ = connected(masks["dem_zero"], x, y, sites["USGS"])
    field = np.full((len(y), len(x), 3), [229, 225, 213], np.uint8)
    field[cdec] = [241, 184, 155]
    field[usgs] = [93, 170, 195]
    field[masks["mapped"]] = [31, 100, 133]
    basin = Image.fromarray(field)
    inset = basin.crop((370, 267, 470, 347)).resize(
        (500, 400), Image.Resampling.NEAREST
    )
    mapdraw = ImageDraw.Draw(basin)

    def pixel(p):
        return ((p.x - x[0]) / 10, (y[0] - p.y) / 10)

    def zoom(p):
        u, v = pixel(p)
        return ((u - 370 + 0.5) * 5, (v - 267 + 0.5) * 5)

    for n, line in traces.items():
        if n in (172, 173, 174):
            continue
        mapdraw.line([pixel(sh.Point(p)) for p in line.coords], fill="#d3e9e1", width=2)
    for n in (172, 173, 174):
        points = [pixel(sh.Point(p)) for p in traces[n].coords]
        mapdraw.line(points, fill=GOLD, width=4)
        px, py = pixel(traces[n].interpolate(0.44, normalized=True))
        text(mapdraw, (px + 10, py + 9), str(n), 18, INK, True)
    for n, location in (
        (26, (448, 156)),
        (140, (410, 362)),
        (141, (115, 418)),
        (142, (107, 558)),
    ):
        p = {
            26: traces[172].coords[-1],
            140: traces[172].coords[0],
            141: traces[173].coords[0],
            142: traces[174].coords[0],
        }[n]
        u, v = pixel(sh.Point(p))
        mapdraw.ellipse((u - 4, v - 4, u + 4, v + 4), fill=INK)
        mapdraw.line((u, v, location[0] + 12, location[1] + 9), fill=INK, width=1)
        text(mapdraw, location, "Node " + str(n), 16, INK, True)
    mapdraw.line((463, 287, 551, 333), fill=RED, width=2)
    mapdraw.ellipse((458, 282, 468, 292), outline=RED, width=2)
    text(mapdraw, (547, 328), "Island", 19, RED, True)
    mapdraw.rectangle((370, 267, 470, 347), outline=INK, width=2)
    text(mapdraw, (230, 103), "San Joaquin River", 21, INK, True)
    text(mapdraw, (27, 620), "1 km", 18, INK, True)
    mapdraw.rectangle((28, 646, 128, 651), fill=INK)
    text(mapdraw, (735, 16), "N", 16, INK, True)
    mapdraw.polygon([(741, 39), (735, 65), (747, 65)], fill=INK)
    base.paste(basin, (30, 115))
    ins = ImageDraw.Draw(inset)
    ins.line([zoom(sh.Point(p)) for p in traces[172].coords], fill=GOLD, width=5)
    raw = sh.LineString(list(traces[172].coords)[1:-1])
    symbols = [
        (sites["CDEC"], "CDEC", (18, 95), RED),
        (sites["USGS"], "USGS", (34, 320), INK),
        (
            raw.interpolate(TRNFRAC, normalized=True),
            "Without join",
            (309, 237),
            "#563887",
        ),
        (
            traces[172].interpolate(TRNFRAC, normalized=True),
            "With join",
            (340, 34),
            "#563887",
        ),
    ]
    for p, name, label, color in symbols:
        u, v = zoom(p)
        ins.line((u, v, label[0] + 14, label[1] + 10), fill=color, width=2)
        ins.ellipse((u - 6, v - 6, u + 6, v + 6), fill=color, outline="white", width=2)
        text(ins, label, name, 18, color, True)
    text(ins, (405, 345), "100 m", 16, INK, True)
    ins.rectangle((406, 369, 456, 373), fill=INK)
    base.paste(inset, (845, 115))
    text(d, (845, 540), "The 392 m line to the junction changes", 20)
    text(d, (845, 567), "where the same river distance is drawn.", 20)
    for i, (label, color) in enumerate(
        [
            ("Mapped water (OpenStreetMap)", "#1f6485"),
            ("Low terrain linked to the USGS pin", "#5daac3"),
            ("Low terrain linked to the CDEC pin", "#f1b89b"),
            ("Displayed model path toward the river", "#ffbe41"),
        ]
    ):
        row = 613 + i * 36
        d.rectangle((845, row, 868, row + 19), fill=color)
        text(d, (882, row - 2), label, 18)
    text(d, (845, 765), "Mapped water is shown above both terrain layers.", 16)
    text(
        d,
        (31, 813),
        "DWR Delta DEM 4.3  ·  10 m cells  ·  0 m NAVD88  ·  A low surface can be dry behind a levee.",
        18,
    )
    text(
        d,
        (31, 842),
        "© OpenStreetMap contributors via Protomaps  ·  DWR channel geometry  ·  CDEC TRN and USGS 11311300",
        16,
    )
    return base


if __name__ == "__main__":
    render(prepare(Path(sys.argv[1]), Path(sys.argv[2]))).save(sys.argv[3])
