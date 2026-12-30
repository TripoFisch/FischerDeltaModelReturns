"""Compact sign and magnitude comparison of the nine registered alternatives."""

from pathlib import Path
import sys
import json
from PIL import Image, ImageFont, ImageDraw

LABELS = {
    "tide": "12 h 25 min",
    "day": "24 hours",
    "depth": "Local settling time",
    "rough": "0.10 mm roughness",
    "smooth": "0.01 mm roughness",
    "width": "Bank geometry",
    "field": "Two field speeds",
    "mean": "One field mean",
    "scaled": "Two, original mean",
}
SITES = {
    "HOL": "Holland Cut",
    "TRN": "Turner Cut",
    "MAL": "Mallard Island",
    "RVB": "Rio Vista",
    "OH4": "Old River",
}


def chart(folder):
    report = json.loads((folder / "summary.json").read_bytes())
    img = Image.new("RGB", (1380, 887), "#f5f8f8")
    d = ImageDraw.Draw(img)
    ink = "#153343"
    teal = "#086558"
    rust = "#a53920"

    def label(x, y, s, size=22, color=ink, anchor="lm", span=1300):
        font = ImageFont.load_default(size=size)
        assert d.textlength(s, font=font) < span, s
        d.text((x, y), s, anchor=anchor, fill=color, font=font)

    label(
        44,
        46,
        "DELTA     /     SUSPENDED SEDIMENT     /     OCTOBER AND NOVEMBER 2026",
        19,
        teal,
    )
    label(44, 101, "What helped at Holland Cut often hurt at Turner Cut", 42)
    label(
        44,
        157,
        "Change in mean absolute error against optical estimates. Each column compares with the unchanged model at that site.",
        22,
    )
    label(44, 204, "Less error", 22, teal)
    label(186, 204, "More error", 22, rust)
    label(
        363,
        204,
        "Each site averages the available periods. The last column gives each site equal weight.",
        21,
    )
    centers = [416 + 165 * i for i in range(6)]
    for j, title in enumerate(list(SITES.values()) + ["All five"]):
        label(centers[j], 259, title, 21, anchor="mm", span=162)

    def value(k, site):
        row = report[k]["grouped"]["all"]
        return (row["by_site"][site] if site else row)["mae"]

    for i, (k, title) in enumerate(LABELS.items()):
        y = 305 + 51 * i + 18 * (i // 3)
        label(44, y, title, 23, span=285)
        for x, site in zip(centers, [*SITES, None], strict=True):
            pct = (value(k, site) / value("both", site) - 1) * 100
            sign = 0 if abs(pct) < 0.05 else (1 if pct > 0 else -1)
            d.rounded_rectangle(
                (x - 78, y - 23, x + 78, y + 23),
                radius=4,
                fill={0: "#ebeff0", 1: "#f7e2db", -1: "#d4eee7"}[sign],
            )
            label(
                x,
                y,
                f"{pct:+.1f}%" if sign else "<0.05%",
                23,
                {0: ink, 1: rust, -1: teal}[sign],
                "mm",
                150,
            )
    label(
        44,
        809,
        "Rows test bed aging, drag and particle settling, in groups of three. Lower error at one location can hide losses elsewhere.",
        21,
    )
    label(
        44,
        850,
        "17,745 matched readings over 14 site-periods. Old River has two periods. The other gauges each have three.",
        21,
    )
    img.save(folder / "sites.png")


if __name__ == "__main__":
    chart(Path(sys.argv[1]))
