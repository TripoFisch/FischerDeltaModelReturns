"""Plot assigned ground once and show the first simulated bypass tide."""

import json
import sys
from pathlib import Path

import numpy as np
from connection import WINDOW
from passages import OLD
from perimeter import NAMES, profile
from PIL import Image, ImageDraw, ImageFont
from surveys import landscape

INK = "#092c3a"
COLORS = ["#69236f", "#b24b11", "#205f40", "#29448b"]


def draw(inputs, local, out):
    saved = json.loads((out / "geometry.json").read_bytes())
    _, _, z, _, _, _, _, water, _, sha = landscape(inputs)
    assert sha == json.loads((OLD / "geometry.json").read_bytes())["receipt"]["water"]
    z = z[WINDOW].astype(float)
    wet = np.where(water[WINDOW] & (z < 0) & (z > -200), -z, 0.0)
    paths = [np.array(saved["path_rc"][k]) for k in NAMES]
    info, allocation = profile(paths, wet, 40, saved["manning"])
    assert info == saved["40"]
    art = Image.new("RGB", (1550, 1020), "#fbfbf7")
    pens = ImageDraw.Draw(art)

    def text(x, y, s, size=21, color=INK):
        pens.text((x, y), s, fill=color, font=ImageFont.load_default(size))

    text(33, 20, "Do the two branches reverse together?", 39)
    text(
        34,
        80,
        "Franks Tract. Each colored wet cell belongs to one passage. The model uses fixed inflows and a diagnostic loop.",
        22,
    )
    pixels = np.full((*wet.shape, 3), [230, 222, 200], np.uint8)
    pixels[wet > 0.0] = [173, 211, 222]
    for i, color in enumerate(COLORS):
        pixels[allocation == i] = [int(color[n : n + 2], 16) for n in (1, 3, 5)]
    xy = np.vstack(paths)
    row, col = np.floor((xy.max(axis=0) + xy.min(axis=0)) / 2).astype(int)
    side = 116
    top, left = row - side // 2, col - side // 2
    view = Image.fromarray(pixels[top : top + side, left : left + side]).resize(
        (696, 696), Image.Resampling.NEAREST
    )
    layer = ImageDraw.Draw(view)

    def pos(p):
        return round((p[1] - left + 0.5) * 6), round((p[0] - top + 0.5) * 6)

    for path in paths:
        layer.line([pos(p) for p in path], fill="#fff6df", width=2)
    for i, path in enumerate(paths):
        a, b = pos(path[0])
        layer.ellipse(
            (a - 16, b - 16, a + 16, b + 16), fill="#fbfbf7", outline=INK, width=3
        )
        layer.text(
            (a - 7, b - 12), "ABCD"[i], fill=INK, font=ImageFont.load_default(21)
        )
    layer.line((510, 26, 630, 26), fill=INK, width=5)
    layer.text(
        (511, 37),
        "200 m",
        font=ImageFont.load_default(18),
        fill=INK,
        stroke_fill="white",
        stroke_width=1,
    )
    text(34, 142, "One loop and the 268 entrance", 26)
    art.paste(view, (34, 190))
    text(770, 142, "Water along B to C, first 24 hours", 26)
    text(770, 188, "Positive flows run southwest. Negative flows return northeast.", 20)
    text(770, 228, "Cubic metres per second", 18)
    values = []
    for mode in ("inertia", "steady"):
        with np.load(local / ("10-18-" + mode + ".npz")) as data:
            values.append(data["q"][:288, 1])
    limit = 10.0 * np.ceil(np.max(np.abs(values)) / 10.0)
    x0, x1 = 831, 1499
    y0, y1 = 286, 605

    def py(v):
        return round((y0 + y1) / 2 - (y1 - y0) * v / (2 * limit))

    for v in (-limit, -limit / 2, 0, limit / 2, limit):
        y = py(v)
        pens.line((x0, y, x1, y), fill="#becfce" if v else INK, width=2)
        text(x0 - 55, y - 10, f"{v:g}", 18)
    for tick in range(0, 25, 4):
        x = x0 + (x1 - x0) * tick / 24
        text(x - 8, y1 + 11, str(tick), 17)
    for v, color in zip(values, (COLORS[1], COLORS[3]), strict=True):
        pens.line(
            [(x0 + (i + 1) * (x1 - x0) / 288, py(a)) for i, a in enumerate(v)],
            fill=color,
            width=3,
        )
    text(962, 644, "Hours from Oct 18, 2026 at 08:00 UTC", 18)
    for x, n, c in (
        (820, "Inertia", COLORS[1]),
        (1125, "Instant equilibrium", COLORS[3]),
    ):
        pens.line((x, 712, x + 45, 712), fill=c, width=5)
        text(x + 64, 697, n, 21, c)
    for y, k in enumerate(
        (
            "A meets 268 and the pool. B meets 264.",
            "C meets 265. The southern passage joins B and C.",
            "White lines trace the four inferred paths. North is up.",
        )
    ):
        text(775, 765 + 39 * y, k, 21)
    for x, label, c in zip(
        (35, 397, 758, 1129),
        ("A to B", "B to C, bypass", "C to A", "D to A, entrance"),
        COLORS,
        strict=True,
    ):
        pens.rectangle((x, 919, x + 23, 942), fill=c)
        text(x + 38, 915, label, 21, c)
    text(
        35,
        973,
        "DWR terrain at 10 m spacing and 0 m NAVD88. Shoreline by © OpenStreetMap contributors via Protomaps. Simulated discharges.",
        18,
    )
    art.save(out / "loop.png")


if __name__ == "__main__":
    draw(*map(Path, sys.argv[1:4]))
