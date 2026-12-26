"""Tangential wind setup and pressure gradients on the open shelf boundary."""

import sys
from pathlib import Path
from unittest.mock import patch

import inlet
import numpy as np
import ocean
import outer
import spectra
from eleventh import shore as conditions
from gates import read
from support import save

HERE = Path(__file__).resolve().parent


import gradient
import parent


def offshore(cfg, base, mode):
    """Along-edge balance forced by the same external weather as the interior."""
    cells = np.asarray(cfg["open"])
    row, col = np.divmod(cells, cfg["nx"])
    x = col * cfg["dx"]
    y = row * cfg["dy"]
    dx, dy = np.diff(x), np.diff(y)
    dl = np.hypot(dx, dy)
    assert np.all(dx >= 0) and np.all(dy >= 0) and np.all(dl > 0)
    d = np.asarray(cfg["depth"])[cells]
    t = np.array(cfg["sea"])
    grad = (
        np.asarray(gradient.pressure(cfg))
        if base.get("field")
        else np.zeros((2, len(t)))
    )
    if mode == "wind":
        grad *= 0
    # At a coastal closure use one-metre minimum effective depth.
    # The open-boundary face width is not a separate source of water.
    depth = np.maximum(1.0, 0.5 * (d[:-1] + d[1:])[None, :] + t[:, None])
    tau = np.array([cfg["tx"], cfg["ty"]])
    wx, wy = [q[:, None] for q in tau]
    field = base["field"]
    if field:
        # Average the adjacent wet faces to carry the parent's actual
        # spatial wind interpolation onto each boundary segment.
        nx = cfg["nx"]
        active = cfg["active"]
        pairs = np.array(
            [
                (k, j)
                for k, a in enumerate(active)
                if a
                for j in (k + 1, k + nx)
                if j < len(active) and (j != k + 1 or j % nx) and active[j]
            ]
        )
        assert len(pairs) == len(field["west"])
        count = np.bincount(pairs.ravel(), minlength=len(active))[cells]
        assert count.min() > 0
        for j, kind in enumerate(("west", "sea")):
            a = (
                np.bincount(
                    pairs.ravel(), np.repeat(field[kind], 2), minlength=len(active)
                )[cells]
                / count
            )
            w = 0.5 * (a[:-1] + a[1:])
            for i in range(2):
                add = (
                    w[None, :]
                    * (np.asarray(field["components"][2 * j + i]) - tau[i])[:, None]
                )
                if i == 0:
                    wx = wx + add
                else:
                    wy = wy + add
    integral = grad[0, :, None] * dx + grad[1, :, None] * dy
    if mode != "air":
        integral += (wx * dx + wy * dy) / depth
    # The smooth setup adjusts over a long-wave crossing time.
    setup = np.cumsum(integral / 9.81, axis=1)
    eta = np.column_stack([np.zeros(len(t)), setup])
    if mode != "steady":
        # Establish the offshore gradient over the connected edge.
        timescale = np.sum(dl / np.sqrt(9.81 * depth), axis=1)
        for i in range(1, len(t)):
            eta[i] += (eta[i - 1] - eta[i]) * np.exp(-cfg["dtout"] / timescale[i])
    # Keep the common elevation at the inner end under the previous
    # Sandy Hook inversion. No gauge-specific time shift is applied.
    return (eta + t[:, None]).tolist(), {
        "x": (x - x[0]).tolist(),
        "y": (y - y[0]).tolist(),
        "depth": d.tolist(),
        "delta": eta[:, -1].tolist(),
        "corner": eta[:, int(x.argmax())].tolist(),
    }


def run(event, scale, mode):
    assert mode in ("shelf", "steady", "air", "wind")
    key = f"{mode}_{event}_{scale}"
    extra = {}

    def record(name, row):
        save(mode + "_" + name, row)

    original = ocean.pack
    saved = {}

    def pack(cfg, scale, scheme):
        base = original(cfg, scale, scheme)
        base["section"], extra["edge"] = offshore(cfg, base, mode)
        with patch.dict(sys.modules, {"shore": conditions}):
            w = spectra.setup(event, cfg)
        if not saved:
            saved["first"] = True
            return dict(base, waves=w)
        _, loc = inlet.domain(scale, "banks")
        j, i = divmod(cfg["probes"][0], cfg["nx"])
        y = loc[0][1] + (np.arange(cfg["ny"]) - j) * cfg["dy"] / 111195
        x = loc[0][0] + (np.arange(cfg["nx"]) - i) * cfg["dx"] / 111195 / np.cos(
            np.radians(40.54)
        )
        # The union of bilinear stencils around each refined perimeter.
        from shore import grid

        section = read(f"section_{event}_{scale}", HERE.parent / "thirteenth/evidence")
        samples = set()
        weights = {}
        for size in [6, 8, 12] if event == "sandy" and scale == 5 else [8, 12]:
            _, _, xx, yy = grid(section, size)
            edges = {}
            for r, b in enumerate(yy):
                for c, a in enumerate(xx):
                    if r not in (0, len(yy) - 1) and c not in (0, len(xx) - 1):
                        continue
                    s, t = np.searchsorted(x, a), np.searchsorted(y, b)
                    dx = (a - x[s - 1]) / (x[s] - x[s - 1])
                    dy = (b - y[t - 1]) / (y[t] - y[t - 1])
                    wts = [
                        [int((t - 1 + v) * len(x) + s - 1 + u), px * py]
                        for v, py in enumerate([1 - dy, dy])
                        for u, px in enumerate([1 - dx, dx])
                    ]
                    edges[str(r * len(xx) + c)] = wts
                    samples.update(k for k, v in wts)
            weights[str(size)] = edges
        idx = sorted(samples)
        for edges in weights.values():
            for terms in edges.values():
                for term in terms:
                    term[0] = idx.index(term[0])
        saved.update(weights=weights, waves=w, cells=idx)
        return dict(base, waves=w, samples=idx)

    def capture(name, row):
        saved.pop("first")
        saved["flux"] = row["checks"].pop("irradiance")
        save(mode + "_incident_" + event + "_" + str(scale), saved)
        save("edge_" + key, extra["edge"])
        record(name, row)

    def execute(*args):
        with (
            patch.object(ocean, "HERE", parent.HERE),
            patch.object(ocean, "pack", pack),
            patch.object(ocean, "save", capture),
        ):
            ocean.run(*args)

    with (
        patch.object(outer.direction, "run", execute),
        patch.object(outer, "save", record),
    ):
        outer.run(event, scale)


if __name__ == "__main__":
    run(sys.argv[1], int(sys.argv[2]), sys.argv[3])
