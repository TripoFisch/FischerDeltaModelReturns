"""Submerged momentum pathways and a local water-volume curve for every block."""

import hashlib
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from unittest.mock import patch

import numpy as np
from geometry import SHARE
from scipy import sparse
from scipy.ndimage import binary_erosion
from scipy.sparse.csgraph import dijkstra

import harmonic
from corridors import adjacency
from effective import AREA
from harness import ROOT, TARGETS, save
from terrain import STEP, X0, Y0, bed, component_wet, locate, positions
from wavegrid import PORTALS, WaveGrid, aggregate, tangent

LEV = np.arange(-30, 31) / 10.0
DX = (200, 100)
CUT = (0, 3, 4)
IDENTITY = hashlib.sha256(
    b"".join(
        Path(x).read_bytes()
        for x in (
            "coastmesh.py",
            "routes.sha256",
            "wave.sha256",
            "effective.sha256",
            "terrain.sha256",
        )
    )
).hexdigest()


@dataclass
class Fields:
    grid: WaveGrid
    curve: np.ndarray
    drag: np.ndarray
    cut: int

    def __post_init__(self):
        self.labels = np.arange(len(self.grid.storage))
        self.slopes = np.diff(self.curve, axis=0) * 10.0
        self.nominal = self.curve[30].copy()
        self.maximum = self.slopes[-1]
        self.minimum = self.slopes[0]
        assert np.all(self.maximum > 0)

    def wet_volume(self, z):
        level = np.clip(np.floor(10.0 * z).astype(np.int32) + 30, 0, 59)
        current = (
            self.curve[level, self.labels]
            + (z - LEV[level]) * self.slopes[level, self.labels]
        )
        return current

    def volume(self, z):
        if self.cut == 0:
            return self.nominal + z * self.grid.storage
        return self.wet_volume(z)


def owners(z, cut):
    wet, keep, index, graph, _, _ = adjacency(z)
    deep = component_wet(z, -float(cut))
    assert wet[deep].all()
    # The core is already its own source. Only the outside needs a label.
    border = deep & (~binary_erosion(deep))
    ids = index[border]
    _distance, _, seed = dijkstra(
        graph, directed=True, indices=ids, min_only=True, return_predecessors=True
    )
    assert np.all(seed >= 0)
    same = index[deep]
    seed[same] = same
    d = np.full(z.shape, -1, dtype=np.int32)
    d[keep] = np.flatnonzero(wet)[seed[keep[wet]]]
    assert np.all(deep.ravel()[d[keep]])
    return keep, deep, d


def pathname(dx, cut):
    return ROOT / f"motion-{dx}-{cut}.npz"


