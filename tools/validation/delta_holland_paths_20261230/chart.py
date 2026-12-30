"""Render mapped water, bed elevations and the paired source audit."""

import json
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from surveys import UTM, landscape

PALETTE = {
    120: "#d96d12",
    121: "#a02359",
    264: "#674aa1",
    "franks_tract": "#14775f",
    117: "#0d2a37",
}
INK = PALETTE[117]


def draw(inputs, folder):
    x, y, z, _ch, p, _pp, lines, mapped, _origin, _ = landscape(inputs)
    results = json.loads((folder / "results.json").read_bytes())
    with ZipFile(inputs / "extract.zip") as zf:
        g = json.loads(zf.read("geometry.json"))
    nodes = {n["id"]: UTM(n["lon"], n["lat"]) for n in g["nodes"]}
    sheet = Image.new("RGB", (1370, 944), "#f7f7f3")
    d = ImageDraw.Draw(sheet)

    def text(pos, s, size=20, color=INK, halo=False):
        d.text(
            pos,
            s,
            font=ImageFont.load_default(size),
            fill=color,
            stroke_width=2 if halo else 0,
            stroke_fill="white",
        )

    text((30, 17), "Where does the sediment entering Holland Cut come from?", 39)
    text(
        (31, 72),
        "Sturgeon simulation   /   Water and sediment routed to channel 117 through junction 102   /   2026",
        21,
    )
    base = np.full((*z.shape, 3), [228, 226, 211], dtype=np.uint8)
    for cut, c in [
        (200, [204, 231, 228]),
        (-1, [152, 203, 210]),
        (-3, [70, 150, 183]),
        (-6, [24, 95, 125]),
    ]:
        base[mapped & (z < cut) & (abs(z) < 200)] = c
    left, top = round((619100 - x[0]) / 10), round((y[0] - 4214600) / 10)
    sheet.paste(
        Image.fromarray(base).crop((left, top, left + 740, top + 750)), (30, 125)
    )

    def project(a, b):
        return 30 + round((a - x[0]) / 10) - left, 125 + round((y[0] - b) / 10) - top

    for n in (264, 120, 121, 117):
        path = [project(a, b) for a, b in lines[n].coords]
        d.line(path, fill="white", width=6)
        d.line(path, fill=PALETTE[n], width=4)
        u, v = path[len(path) // 2]
        dx, dy = {264: (-18, 21), 120: (12, 0), 121: (-52, -2), 117: (30, 90)}[n]
        text((u + dx, v + dy), str(n), 21, PALETTE[n], True)
    for n in p["nodes"]:
        u, v = project(*nodes[n])
        c = PALETTE["franks_tract"]
        d.ellipse((u - 7, v - 7, u + 7, v + 7), fill=c, outline="white", width=2)
        if n in (102, 216, 232):
            text((u + 10, v - 9), str(n), 20, c, True)
    text((232, 412), "Franks Tract", 29, PALETTE["franks_tract"], True)
    text((397, 804), "Holland Cut", 20, INK, True)
    d.line((63, 821, 163, 821), fill=INK, width=5)
    text((82, 830), "1 km", 17)
    text((50, 143), "North up", 17, INK, True)
    text((805, 129), "Share of gross arrivals", 29)
    text((806, 174), "Water", 20)
    text((1060, 174), "Suspended sediment", 20)
    for i, tag in enumerate((121, "franks_tract", 264, 120)):
        cy = 223 + 123 * i
        label = "Franks Tract opening" if isinstance(tag, str) else f"Channel {tag}"
        text((805, cy), label, 23, PALETTE[tag])
        for j, key in enumerate(("volume_share", "mass_share")):
            values = [
                rec["flux"]["full"]["node"][str(tag)][key] * 100
                for rec in results.values()
            ]
            xx = 806 + j * 254
            amount = np.mean(values)
            d.rectangle((xx, cy + 34, xx + 202, cy + 47), fill="#ddddda")
            d.rectangle((xx, cy + 34, xx + amount * 3, cy + 47), fill=PALETTE[tag])
            text((xx, cy + 56), f"{min(values):.1f} to {max(values):.1f}%", 20)
    text((806, 737), "The bars average three periods equally.", 22)
    text((806, 774), "Ranges show how much the share varied.", 22)
    text((806, 812), "Material can pass this point repeatedly.", 22)
    text(
        (32, 894),
        "Colored traces show model paths. Darker blue shows deeper mapped water. Green dots mark Franks Tract openings.",
        20,
    )
    sheet.save(folder / "junction.png")


if __name__ == "__main__":
    draw(*map(Path, sys.argv[1:3]))
