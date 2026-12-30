"""Opening currents and error changes, on different axes and explicit units."""

import json
import pickle
import sys
from pathlib import Path

import numpy as np
from fdmr_plugins.dsm2.operated_quality import clock_of
from jointwater import KEYS, MODES, REFERENCE, digest, inputs, transfer
from PIL import Image, ImageDraw, ImageFont

INK = "#133442"
RUST = "#b74218"
GREEN = "#086657"


def curves(w, prev):
    day = "10-18"
    path = w / day / "network.pickle"
    assert (
        digest(path)
        == json.loads(REFERENCE.read_bytes())["inputs"][day]["water_sha256"]
    )
    with path.open("rb") as stream:
        g, h, _, _ = pickle.load(stream)
    archive = inputs(prev, day)
    i = np.searchsorted(clock_of(g, h), archive["time"][0]) + 1
    opening = np.flatnonzero(g.net.open_node == g.node_ids.index(int(KEYS[0]))).item()

    def values(water):
        return water.opening_flow[i : i + 288, opening].astype(float)

    series = [values(h)]
    for mode in ("terrain100", "wave100"):
        new, _ = transfer(g, h, archive, mode)
        series.append(values(new))
    return series


def draw(w, prev, out):
    series = curves(w, prev)
    scores = json.loads((out / "summary.json").read_bytes())
    image = Image.new("RGB", (1640, 980), "#faf9f6")
    render = ImageDraw.Draw(image)

    def text(x, y, label, color=INK, size=22):
        render.text((x, y), label, font=ImageFont.load_default(size), fill=color)

    text(43, 25, "When the 216 opening has to take the difference", size=39)
    text(
        43,
        93,
        "Left shows a simulated day at Franks Tract. Right compares changes in error over three runs at five sites.",
        size=25,
    )
    text(43, 169, "Flow into Franks Tract at 216", size=26)
    text(43, 217, "Positive into the reservoir, m³/s", size=21)
    x0, y0, x1, y1 = 108, 285, 768, 686
    span = 10 * np.ceil(np.max(np.abs(series)) / 10)

    def xy(k, v):
        return x0 + k * (x1 - x0) / 288, (y0 + y1) / 2 - (y1 - y0) * v / (2 * span)

    for k in np.linspace(-span, span, 5):
        x, y = xy(0, k)
        render.line((x, y, x1, y), fill=INK if k == 0 else "#bacbc8", width=2)
        text(x - 60, y - 13, f"{k:g}", size=20)
    for color, a, weight in zip(
        (RUST, INK, GREEN), (series[1], series[0], series[2]), (3, 6, 3), strict=True
    ):
        render.line([xy(k + 1, v) for k, v in enumerate(a)], fill=color, width=weight)
    for t in range(0, 25, 4):
        text(xy(t * 12, 0)[0] - 10, y1 + 18, str(t), size=19)
    text(142, 757, "Hours after 08:00 UTC on October 18, 2026", size=21)
    for x, name, c in (
        (46, "Original", INK),
        (260, "Fixed stages", RUST),
        (522, "Pressure feedback", GREEN),
    ):
        render.line((x, 842, x + 44, 842), fill=c, width=5)
        text(x + 55, 827, name, c, 21)
    text(859, 169, "Change in five-site average RMSE", size=26)
    text(859, 217, "Optical estimate of sediment, micrograms per litre", size=21)
    text(1062, 271, "Improved", GREEN, 19)
    text(1408, 271, "Worsened", RUST, 19)
    ref = scores["original"]["errors"]["all"]["rmse"]
    diff = np.array(
        [1000 * (scores[mode]["errors"]["all"]["rmse"] - ref) for mode in MODES]
    )
    zoom = 184 / max(abs(diff).max(), 1.0e-8)
    xc = 1298
    render.line((xc, 312, xc, 800), fill=INK, width=2)
    for i, (label, v) in enumerate(
        zip(
            (
                "Fixed stage 100",
                "Fixed stage 200",
                "Feedback 100",
                "Feedback 200",
                "Storage only",
                "Old volume 100",
                "Old volume 200",
            ),
            diff,
            strict=True,
        )
    ):
        y = 348 + 68 * i
        a = xc + v * zoom
        color = RUST if v > 0 else GREEN
        text(855, y - 14, label, size=20)
        render.line((xc, y, a, y), fill=color, width=20)
        text(1495, y - 13, f"{v:+.3f}", color, 18)
    text(855, 826, "100 and 200 denote lateral limits in metres.", size=21)
    text(
        42,
        921,
        "Both flow alternatives on the left use a 100 m lateral limit. The pressure changes are local. No measured opening currents are implied.",
        size=20,
    )
    image.save(out / "opening.png")


if __name__ == "__main__":
    draw(*map(Path, sys.argv[1:4]))
