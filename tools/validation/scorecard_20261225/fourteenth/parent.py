"""Extract incident wave fluxes on a ring around the nested grid."""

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


def run(event, scale):
    original = ocean.pack
    saved = {}

    def pack(cfg, scale, scheme):
        base = original(cfg, scale, scheme)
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
        assert read(name, HERE.parent / "thirteenth/evidence") == row
        save("incident_" + event + "_" + str(scale), saved)
        save(name, row)

    def execute(*args):
        with (
            patch.object(ocean, "HERE", HERE),
            patch.object(ocean, "pack", pack),
            patch.object(ocean, "save", capture),
        ):
            ocean.run(*args)

    with patch.object(outer.direction, "run", execute):
        outer.run(event, scale)


if __name__ == "__main__":
    run(sys.argv[1], int(sys.argv[2]))
