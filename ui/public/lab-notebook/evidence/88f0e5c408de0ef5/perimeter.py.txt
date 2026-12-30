"""Recover a finite triangular loop and a shallow entrance on the 10 m wet grid."""

import json
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from connection import WINDOW
from passages import OLD
from routes import trace
from scipy.ndimage import label
from scipy.spatial import cKDTree
from surveys import landscape

ROOT = Path(__file__).resolve().parent
PREV = ROOT.parent / "delta_franks_channels_20261230"
NAMES = ("AB", "BC", "CA", "DA")


def topology(wet):
    info = json.loads((PREV / "tree.json").read_bytes())["masks"]["mapped"]
    cross = info["strip"]["between"]
    ne = np.asarray(cross["northeast-1"]["path_rc"])
    sw = np.asarray(cross["southwest-1"]["path_rc"])
    q = np.asarray(info["tests"]["deep-1-end"]["arms"]["268"]["path_rc"])
    a, b = np.array(json.loads((OLD / "junction.json").read_bytes())["arms"]["264"])
    axis = (b - a) / np.linalg.norm(b - a)
    direction = np.array([-axis[1], axis[0]])
    j = int(np.argmin(np.linalg.norm(sw - q[0], axis=1)))
    e = int(np.argmax(ne @ direction))
    w = int(np.argmin(sw @ direction))
    assert 0 < j < w < len(sw) - 1 and 0 < e < len(ne) - 1
    # Join the loop to the closest point of the existing surveyed 268 path.
    connector = np.column_stack(
        trace(np.where(wet >= 1.0, wet, 0.0), tuple(sw[j]), tuple(q[0]), "short")
    )
    print("connected", connector.tolist())
    d = np.r_[0.0, 10 * np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    spur = q[: np.argmin(abs(d - 300.0)) + 1]
    spur = np.vstack((connector[:-1], spur))
    assert len(np.unique(spur, axis=0)) == len(spur)
    routes = [
        np.vstack((sw[j::-1], ne[1 : e + 1])),
        np.vstack((ne[e:], sw[-2 : w - 1 : -1])),
        sw[w : j - 1 : -1],
        spur[::-1],
    ]
    assert all(
        np.array_equal(u[-1], v[0])
        for u, v in zip(routes[:3], routes[1:3] + routes[:1], strict=True)
    )
    return routes


def profile(paths, wet, cap, n):
    steps = [
        np.r_[0.0, 10.0 * np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
        for path in paths
    ]
    # Assign ties in the order of the four paths. The same cell is never reused.
    rr, cc = np.nonzero(wet > 0)
    points = np.column_stack([rr, cc])
    tables = [cKDTree(path).query(points) for path in paths]
    owner = np.argmin(np.stack([p[0] for p in tables]), axis=0)
    assigned = np.full(wet.shape, -1)
    out = {}
    for i, (p, d) in enumerate(zip(paths, steps, strict=True)):
        dist, idx = tables[i]
        within = (owner == i) & (dist * 10.0 <= cap)
        near = np.zeros(wet.shape, bool)
        near[rr[within], cc[within]] = True
        zone, _ = label(near, np.ones((3, 3)))
        local = zone[tuple(p.T)]
        assert np.all(local[1:-1] > 0)
        valid = within & np.isin(zone[rr, cc], np.unique(local[local > 0]))
        assert np.all(assigned[rr[valid], cc[valid]] == -1)
        assigned[rr[valid], cc[valid]] = i
        count = round(d[-1] / 100.0)
        size = d[-1] / count
        sec = np.minimum((d[idx[valid]] / size).astype(int), count - 1)
        volume = 100.0 * np.bincount(
            sec, weights=wet[rr[valid], cc[valid]], minlength=count
        )
        surface = 100.0 * np.bincount(sec, minlength=count)
        assert np.all(volume > 0)
        area = volume / size
        width = surface / size
        radius = area / (width + 2.0 * area / width)
        out[NAMES[i]] = {
            "length_m": float(d[-1]),
            "area_m2": area.tolist(),
            "width_m": width.tolist(),
            "surface_m2": float(surface.sum()),
            "volume_m3": float(volume.sum()),
            "depth_m": (area / width).tolist(),
            "radius_m": radius.tolist(),
            "inertia": float(np.sum(size / (9.81 * area))),
            "friction": float(np.sum(size * n * n / (area**2 * radius ** (4.0 / 3.0)))),
        }
    assert sum(v["surface_m2"] for v in out.values()) == 100.0 * np.count_nonzero(
        assigned != -1
    )
    return out, assigned


def recover(inputs):
    _x, _y, z, _, _, _, _, mapped, _, sha = landscape(inputs)
    assert sha == json.loads((OLD / "geometry.json").read_bytes())["receipt"]["water"]
    z = z[WINDOW].astype(float)
    wet = np.where(mapped[WINDOW] & (z < 0) & (z > -200), -z, 0.0)
    with ZipFile(inputs / "extract.zip") as f:
        geo = json.loads(f.read("geometry.json"))
    rough = {v["manning"] for v in geo["elements"] if v["id"] in (264, 265, 268)}
    assert len(rough) == 1
    n = rough.pop()
    paths = topology(wet)
    for p in paths:
        assert np.all(wet[tuple(p.T)] >= 1.0)
        assert np.all(np.max(abs(np.diff(p, axis=0)), axis=1) == 1)
        assert np.all(wet[p[:-1, 0], p[1:, 1]] > 0.0)
        assert np.all(wet[p[1:, 0], p[:-1, 1]] > 0.0)
    out = {
        "path_rc": {k: p.tolist() for k, p in zip(NAMES, paths, strict=True)},
        "manning": n,
    }
    for width in (40, 20):
        geometry, _mask = profile(paths, wet, width, n)
        out[str(width)] = geometry
        print(
            width,
            {
                k: (
                    round(v["length_m"]),
                    round(v["volume_m3"]),
                    round(min(v["area_m2"])),
                )
                for k, v in geometry.items()
            },
        )
    return out


if __name__ == "__main__":
    out = recover(Path(sys.argv[1]))
    (Path(sys.argv[2]) / "geometry.json").write_text(
        json.dumps(out, indent=2, allow_nan=False) + "\n"
    )
