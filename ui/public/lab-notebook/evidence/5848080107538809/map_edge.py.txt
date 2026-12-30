"""Draw the competing edge assignments and summarize terrain support."""

import json
import sys
from pathlib import Path

import numpy as np
from edge import make
from PIL import Image, ImageDraw, ImageFont

INK = "#113247"
WATER = "#becdd2"
POOL = "#62a7b0"
DEEP = "#063755"
SHOAL = "#cf6418"
LAND = "#e9e4d4"


def render(inputs, dest):
    geo, (x, y, mapped, pts, _, maps) = make(inputs)
    extra, view = make(inputs, True)
    more = view[-1]
    assert json.loads(json.dumps(geo)) == json.loads(
        (dest / "geometry.json").read_bytes()
    )
    assert json.loads(json.dumps(extra)) == json.loads(
        (dest / "soundings.json").read_bytes()
    )
    maps.update(more)
    audit = {**geo["audit"], **extra["audit"]}
    pic = Image.new("RGB", (1500, 960), "#fafbf8")
    d = ImageDraw.Draw(pic)

    def txt(x, y, s, size=21, color=INK, halo=False):
        d.text(
            (x, y),
            s,
            fill=color,
            font=ImageFont.load_default(size),
            stroke_width=2 if halo else 0,
            stroke_fill="white",
        )

    def rgb(code):
        return tuple(bytes.fromhex(code[1:]))

    txt(34, 21, "Which bed can store mud along Franks Tract?", 39)
    txt(
        35,
        77,
        "The same channel strips give three different answers when the pool gets first or last choice.",
        22,
    )
    x0 = np.mean([p[0] for p in pts])
    y0 = np.mean([p[1] for p in pts])
    i = round((x0 - x[0]) / 10) - 272
    j = round((y[0] - y0) / 10) - 253
    for k, (name, title) in enumerate(
        (
            ("cost", "Pool first"),
            ("sound", "Sounded areas first"),
            ("first", "Channels first"),
        )
    ):
        h = 32 + 485 * k
        w = 465
        txt(h, 131, title, 26)
        pool, _, bank = maps[name]
        arr = np.full((*pool.shape, 3), rgb(LAND), dtype=np.uint8)
        arr[mapped] = rgb(WATER)
        arr[pool] = rgb(POOL)
        arr[bank == 1] = rgb(SHOAL)
        arr[bank == 2] = rgb(DEEP)
        pic.paste(
            Image.fromarray(arr)
            .crop((i, j, i + 560, j + 560))
            .resize((w, w), Image.Resampling.NEAREST),
            (h, 176),
        )
        for xx, yy in pts:
            u = h + ((xx - x[0]) / 10 - i) * w / 560
            v = 176 + ((y[0] - yy) / 10 - j) * w / 560
            if h <= u < h + w and 176 <= v < 176 + w:
                d.ellipse(
                    (u - 5, v - 5, u + 5, v + 5), fill="white", outline=INK, width=2
                )
        d.line((h + 15, 603, h + 98, 603), fill=INK, width=4)
        txt(h + 32, 608, "1 km", 17, halo=True)
        txt(h + 394, 425, "121", 19, halo=True)
        txt(h + 290, 566, "264", 19, halo=True)
        r = audit[name]
        txt(h, 660, "Pool area   " + f"{r['reserved_m2'] / 1e6:.2f} square km", 21)
        for ix, n in enumerate(("121", "264")):
            b = r["branches"][n]
            txt(h, 704 + 38 * ix, "Channel " + n, 20)
            d.rectangle((h + 150, 708 + 38 * ix, h + 383, 726 + 38 * ix), fill=LAND)
            d.rectangle(
                (h + 150, 708 + 38 * ix, h + 150 + b["coverage"] * 233, 726 + 38 * ix),
                fill=DEEP,
            )
            txt(h + 395, 703 + 38 * ix, f"{b['coverage']:.0%}", 20)
    for k, (col, name) in enumerate(
        (
            (POOL, "Pool reservation"),
            (SHOAL, "Shallow bed"),
            (DEEP, "Deep bed"),
            (WATER, "Other water"),
            ("white", "Opening"),
        )
    ):
        a = 33 + k * 285
        d.rectangle((a, 804, a + 25, 827), fill=col, outline=INK, width=1)
        txt(a + 33, 803, name, 20)
    txt(
        32,
        853,
        "Bars show the share of the nominal channel area left after reserving the pool. Uncovered areas are uncertain.",
        22,
    )
    txt(
        32,
        897,
        "North up. DWR terrain at 0 m NAVD88, 2018 acoustic survey, archived paths and mapped water from © OpenStreetMap contributors.",
        18,
    )
    pic.save(dest / "edge.png")


if __name__ == "__main__":
    render(*map(Path, sys.argv[1:3]))
