"""Map all wet pixels alongside the pressure field, without implying observed stage."""

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


def plot(work, out):
    with np.load(work / "aperture.npz") as d:
        wet = d["wet"]
        head = d["head"]
        path = d["path"]
    art = Image.new("RGB", (1480, 1000), "#faf9f5")
    draw = ImageDraw.Draw(art)

    def text(x, y, s, size=22, color="#143743"):
        draw.text((x, y), s, fill=color, font=ImageFont.load_default(size))

    text(32, 20, "How much water can pass through the 268 entrance?", 35)
    text(
        32,
        84,
        "Franks Tract. A unit pressure difference drives flow over the bed. The currents can choose any connected wet route.",
        21,
    )
    text(32, 138, "Depth below 0 m NAVD88", 25)
    text(767, 138, "Relative water level under the test", 25)
    rr, cc = np.where(np.isfinite(head))
    n = max(64, int(np.ptp(rr)) + 11, int(np.ptp(cc)) + 11)
    size = 650
    top, left = (rr.min() + rr.max() - n) // 2, (cc.min() + cc.max() - n) // 2
    assert top >= 0 and left >= 0

    def pixel(p):
        return int((p[1] - left + 0.5) * size / n), int((p[0] - top + 0.5) * size / n)

    for x, v, label, start, stop, lo, hi in (
        (38, wet / 4.0, "Bed depth", 0, 4, [164, 220, 224], [13, 51, 120]),
        (774, head, "Head", 0, 1, [27, 66, 108], [237, 129, 38]),
    ):
        valid = (wet > 0) & np.isfinite(v)
        c = np.full((*v.shape, 3), [224, 217, 199], np.uint8)
        c[wet > 0] = [202, 219, 220]
        f = np.clip(v[valid], 0, 1)[:, None]
        c[valid] = f * np.array(hi) + (1.0 - f) * np.array(lo)
        tile = Image.fromarray(c[top : top + n, left : left + n]).resize(
            (size, size), Image.Resampling.NEAREST
        )
        pens = ImageDraw.Draw(tile)
        if x == 38:
            pens.line([pixel(t) for t in path], fill="#ffdd74", width=3)
        for t, k in ((path[0], "D"), (path[-1], "A")):
            a, b = pixel(t)
            pens.ellipse(
                (a - 14, b - 14, a + 14, b + 14),
                fill="white",
                outline="#143743",
                width=3,
            )
            pens.text(
                (a - 7, b - 11), k, fill="#143743", font=ImageFont.load_default(18)
            )
        pens.line((28, 33, 28 + 10 * size / n, 33), fill="#143743", width=4)
        pens.text(
            (28, 42),
            "100 m",
            fill="#143743",
            font=ImageFont.load_default(18),
            stroke_width=2,
            stroke_fill="white",
        )
        art.paste(tile, (x, 184))
        for i in range(500):
            rgb = tuple(
                (np.array(hi) * i / 499 + np.array(lo) * (1.0 - i / 499)).astype(int)
            )
            draw.line((x + 68 + i, 859, x + 68 + i, 883), fill=rgb)
        text(x, 857, "0 m" if x == 38 else "0", 18)
        text(x + 580, 857, "4 m +" if x == 38 else "1", 18)
    text(
        36,
        910,
        "The yellow line shows the 326 m route. North is up. The right panel uses a 100 m lateral limit and connected 20 m end bands.",
        20,
    )
    text(
        36,
        952,
        "DWR terrain at 10 m. Shoreline by © OpenStreetMap contributors via Protomaps. These levels are a hydraulic test, not observations.",
        18,
    )
    art.save(out / "pressure.png")


if __name__ == "__main__":
    plot(*map(Path, sys.argv[1:3]))