def prepare(z, assigned, dx, cut):
    keep, deep, owner = assigned
    scale = dx // STEP
    assert dx % STEP == 0
    h = np.pad(
        np.where(deep, -z, 0.0),
        ((0, (-z.shape[0]) % scale), (0, (-z.shape[1]) % scale)),
    )
    blocks, index, core, a, b, A, length, north = aggregate(h, scale)
    n = len(core)
    label = np.full(owner.shape, -1, dtype=np.int32)
    r, c = np.unravel_index(owner[keep], keep.shape)
    label[keep] = index[r // scale, c // scale]
    chosen = label[keep]
    assert np.all(chosen >= 0)
    level = z[keep]
    area = np.bincount(chosen, weights=(level < 0.0) * STEP**2, minlength=n)
    assert area.sum() == 313794400 and np.all(area >= core)
    volumes = np.array(
        [
            np.bincount(
                chosen, weights=STEP**2 * np.maximum(0.0, x - level), minlength=n
            )
            for x in LEV
        ]
    )
    assert abs(volumes[30].sum() - 2769778168.0) < 0.1
    f = len(a)
    incidence = sparse.csc_matrix(
        (np.repeat([1.0, -1.0], f), (np.r_[a, b], np.tile(np.arange(f), 2))),
        shape=(n, f),
    )
    links = tangent(n, a, b, north, A)
    site = []
    station = {}
    for k in TARGETS:
        x, y = positions()[k]
        i, j = locate(x, y)
        site.append(label[i, j])
        row, col = np.unravel_index(owner[i, j], z.shape)
        point = [X0 + (col // scale + 0.5) * dx, Y0 + (row // scale + 0.5) * dx]
        station[k] = {
            "exact": [x, y],
            "block_center": point,
            "block_offset_m": float(np.linalg.norm(np.array(point) - [x, y])),
            "inside_momentum_core": bool(deep[i, j]),
            "depth_m": -z[i, j],
        }
    assert min(site) >= 0 and len(set(site)) == len(site)
    arms = []
    ports = []
    width = []
    aperture = []
    for j, (x, y, w) in enumerate(PORTALS):
        cells = {}
        for delta in np.arange(-w / 2 + STEP / 2, w / 2, STEP):
            spot = locate(x, y + delta)
            p = label[spot]
            if z[spot] < 0.0 and p >= 0:
                cells[p] = cells.get(p, 0) + STEP
        assert sum(cells.values()) >= 0.7 * w
        values = np.array(list(cells.values()))
        arms.extend([j] * len(cells))
        ports.extend(cells)
        width.extend(values)
        aperture.extend(AREA * SHARE[j] * values / values.sum())
    assert len(set(ports)) == len(ports) and set(ports).isdisjoint(site)
    grid = WaveGrid(
        dx,
        A / length,
        A,
        area,
        a,
        b,
        incidence,
        blocks,
        np.array(ports),
        np.array(arms),
        np.array(aperture),
        np.array(site),
        np.array(width),
        north,
        links,
    )
    summary = grid.summarize()
    assert summary["connected"] == 1
    with patch.object(harmonic, "COEF", 1.0):
        eta, q, flow, count, f, w = harmonic.iterate(grid, "pressure", "vector")
    residual = harmonic.conservation(grid, eta, q, flow)
    assert max(f, w) < 1.0e-5 and residual["admissible"]
    u = flow / A
    speed = np.maximum(harmonic.SPEED_MIN, np.hypot(abs(u), abs(links @ u)))
    drag = (
        harmonic.FACTOR
        * harmonic.GRAVITY
        * harmonic.N**2
        * speed
        / grid.depth ** (4 / 3)
    )
    save_fields = {
        "identity": IDENTITY,
        "dx": dx,
        "cut": cut,
        "area": area,
        "core": core,
        "a": a,
        "b": b,
        "face_area": A,
        "depth": grid.depth,
        "width": width,
        "wet": blocks,
        "site": site,
        "ports": ports,
        "arms": arms,
        "aperture": aperture,
        "drag": drag,
        "north": north,
        "curve": volumes,
    }
    np.savez_compressed(pathname(dx, cut), **save_fields)
    return {
        "dx": dx,
        "cut": cut,
        "stations": station,
        "mesh": summary,
        "dynamic_core_plan_m2": int(core.sum()),
        "permanent_mobile_storage_fraction": core.sum() / area.sum(),
        "max_local_floodable_area_m2": np.bincount(chosen).max() * STEP**2,
        "min_permanently_wet_area_m2": float(core.min()),
        "mean_depth_m": volumes[30].sum() / area.sum(),
        "levels": {str(h): v.sum() for h, v in zip(LEV, volumes, strict=True)},
        "gate_pressure_mode": {
            "conservation": residual,
            "iterations": count,
            "flow_relative_difference": f,
            "opening_relative_difference": w,
            "max_resistance_s_inv": drag.max(),
            "min_resistance_s_inv": drag.min(),
            "stations": {
                k: harmonic.response(eta[site[j]] / harmonic.AMPLITUDE)
                for j, k in enumerate(TARGETS)
            },
        },
    }


@lru_cache(maxsize=5)
def load(dx, cut):
    with np.load(pathname(dx, cut)) as d:
        assert d["identity"].item() == IDENTITY and d["dx"] == dx and d["cut"] == cut
        a, b, area = d["a"], d["b"], d["area"]
        f = len(a)
        incidence = sparse.csc_matrix(
            (np.repeat([1.0, -1.0], f), (np.r_[a, b], np.tile(np.arange(f), 2))),
            shape=(len(area), f),
        )
        grid = WaveGrid(
            dx,
            d["depth"],
            d["face_area"],
            area,
            a,
            b,
            incidence,
            d["wet"],
            d["ports"],
            d["arms"],
            d["aperture"],
            d["site"],
            d["width"],
            d["north"],
            None,
        )
        return Fields(grid, d["curve"], d["drag"], cut)


if __name__ == "__main__":
    z, _ = bed()
    metadata = {}
    for cut in CUT:
        assigned = owners(z, cut)
        for dx in DX:
            if cut == 4 and dx == 100:
                continue
            key = f"{dx}_{cut}"
            data = prepare(z, assigned, dx, cut)
            fields = load(dx, cut)
            assert np.allclose(
                fields.wet_volume(np.zeros_like(fields.nominal)), fields.nominal
            )
            metadata[key] = data
            print(
                key,
                data["mesh"]["n"],
                data["permanent_mobile_storage_fraction"],
                data["max_local_floodable_area_m2"],
                flush=True,
            )
    save("coastal-grids", metadata)
