"""Two maps of computed results and parameter sensitivities, no observed field."""

import json
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
from matplotlib import pyplot as plt

from chesapeake_case import BOTTOM, LEFT, LOCATIONS, RIGHT, STORE, TOP, UTM, chart, xy


def main():
    response = json.loads(Path("chesapeake-tide.json").read_bytes())
    route = json.loads(Path("chesapeake-route.json").read_bytes())["base"]
    q = response["predictions"]
    case = response["case"]
    ids = np.load(STORE / "cb-pixels.npz")["ids"]
    levels = np.load(STORE / "cb-mode.npz")["level"]
    z = chart()
    main_extent = [LEFT / 1000, RIGHT / 1000, BOTTOM / 1000, TOP / 1000]
    fig = plt.figure(figsize=(11.4, 9), layout="constrained")
    gs = fig.add_gridspec(2, 2, width_ratios=[0.8, 1], height_ratios=[1, 1.1])
    a = fig.add_subplot(gs[:, 0])
    b = fig.add_subplot(gs[0, 1])
    c = fig.add_subplot(gs[1, 1])
    extent = (404.0, 444.0, 4241.0, 4270.0)
    for axis in (a, b):
        axis.set_facecolor("#ece9df")
        axis.set_xlabel("UTM zone 18N easting (km)")
        axis.set_ylabel("Northing (km)")
        axis.set_aspect("equal")
        axis.grid(alpha=0.23, lw=0.4)
        axis.tick_params(labelsize=8)
    y = np.where(ids >= 0, 2 * abs(levels[ids]) / 0.3048, np.nan)
    h = a.imshow(
        y[:, ::-1],
        origin="upper",
        extent=main_extent,
        cmap="viridis",
        vmin=0,
        vmax=3.0,
        interpolation="nearest",
    )
    a.plot(
        [410.4] * 2, np.array(route["north_limits_m"]) / 1000, color="#cc3a47", lw=1.7
    )
    a.annotate(
        "Ocean cut",
        (410.4, 4100.0),
        xytext=(345, 4090.0),
        fontsize=9,
        color="#972f34",
        bbox={"fc": "white", "ec": "none", "alpha": 0.95},
        arrowprops={"arrowstyle": "->", "color": "#972f34"},
    )
    w, s, e, n = extent[0], extent[2], extent[1], extent[3]
    a.plot([w, w, e, e, w], [s, n, n, s, s], color="#972f34", lw=1.2)
    a.text(
        409,
        4274,
        "Vienna",
        fontsize=9,
        color="#972f34",
        bbox={"fc": "white", "alpha": 0.85, "ec": "none"},
    )
    fig.colorbar(
        h, ax=a, orientation="horizontal", pad=0.04, shrink=0.98, extend="max"
    ).set_label("Calculated tide range (ft)")
    a.set_title("A    Chesapeake transfer", loc="left", fontsize=12)
    clip = (
        slice(round((TOP - n * 1000) / 60), round((TOP - s * 1000) / 60)),
        slice(round((RIGHT - e * 1000) / 60), round((RIGHT - w * 1000) / 60)),
    )
    displayed = np.where(ids[clip] >= 0, -z[clip], np.nan)
    aligned = [(RIGHT - 60 * j) / 1000 for j in (clip[1].stop, clip[1].start)] + [
        (TOP - 60 * i) / 1000 for i in (clip[0].stop, clip[0].start)
    ]
    b.imshow(
        displayed[:, ::-1],
        origin="upper",
        extent=aligned,
        cmap="Blues",
        vmin=-5,
        vmax=15,
        interpolation="nearest",
    )
    b.set_title("B    Nanticoke water connected to the mouth", loc="left", fontsize=12)
    for place, offset in [("Vienna", (-89, 22)), ("Sharptown", (-85, -11))]:
        p = route["station"][place]
        x, y = np.array(UTM.transform(*LOCATIONS[place])) / 1000
        i, j = np.array(xy(p["row"], p["col"])) / 1000
        b.scatter(i, j, s=23, c="#972f34", zorder=5)
        b.annotate(
            place,
            (x, y),
            xytext=offset,
            textcoords="offset points",
            fontsize=9,
            color="#972f34",
            bbox={"fc": "white", "ec": "none", "alpha": 0.85},
            arrowprops={"arrowstyle": "-", "color": "#972f34"},
        )
    names = {
        "base": "Bay settings",
        "offshore": "Cut 1.2 km east",
        "coarse": "1.8 km mesh",
        "chart": "Mean low water",
        "solar": "12.0 hours",
        "long": "12.5 hours",
        "nonrotating": "No rotation",
        "light": "Half drag",
        "heavy": "Double drag",
    }
    places = np.arange(len(names))
    values = [q[k]["estimated_range_ft"] for k in names]
    c.axvline(
        case["lab_range_ft"],
        ls="--",
        color="#972f34",
        lw=1.5,
        label="Physical model, 1.9 ft",
    )
    c.axvline(
        case["sea_range_ft"],
        ls=":",
        color="#314c5b",
        lw=1.5,
        label="Ocean forcing, 2.6 ft",
    )
    c.barh(
        places,
        values,
        color=["#106257"] + ["#81aaa6"] * (len(places) - 1),
        height=0.52,
        zorder=1,
    )
    for j, r in enumerate(values):
        c.text(r + 0.04, j, f"{r:.3f}", va="center", fontsize=8.5)
    c.set_yticks(places, list(names.values()), fontsize=9)
    c.set_ylim(len(names) - 0.35, -0.65)
    c.set_xlim(0, 4.15)
    c.set_xlabel("Vienna tide range (ft)")
    c.set_title("C    Sensitivities, one change at a time", loc="left", fontsize=12)
    c.legend(
        loc="upper center",
        bbox_to_anchor=(0.45, -0.17),
        ncols=2,
        frameon=False,
        fontsize=8.5,
    )
    c.spines[["right", "top"]].set_visible(False)
    fig.suptitle(
        "A historical laboratory tide with San Francisco Bay research equations",
        fontsize=15,
    )
    fig.text(
        0.01,
        -0.017,
        "NOAA NOS M130 (1994) via Chesapeake Bay Foundation (2015)   •   Lab range from USACE Supplement C (1984)   •   The map shows calculations on proxy geometry.",
        fontsize=8,
    )
    fig.savefig("chesapeake.png", dpi=135, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
