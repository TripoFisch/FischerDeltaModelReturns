"""Render a compact comparison directly from the stored Holland evidence."""

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ink = "#112d3c"
teal = "#126d6c"
red = "#b64722"
blue = "#365892"
grey = "#535f6d"
grid = "#e3eaec"


def render(folder, out):
    data = json.loads((folder / "results.json").read_bytes())
    hol = [row["sites"]["HOL"] for row in data.values()]
    image = Image.new("RGB", (1300, 848), "#f4f7f8")
    d = ImageDraw.Draw(image)

    def label(x, y, text, size=22, color=ink):
        d.text((x, y), text, fill=color, font=ImageFont.load_default(size=size))

    label(
        44, 28, "HOLLAND CUT    /    SUSPENDED SEDIMENT    /    AUTUMN 2026", 20, teal
    )
    label(44, 62, "Where does the extra variation come from?", 44)
    label(
        44,
        122,
        "Typical departure from the 25-hour mean in mg/L, measured as root mean square",
        25,
        grey,
    )
    rows = [
        ("Field turbidity proxy", teal, "both", "observed_rms"),
        ("Original simulation", red, "both", "simulated_rms"),
        ("Erosion elsewhere only", blue, "remote", "simulated_rms"),
        ("Local erosion only", ink, "local", "simulated_rms"),
        ("Settling only", grey, "neither", "simulated_rms"),
    ]
    for i, (day, station) in enumerate(
        zip(["18 Oct", "2 Nov", "19 Nov"], hol, strict=True)
    ):
        x = 327 + i * 313
        count = station["scores"]["both"]["blocks"]["all"]["n"]
        label(x, 182, day, 26)
        label(x + 97, 186, f"{count:,} pairs", 20, grey)
        for tick in (0, 1, 2):
            p = x + tick * 127
            d.line((p, 224, p, 548), fill=grid, width=2)
            label(p - 4, 550, str(tick), 19, grey)
        for j, (key, color, mode, field) in enumerate(rows):
            y = 240 + 62 * j
            if i == 0:
                label(44, y + 1, key, 23, color)
            amount = station["scores"][mode]["blocks"]["all"][field]
            end = x + amount * 127
            d.rectangle((x, y, end, y + 26), fill=color)
            label(end + 9, y + 1, f"{amount:.2f}", 22, color)

    effect = [s["effects"]["all"] for s in hol]
    remote = sum(q["remote_return"] for q in effect)
    local = sum(q["local_return"] for q in effect)
    frac = remote / (local + remote)
    d.rectangle((44, 599, 1256, 748), fill="#ffffff")
    label(
        65,
        612,
        "Increase in squared error around the 25-hour mean when erosion resumes",
        26,
    )
    x = 65 + 1165 * frac
    d.rectangle((65, 660, x, 709), fill=blue)
    d.rectangle((x, 660, 1230, 709), fill=ink)
    label(80, 670, f"Rest of the network    {frac:.0%}", 23, "white")
    label(x + 10, 670, f"Here  {1 - frac:.0%}", 22, "white")
    label(
        44,
        766,
        "The percentages average the two orders of restoring erosion in the simulation. They describe error alone.",
        20,
        grey,
    )
    label(
        44,
        798,
        "The field series uses converted turbidity. Settling continues in all four simulations. The three starts share one method.",
        20,
        grey,
    )
    image.save(out / "holland.png")


if __name__ == "__main__":
    render(Path(sys.argv[1]), Path(sys.argv[2]))
