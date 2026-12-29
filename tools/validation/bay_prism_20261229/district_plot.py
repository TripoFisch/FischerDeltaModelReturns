"""Approximate cross cuts and response, with no digitized historical values."""

import json
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
from matplotlib import pyplot as plt

from district import NORTH, SOUTH, STRAIT, sections
from prism_balance import Basin
from prism_domain import EXTENDED
from prism_mesh import STORE


def main():
    data = json.loads(Path("district.json").read_bytes())
    mesh = np.load(STORE / "parts.npz")
    model = Basin(mesh)
    xy = mesh["centers"] / 1000.0
    records, (cut, _, _), _ = sections(model, mesh["centers"], 600)
    fig = plt.figure(figsize=(12, 7.6), layout="constrained")
    grid = fig.add_gridspec(2, 2, width_ratios=[0.72, 1.2], height_ratios=[1.35, 1])
    a = fig.add_subplot(grid[:, 0])
    b = fig.add_subplot(grid[0, 1])
    c = fig.add_subplot(grid[1, 1], sharex=b)
    domain = EXTENDED
    a.set_facecolor("#efeee8")
    a.imshow(
        mesh["ids"] >= 0,
        origin="lower",
        extent=[
            domain.west / 1000,
            domain.east / 1000,
            domain.south / 1000,
            domain.north / 1000,
        ],
        interpolation="nearest",
        cmap=matplotlib.colors.ListedColormap(["#efeee8", "#b7d6e2"]),
    )
    a.set_aspect("equal")
    a.set_title("A    Connected landward cuts", loc="left", fontsize=12)
    a.set_xlabel("UTM zone 10N easting (km)")
    a.set_ylabel("Northing (km)")
    labels = {
        1: (18, 0),
        2: (7, -14),
        3: (-12, -16),
        4: (-16, -8),
        5: (-14, 0),
        6: (10, -4),
        7: (-10, 12),
        8: (0, 24),
        9: (-14, 15),
        10: (0, 14),
        11: (0, -17),
        12: (-7, 9),
    }
    names = list(records)
    assert names == [*SOUTH, "Entrance", *NORTH, *STRAIT]
    for j, weight in enumerate(cut):
        idx = np.flatnonzero(weight)
        left, right = model.a[idx], model.b[idx]
        points = 0.5 * (xy[right] + xy[np.where(left < 0, right, left)])
        a.scatter(*points.T, s=6.0, color="#8c2530", marker="s", linewidths=0)
        center = points.mean(0)
        a.annotate(
            str(j + 1),
            center,
            xytext=labels[j + 1],
            textcoords="offset points",
            ha="center",
            va="center",
            fontsize=9,
            color="#702027",
            bbox={"fc": "white", "ec": "none", "alpha": 0.89, "pad": 1},
            arrowprops={"arrowstyle": "-", "color": "#702027", "lw": 0.65},
        )
    i = np.arange(len(names)) + 1
    for key, col, desc, marker in [
        ("limited", "#c47a28", "Earlier short domain", "v"),
        ("fine", "#197bad", "300 m", "."),
        ("parts", "#243352", "600 m", "o"),
        ("heavy", "#087869", "Double drag", "s"),
    ]:
        series = data[key]["sections"]
        values = np.array([series[q]["mixed"]["mean_absolute_m3"] for q in names])
        b.plot(i, values / 1e6, marker=marker, c=col, label=desc, lw=1.65, ms=4)
    b.set_title(
        "B    Mean volume between successive flow reversals", loc="left", fontsize=12
    )
    b.set_ylabel("Volume (million m³)")
    b.tick_params(labelbottom=False)
    b.legend(loc="upper right", fontsize=8, frameon=False)
    c.set_title("C    Landward storage during inflow at 600 m", loc="left", fontsize=12)
    flux = [data["parts"]["sections"][q]["mixed"]["flood"] for q in names]
    c.bar(
        i - 0.19,
        [v["mean_m3"] / 1e6 for v in flux],
        width=0.38,
        color="#243352",
        label="Inward flow",
    )
    c.bar(
        i + 0.19,
        [v["interior_change_m3"] / 1e6 for v in flux],
        width=0.38,
        color="#36a383",
        label="Change stored",
    )
    c.set_xticks(
        i,
        [f"{j}  {name}" for j, name in zip(i, names)],
        rotation=43,
        ha="right",
        fontsize=8,
    )
    c.set_ylabel("Volume (million m³)")
    c.legend(loc="upper right", fontsize=8, frameon=False)
    for ax in (b, c):
        ax.grid(axis="y", alpha=0.2, lw=0.8)
        ax.spines[["right", "top"]].set_visible(False)
        ax.set_ylim(bottom=0)
    fig.suptitle(
        "San Francisco Bay    |    2022 astronomical tide reconstructed from the entrance gauge",
        fontsize=14,
    )
    fig.text(
        0.01,
        -0.02,
        "Names follow USACE Plate II-14 (1975). Our section positions are approximate and spaced evenly in these charts. All plotted values are calculations.",
        fontsize=8,
    )
    fig.savefig("district.png", dpi=135, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
