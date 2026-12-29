"""Display the six historical comparisons, including losses."""

import json

from PIL import Image, ImageDraw, ImageFont

from gaps import HERE, ORDER

NAMES = [
    "Bacon Island",
    "Middle River",
    "Prisoners Point",
    "Port Chicago",
    "Collinsville",
    "Emmaton",
    "Antioch",
    "Jersey Point",
    "Holland Cut",
    "False River",
    "Dutch Slough",
]
DATES = ["Aug 19", "Sep 3", "Oct 3", "Oct 18", "Nov 2", "Nov 19"]
NAVY = "#123344"
TEAL = "#006960"
RUST = "#9b3a18"
SOFT = "#506572"


def chart():
    ranks = json.loads((HERE / "gaps.json").read_bytes())
    sites = json.loads((HERE / "aug19-inputs.json").read_bytes())["held_out"] + [
        "Holland Cut near Bethel Island",
        "False River near Oakley",
        "Dutch Slough at Jersey Island",
    ]
    graph = Image.new("RGB", (1240, 844), "#f6f9f8")
    pen = ImageDraw.Draw(graph)

    def label(x, y, s, n=17, color=NAVY, anchor="lm"):
        pen.text((x, y), s, font=ImageFont.load_default(n), fill=color, anchor=anchor)

    label(
        30, 40, "Delta salt checks    /    When did the model beat holding steady?", 32
    )
    label(
        30,
        83,
        "Six historical starts in 2026, with the prior-tide correction. Each cell compares conductivity error at the same gauge and times.",
        18,
        SOFT,
    )
    label(30, 122, "Lower error", 17, SOFT)
    for x, title, color in [(150, "Sturgeon", TEAL), (306, "Last reading", RUST)]:
        pen.rounded_rectangle((x, 104, x + 142, 140), 6, fill=color)
        label(x + 71, 122, title, 17, "white", "mm")
    label(
        475,
        122,
        "The totals count model wins among starts with at least 24 matched readings.",
        17,
        SOFT,
    )
    for band, origin, title in [
        ("whole", 260, "Entire run"),
        ("week2", 756, "Week two"),
    ]:
        label(origin, 181, title, 22)
        for j, date in enumerate(DATES):
            label(origin + 32 + j * 64, 218, date, 15, SOFT, "mm")
        label(origin + 420, 218, "Wins", 16, SOFT, "mm")
        for i, (site, name) in enumerate(zip(sites, NAMES, strict=True)):
            y = 257 + 41 * i + int(i >= 8) * 51
            if band == "whole":
                label(30, y, name, 19)
            results = ranks[band][site]
            for j, c in enumerate(ORDER):
                diff = results["difference"].get(c)
                x = origin + j * 64
                tag, color = (
                    ("–", SOFT)
                    if diff is None
                    else (
                        ("S", TEAL)
                        if diff < -1e-6
                        else (("H", RUST) if diff > 1e-6 else ("=", SOFT))
                    )
                )
                pen.rounded_rectangle((x + 2, y - 18, x + 61, y + 17), 5, fill=color)
                label(x + 32, y, tag, 17, "white", "mm")
            label(
                origin + 420,
                y,
                f"{results['wins']}/{results['eligible']}",
                18,
                NAVY,
                "mm",
            )
    label(30, 218, "Excluded from start", 16, SOFT)
    label(30, 610, "Other gauges", 16, SOFT)
    pen.line((30, 751, 1210, 751), "#bfd2d0", 2)
    label(
        30,
        779,
        "S = Sturgeon. H = hold the last reading. Errors are root mean square differences in conductivity. Intervals overlap across gauges.",
        17,
        SOFT,
    )
    label(
        30,
        811,
        "Starts cover 336 hours except Nov 19 (332 hours). These replays use archived forcing. No matched DSM2 forecast was available.",
        17,
        SOFT,
    )
    graph.save(HERE / "gauge-comparison.png")


if __name__ == "__main__":
    chart()
