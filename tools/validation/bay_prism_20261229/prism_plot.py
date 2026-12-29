"""Plot the physically retained wet survey and M2 surface, with held-out points."""

from __future__ import annotations

import matplotlib
import numpy as np

matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.colors import BoundaryNorm

from prism_domain import EXTENDED as G
from prism_domain import PIXEL, STORE, THROAT
from prism_mesh import GRID
from prism_modes import REF, registry

LABELS = {
    REF: "San Francisco",
    "9414750": "Alameda",
    "9414863": "Richmond",
    "9414523": "Redwood City",
    "9415102": "Martinez",
    "9415144": "Port Chicago",
    "s06010": "Martinez meter",
    "s08010": "Southampton Shoal",
    "s09010": "Oakland Outer",
    "s10010": "Oakland Inner",
}
EXTENT = (G.west / 1000, G.east / 1000, G.south / 1000, G.north / 1000)


def decorate(ax, caption, small=False):
    ax.set_facecolor("#efeee7")
    ax.tick_params(labelsize=8)
    ax.grid(alpha=0.16, lw=0.65)
    ax.set_title(caption, fontsize=12, loc="left", pad=7)
    ax.set_aspect("equal")
    if not small:
        ax.set_xlabel("UTM zone 10N easting (km)")
        ax.set_ylabel("Northing (km)")


def mark(ax, points, labels):
    for name, offset in labels.items():
        rec = points[name]
        x, y = np.asarray(GRID.transform(rec["lon"], rec["lat"])) / 1000
        col = (
            "#7d2529"
            if name.startswith("s")
            else ("#1a5a34" if name == REF else "#182941")
        )
        ax.scatter(
            x,
            y,
            s=30,
            c=col,
            edgecolor="white",
            lw=0.8,
            zorder=5,
            marker="D" if name.startswith("s") else "o",
        )
        if offset:
            ax.annotate(
                LABELS[name],
                (x, y),
                xytext=offset,
                textcoords="offset points",
                fontsize=8,
                color=col,
                zorder=6,
                bbox={"fc": "white", "alpha": 0.83, "ec": "none", "pad": 1},
                arrowprops={"arrowstyle": "-", "lw": 0.62, "color": col},
            )


def depths():
    fig = plt.figure(figsize=(12, 10), layout="constrained")
    grids = fig.add_gridspec(2, 2, width_ratios=[1.1, 1])
    main = fig.add_subplot(grids[:, 0])
    mask = np.load(STORE / "parts.npz")["ids"] >= 0
    depth = np.where(mask, np.load(STORE / "extended.npz")["depth"], np.nan)
    ticks = [0, 0.5, 1, 2, 3, 5, 8, 12, 20, 35, 55, 120]
    norm = BoundaryNorm(ticks, 256)

    def display(ax):
        return ax.imshow(
            depth,
            origin="lower",
            extent=EXTENT,
            cmap="YlGnBu",
            norm=norm,
            interpolation="nearest",
        )

    h = display(main)
    points = registry()["parts"]["stations"]
    labels = {
        REF: (-14, -28),
        "9414863": (8, 15),
        "9414523": (-58, 13),
        "9414750": (6, -14),
        "9415102": (-34, -16),
        "9415144": (-6, 17),
        "s08010": (-90, 13),
        "s06010": None,
        "s09010": None,
        "s10010": None,
    }
    mark(main, points, labels)
    main.set_xlim(532, 600)
    main.set_ylim(4135, 4240)
    decorate(main, "A    Connected survey and NOAA instruments")
    cb = fig.colorbar(
        h, ax=main, orientation="horizontal", ticks=ticks, pad=0.04, shrink=0.94
    )
    cb.set_label("Depth below the San Francisco reference (m)")
    ax = fig.add_subplot(grids[0, 1])
    display(ax)
    for x, style, color, label in [
        (G.mouth, "-", "#54752b", "Main inlet"),
        (G.mouth + 1200, "--", "#995739", "Intermediate"),
        (THROAT.mouth, ":", "#b42b2b", "Sheltered inlet test"),
    ]:
        yy, xx = np.nonzero(mask[:, [(x - G.west) // PIXEL]])
        lat = G.geo(yy, xx + (x - G.west) // PIXEL)[1]
        y = (G.south + PIXEL * (0.5 + yy[lat < 37.838])) / 1000
        ax.plot(
            [x / 1000] * 2, [min(y), max(y)], c=color, ls=style, lw=2.35, label=label
        )
    ax.set_xlim(542.8, 561)
    ax.set_ylim(4180.2, 4192)
    decorate(ax, "B    Western entrance and harbor meters", True)
    mark(
        ax,
        points,
        {REF: (-23, -18), "s09010": (-28, 20), "s10010": (-42, -15), "9414750": (5, 9)},
    )
    ax.legend(fontsize=8, loc="lower left")
    ax = fig.add_subplot(grids[1, 1])
    display(ax)
    ax.axvline(G.east / 1000, color="#54752b", lw=1.5, ls="--", label="Eastern limit")
    ax.axvline(
        (G.east - 3000) / 1000, color="#995739", lw=1.3, ls=":", label="Short grid"
    )
    ax.set_xlim(567, 599)
    ax.set_ylim(4199, 4221)
    mark(
        ax, points, {"9415102": (-50, -15), "s06010": (-60, 15), "9415144": (-10, -22)}
    )
    decorate(ax, "C    Carquinez Strait to the inland outlet", True)
    ax.legend(loc="upper left", fontsize=8)
    fig.suptitle(
        "Survey water connected to the entrance     •     Circles mark levels, diamonds mark currents",
        fontsize=14,
    )
    fig.supxlabel(
        "NOAA, USGS and DWR survey archive    •    60 m sampling, fixed waterline    •    Point locations remain unchanged",
        fontsize=9,
    )
    fig.savefig("bay.png", dpi=125)
    plt.close(fig)


def response():
    record = registry()["parts"]
    q = np.load(STORE / "m2-parts.npz")["level"]
    ids = np.load(STORE / "parts.npz")["ids"]
    reference = q[record["stations"][REF]["patch"]]
    ratio = q / reference
    f = 1 / 12.4206
    lag = -np.angle(ratio) * 60 / (2 * np.pi * f)
    fig, axs = plt.subplots(1, 2, figsize=(11, 8), layout="constrained")
    for ax, z, palette, title, units in zip(
        axs,
        (abs(q), lag),
        ("viridis", "plasma"),
        ("A    Elevation amplitude", "B    Peak delay from San Francisco"),
        ("Metres", "Minutes"),
    ):
        h = ax.imshow(
            np.where(ids >= 0, z[ids], np.nan),
            extent=EXTENT,
            origin="lower",
            cmap=palette,
            interpolation="nearest",
        )
        ax.set_xlim(534, 598)
        ax.set_ylim(4137, 4236)
        decorate(ax, title)
        mark(
            ax,
            record["stations"],
            {
                REF: (-22, -19),
                "9415102": (-35, -15),
                "9415144": (-33, 12),
                "9414523": (-44, 18),
                "9414750": (17, -20),
                "9414863": (17, 6),
            },
        )
        cb = fig.colorbar(h, ax=ax, orientation="horizontal", pad=0.04, shrink=0.9)
        cb.set_label(units)
    fig.suptitle(
        "Modeled lunar semidiurnal response from the 2022 San Francisco fit",
        fontsize=14,
    )
    fig.supxlabel(
        "Single astronomical constituent    •    600 m connected patches    •    No station corrections",
        fontsize=9,
    )
    fig.savefig("response.png", dpi=125)
    plt.close(fig)


if __name__ == "__main__":
    depths()
    response()
