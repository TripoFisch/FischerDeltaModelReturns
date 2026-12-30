"""Map plan fractions and compare the shallow share of water, flow and retained mud."""

import json
import sys
from pathlib import Path

import numpy as np
from forms import bands
from PIL import Image, ImageDraw, ImageFont
from surveys import landscape

INK = "#112b3b"
DEEP = "#07547d"
SHALLOW = "#d68a2e"


def render(inputs, dest):
    data = landscape(inputs)
    x, y, z, _ch, _p, _pp, _lines, mapped, origin, _sha = data
    receipt, pixels = bands(data)
    assert (
        receipt["receipt"]
        == json.loads((dest / "geometry.json").read_bytes())["receipt"]
    )
    evidence = json.loads((dest / "results.json").read_text())
    sheet = Image.new("RGB", (1380, 932), "#f9f9f6")
    d = ImageDraw.Draw(sheet)

    def text(x, y, s, size=21, color=INK, halo=False):
        d.text(
            (x, y),
            s,
            fill=color,
            font=ImageFont.load_default(size),
            stroke_width=2 if halo else 0,
            stroke_fill="white",
        )

    text(32, 24, "Deep channels carry most of the modeled flow at Franks Tract", 39)
    text(
        33,
        82,
        "DWR terrain at the 0 m cut    /    Channel 121 on the eastern side, 264 on the southern side",
        21,
    )
    base = np.full((*z.shape, 3), [228, 225, 206], dtype=np.uint8)
    base[mapped] = [195, 222, 228]
    left = round((622000 - x[0]) / 10)
    top = round((y[0] - 4212100) / 10)
    for rows, cols, shallow in pixels.values():
        base[rows, cols] = np.where(shallow[:, None], [214, 138, 46], [7, 84, 125])
    sheet.paste(
        Image.fromarray(base)
        .crop((left, top, left + 300, top + 353))
        .resize((600, 706), Image.Resampling.NEAREST),
        (32, 129),
    )
    u, v = (
        32 + 2 * round((origin[0] - x[0]) / 10 - left),
        129 + 2 * round((y[0] - origin[1]) / 10 - top),
    )
    d.ellipse((u - 8, v - 8, u + 8, v + 8), fill=INK, outline="white", width=2)
    text(u + 12, v - 6, "102", 22, INK, True)
    text(476, 258, "121", 25, INK, True)
    text(203, 616, "264", 25, INK, True)
    text(136, 337, "Franks Tract", 30, INK, True)
    text(421, 761, "Holland Cut", 19, INK, True)
    text(54, 149, "North up", 17, INK, True)
    d.line((60, 200, 160, 200), fill=INK, width=5)
    text(82, 208, "500 m", 18, INK, True)
    for ix, (name, color) in enumerate((("Shallow", SHALLOW), ("Deep", DEEP))):
        q = 676 + ix * 199
        d.rectangle((q, 137, q + 24, 160), fill=color)
        text(q + 34, 136, name, 22)
    text(670, 194, "How the model divides each reach", 27)
    for i, n in enumerate((121, 264)):
        vals = [
            v["ledger"]["split"]["closure"]["shelf"]["areas"][str(n)]
            for v in evidence.values()
        ]
        start = 256 + i * 228
        text(670, start, "Channel " + str(n), 25)
        for j, (key, label) in enumerate(
            (("area", "Area"), ("volume_share", "Volume"), ("flow_share", "Flow"))
        ):
            amount = vals[0][key][0]
            y0 = start + 41 + 42 * j
            text(670, y0, label)
            d.rectangle((794, y0 + 3, 1305, y0 + 24), fill=DEEP)
            d.rectangle((794, y0 + 3, 794 + 511 * amount, y0 + 24), fill=SHALLOW)
            text(1313, y0, f"{amount:.0%}", 19)
        tones = " / ".join(f"{v['gain_kg'][0] / 1000:,.0f}" for v in vals)
        text(670, start + 172, f"Shallow bed gain in tonnes     {tones}", 21)
    text(670, 734, "Percentages show the shallow share, averaged over cells.", 20)
    text(670, 772, "Bed gains follow the 18 Oct, 2 Nov and 19 Nov 2026 starts.", 20)
    text(
        33,
        863,
        "Only sampled terrain inside each channel strip is colored. Lighter blue shows other mapped water.",
        19,
    )
    text(
        33,
        894,
        "The deep and shallow zones share the original volume. The simulation estimates deposition without direct bed measurements.",
        19,
    )
    sheet.save(dest / "shelf.png")


if __name__ == "__main__":
    render(*map(Path, sys.argv[1:3]))
