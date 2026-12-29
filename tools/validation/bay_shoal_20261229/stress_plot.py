"""Inspect the prior-fit lunar tide at the same five supported gauges."""

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from prism_mesh import STORE
from prism_plot import EXTENT, decorate, mark

from shoal_modes import ATLAS, survey

POINTS = {
    "9414290": (-22, -19),
    "9415102": (-35, -15),
    "9415144": (-33, 12),
    "9414523": (-44, 18),
    "9414750": (17, -20),
    "9414863": (17, 6),
}


def locations(ax, title, points):
    ax.set_xlim(537, 599)
    ax.set_ylim(4137, 4236)
    decorate(ax, title)
    mark(ax, points, POINTS)


def main():
    grid, points, ref = survey("parts")
    patch = grid["ids"]
    with np.load(ATLAS / "m2-parts.npz", allow_pickle=False) as src:
        base = src["level"]
    with np.load(STORE / "m2-compound.npz", allow_pickle=False) as src:
        test = src["level"]
    assert abs(base[ref] - test[ref]) < 1.0e-10
    a, b = abs(base) * 100, abs(test) * 100
    delta = b - a
    fig, axes = plt.subplots(1, 3, figsize=(15, 8), layout="constrained")
    for ax, title, val in zip(
        axes,
        ("Fixed bottom drag", "Eight-constituent drag", "Change in amplitude"),
        (a, b, delta),
        strict=True,
    ):
        change = val is delta
        pixels = np.where(patch >= 0, val[patch], np.nan)
        lim = max(1.0, np.ceil(np.nanmax(abs(delta))))
        colors = ax.imshow(
            pixels,
            extent=EXTENT,
            origin="lower",
            interpolation="nearest",
            vmin=-lim if change else 0.0,
            vmax=lim if change else np.ceil(max(max(a), max(b))),
            cmap="RdBu_r" if change else "viridis",
        )
        locations(ax, title, points)
        bar = fig.colorbar(
            colors, ax=ax, orientation="horizontal", pad=0.04, shrink=0.95
        )
        bar.set_label("Centimetres" if change else "Amplitude (cm)")
    fig.suptitle("How the main lunar tide responds to bottom drag", fontsize=17)
    fig.supxlabel(
        "2022 San Francisco harmonics   •   600 m patches   •   Red indicates a larger amplitude after the change",
        fontsize=10,
    )
    fig.savefig("stress.png", dpi=135)
    plt.close(fig)


if __name__ == "__main__":
    main()
