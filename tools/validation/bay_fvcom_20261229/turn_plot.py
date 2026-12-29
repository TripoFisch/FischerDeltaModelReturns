"""Rotation sensitivity on the coarsened native grid."""

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.tri as mtri
from prism_mesh import PROJ
from prism_plot import decorate, mark

from hydraulic_checks import native
from native_grid import WORK

POINTS = {
    "9414290": (-22, -19),
    "9415102": (-35, -15),
    "9415144": (-33, 12),
    "9414523": (-44, 18),
    "9414750": (17, -20),
    "9414863": (17, 6),
}


def field(key):
    with np.load(WORK / ("velocity-" + key + ".npz"), allow_pickle=False) as data:
        return data["stage"], data["triangles"]


def main():
    m, _, record = native()
    import shoal_modes

    old = shoal_modes.geometry()["parts"]["stations"]
    x, y = PROJ.transform(m.lon, m.lat)
    z, ix = field("native")
    other, j = field("no_turn")
    assert np.array_equal(ix, j)
    tri = mtri.Triangulation(x / 1000, y / 1000, m.tri[ix])
    probe = record["sites"]["9414290"]
    z0 = z[probe["node_ids"]] @ probe["weights"]
    phase = -np.angle(z / z0) * 60 * 12.4206012 / (2 * np.pi)
    diff = 100 * (abs(z) - abs(other))
    change = max(np.ceil(max(abs(diff))), 1.0)
    fg, axes = plt.subplots(1, 3, figsize=(15, 8), layout="constrained")
    jobs = [
        (100 * abs(z), "Lunar tide amplitude", "Centimetres", "viridis", 0, None),
        (phase, "Peak delay from San Francisco", "Minutes", "plasma", None, None),
        (
            diff,
            "Amplitude change with rotation",
            "Centimetres",
            "RdBu_r",
            -change,
            change,
        ),
    ]
    for ax, (val, title, unit, pal, lo, hi) in zip(axes, jobs, strict=True):
        color = ax.tripcolor(tri, val, shading="gouraud", cmap=pal, vmin=lo, vmax=hi)
        ax.set_xlim(537, 599)
        ax.set_ylim(4137, 4236)
        decorate(ax, title)
        mark(ax, old, POINTS)
        bar = fg.colorbar(color, ax=ax, orientation="horizontal", pad=0.04, shrink=0.95)
        bar.set_label(unit)
    fg.suptitle("Rotation changes the tide on different shores", fontsize=17)
    fg.supxlabel(
        "Coarsened January 2021 SFBOFS mesh   •   2022 tide fit at San Francisco   •   Red indicates an increase with rotation",
        fontsize=10,
    )
    fg.savefig("turn.png", dpi=135)
    plt.close(fg)


if __name__ == "__main__":
    main()
