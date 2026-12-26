"""Route the same surge over revised Staten Island bathymetry."""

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


import parent

import terrain17


def run(event, scale, mode):
    assert mode in ("island", "west", "narrows", "tile", "control")
    key = f"{mode}_{event}_{scale}"
    extra = {}

    def record(name, row):
        if mode == "control":
            assert row == read(name)
        else:
            save(mode + "_" + name, row)

    normal = ocean.pack
    saved = {}

    def pack(cfg, scale, scheme):
        base, extra["edge"] = terrain17.pack(cfg, scale, scheme, mode)
        if mode == "control":
            base = normal(cfg, scale, scheme)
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
        if mode != "control":
            save(mode + "_incident_" + event + "_" + str(scale), saved)
        else:
            assert saved == read(f"incident_{event}_{scale}")
        save("edge_" + key, extra["edge"])
        record(name, row)

    def execute(*args):
        with (
            patch.object(ocean, "HERE", parent.HERE),
            patch.object(ocean, "pack", pack),
            patch.object(ocean, "save", capture),
        ):
            ocean.run(*args)

    # Use the same physical probes on both grids within each comparison.
    original = inlet.trial
    traces = []
    locations = {}

    def instrument(*args):
        previous = inlet.solve

        def observe(cfg):
            _, loc = inlet.domain(scale, "banks")
            k = cfg["nx"]
            j, i = divmod(cfg["probes"][0], k)
            r, c = np.divmod(np.arange(len(cfg["active"])), k)
            x = loc[0][0] + (c - i) * cfg["dx"] / 111195 / np.cos(np.radians(40.54))
            y = loc[0][1] + (r - j) * cfg["dy"] / 111195
            _x0, _y0, z, _ = terrain17.raster(scale, cfg["ny"], k, "island")
            bed = terrain17.blocks(z, scale).mean((1, 2))
            positions = {}
            if event == "sandy":
                ref = read(
                    "ocean_fixed-wide-audit-inverse-field-turn-pressure-advect-direction_sandy_"
                    + str(scale)
                )
                positions = {
                    n: v["cell"] for n, v in ref["checks"]["independent"].items()
                }
            points = {
                "bergen": (-74.1463, 40.6391),
                "narrows": (-74.048, 40.605),
                "amboy": (-74.2578, 40.505),
                "harbor": (-74.054, 40.655),
                "mouth": (-74.168, 40.644),
                "east": (-74.086, 40.650),
            }
            for name, (lon, lat) in points.items():
                d = 111195 * np.hypot((x - lon) * np.cos(np.radians(40.54)), y - lat)
                wet = (
                    np.array(cfg["active"])
                    & (np.array(cfg["depth"]) > 0.15)
                    & (bed < -0.15)
                )
                j0 = int(np.argmin(np.where(wet, d, np.inf)))
                positions[name] = j0
                locations[name] = [
                    float(x[j0]),
                    float(y[j0]),
                    float(d[j0]),
                    float(bed[j0]),
                    -cfg["depth"][j0],
                ]
            n = len(cfg["probes"])
            a, b = previous(dict(cfg, probes=cfg["probes"] + list(positions.values())))
            traces.append({p: a[240:, n + j].tolist() for j, p in enumerate(positions)})
            return a[:, :n], b

        with patch.object(inlet, "solve", observe):
            original(*args)

    with (
        patch.object(inlet, "trial", instrument),
        patch.object(outer.direction, "run", execute),
        patch.object(outer, "save", record),
    ):
        outer.run(event, scale)
    assert len(traces) == 2
    save("routes_" + key, {"series": traces[1], "locations": locations})


if __name__ == "__main__":
    run(sys.argv[1], int(sys.argv[2]), sys.argv[3])
