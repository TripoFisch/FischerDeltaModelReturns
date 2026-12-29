"""Source footprint and retained waterways at fixed field locations."""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from fdmr_plugins.fvcom import mesh
from matplotlib.collections import LineCollection, PolyCollection
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from hydraulic_checks import native
from native_grid import WORK, input_arrays
from pockets import CFG, OUTLINES

BLUE = "#186286"
ORANGE = "#e16b2c"
INK = "#152b3b"
SITE = "#66154a"
GRAY = "#f3f1e9"
GREEN = "#276742"


def footprint(ax, m, tri, palette, edges=False):
    xy = np.stack((m.lon[tri], m.lat[tri]), axis=-1)
    ax.add_collection(
        PolyCollection(
            xy,
            facecolors=palette,
            edgecolors="#eff7fb" if edges else "none",
            closed=True,
            linewidths=0.22,
            antialiaseds=edges,
        )
    )


def border(ax, m, tri):
    e = mesh.boundary_edges(tri)
    xy = np.stack((m.lon[e], m.lat[e]), axis=-1)
    ax.add_collection(LineCollection(xy, colors=INK, linewidths=0.8))


def configure(ax, title, lon, lat, half_height, labels=False):
    dx = 1.22 * half_height / np.cos(np.deg2rad(lat))
    ax.set(
        xlim=(lon - dx, lon + dx),
        ylim=(lat - half_height, lat + half_height),
        facecolor=GRAY,
    )
    ax.set_aspect(1.0 / np.cos(np.deg2rad(lat)))
    ax.set_title(title, loc="left", fontweight="bold", fontsize=10.5, color=INK, pad=8)
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color("#abbac0")
    length = 10.0 if labels else (0.5 if half_height > 0.02 else 0.25)
    x = lon - 0.91 * dx
    y = lat - 0.85 * half_height
    ax.plot(
        [x, x + length / (111.2 * np.cos(np.deg2rad(lat)))],
        [y, y],
        color=INK,
        lw=2,
        zorder=20,
    )
    ax.text(
        x,
        y + 0.04 * half_height,
        f"{length:g} km",
        fontsize=8,
        ha="left",
        va="bottom",
        color=INK,
        zorder=20,
        bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.8, "alpha": 0.85},
    )


def points(ax, sites, labels=False):
    for code, p in sites.items():
        ax.scatter(
            [p["lon"]],
            [p["lat"]],
            s=34 if labels else 50,
            marker="o" if code[0] == "9" else "^",
            facecolor=SITE,
            edgecolor="#feffff",
            lw=0.7,
            zorder=18,
        )


def draw():
    g = input_arrays()
    keep = (g.lon[g.tri] < CFG["east_of"]).all(axis=1) & ~mesh.on_land(g, OUTLINES)
    fine = g.tri[keep]
    report = json.loads(Path("pockets.json").read_text())["cases"]
    active = report["active"]
    sites = active["sites"]
    east = active["mapped_omissions"][0]
    red = sites["9414523"]
    ax_opts = (
        {"lon": red["lon"], "lat": red["lat"], "half_height": 0.016},
        {"lon": east["mean_lon"], "lat": east["mean_lat"], "half_height": 0.01},
    )
    fig, axs = plt.subplots(2, 3, figsize=(13.6, 8.3))
    fig.patch.set_facecolor("white")
    fig.subplots_adjust(
        left=0.025, right=0.975, wspace=0.08, hspace=0.18, top=0.87, bottom=0.115
    )
    fig.text(
        0.025,
        0.963,
        "Where the coarser grid keeps water",
        fontsize=20,
        color=INK,
        weight="bold",
        va="top",
    )
    fig.text(
        0.025,
        0.918,
        "January 2021 SFBOFS bathymetry    /    NOAA triangle edges shown at each enlargement    /    North is up",
        fontsize=11,
        color=INK,
        va="top",
    )
    for i, (key, label) in enumerate(
        (("unrepaired", "Before repairs"), ("active", "Sturgeon settings"))
    ):
        m = native(key)[0]
        missing = np.load(WORK / ("missing-" + key + ".npy"))
        for j, ax in enumerate(axs[i]):
            if j:
                title = "Redwood City" if j == 1 else "Largest remaining omission"
                configure(ax, title, **ax_opts[j - 1])
            else:
                configure(
                    ax, label + "   ·   Bay and coast", -122.41, 37.822, 0.42, True
                )
            footprint(ax, m, m.tri, BLUE, j > 0)
            if j:
                footprint(ax, g, g.tri[missing], ORANGE)
                border(ax, g, fine)
            else:
                t = g.tri[missing]
                ax.scatter(
                    g.lon[t].mean(axis=1),
                    g.lat[t].mean(axis=1),
                    s=3,
                    c=ORANGE,
                    linewidths=0,
                )
                for d in ax_opts:
                    x, y = d["lon"], d["lat"]
                    ax.scatter(
                        [x],
                        [y],
                        marker="s",
                        s=150,
                        facecolors="none",
                        edgecolors=GREEN,
                        zorder=17,
                    )
            points(ax, sites, True)
    handles = [
        Patch(facecolor=BLUE, label="Coarse grid"),
        Line2D([], [], lw=1, color=INK, label="Fine shoreline"),
        Patch(facecolor=ORANGE, label="Missed triangles by centre"),
        Line2D([], [], marker="o", ls="", color=SITE, label="Tide gauge"),
        Line2D([], [], marker="^", ls="", color=SITE, label="Current meter"),
        Line2D(
            [],
            [],
            marker="s",
            ls="",
            markerfacecolor="none",
            color=GREEN,
            label="Detail",
        ),
    ]
    fig.legend(
        handles=handles,
        loc="lower center",
        ncol=len(handles),
        frameon=False,
        bbox_to_anchor=(0.5, 0.048),
        fontsize=10,
    )
    fig.text(
        0.5,
        0.028,
        "An orange triangle can overlap retained water. Its centre lies outside the coarser mesh. The outline is survey support, not a present-day waterline.",
        fontsize=9.5,
        color=INK,
        ha="center",
    )
    fig.savefig("footprint.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    draw()
