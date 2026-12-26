"""One-way nested wetting and drying on a subgrid NAVD88 shoreline."""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from gates import read
from scipy.ndimage import label
from support import DATA, save

KB = (-74.1475, 40.4491666666667)
HERE = Path(__file__).resolve().parent


def grid(source, s):
    # Cell footprints 3s by 2s native pixels. Retain each elevation.
    with np.load(DATA / "thirteenth/keansburg.npz") as tile:
        x, y, z = (tile[k] for k in ["x", "y", "bed"])
    px, py = 3 * s, 2 * s
    nx = 1440 // px
    # Centre the station footprint on a connected one-metre channel pixel.
    left = 144 + px // 2 - 11
    bottom = py // 2
    ny = round(((source["y"] - y[0]) / (y[1] - y[0]) + 0.5) / py)
    assert (ny + 1) * py <= len(y)
    dx = 111195 * np.cos(np.deg2rad(KB[1])) * np.diff(x)[0] * px
    dy = 111195 * np.diff(y)[0] * py
    xx = x[left : left + 1440].reshape(nx, px).mean(1)
    yy = y[bottom : bottom + ny * py].reshape(ny, py).mean(1)
    assert source["x"][0] <= xx.min() and xx.max() <= source["x"][-1]
    sub = z[bottom : bottom + ny * py, left : left + 1440]
    blocks = sub.reshape(ny, py, nx, px).transpose(0, 2, 1, 3).reshape(-1, py, px)
    g, _ = label(sub < -1.0)
    good = g == g[-1, sub.shape[1] // 2]
    assert g[-1, sub.shape[1] // 2] > 0
    dist = np.hypot(
        (x[None, left : left + 1440] - KB[0]) * dx / (px * np.diff(x)[0]),
        (y[bottom : bottom + ny * py, None] - KB[1]) * 111195,
    )
    j, i = np.unravel_index(np.argmin(np.where(good, dist, np.inf)), dist.shape)
    probe = int(j // py * nx + i // px)
    assert abs(j + bottom - 719) <= 1 and abs(i + left - 853) <= 1
    cells = blocks.reshape(-1, px * py)
    d = -cells.mean(1)
    active = cells.min(1) < 6
    ocean = np.arange(len(d) - nx, len(d))
    assert active[ocean].all() and d[ocean].min() > 0
    ridges = []
    for k in np.flatnonzero(active):
        if k % nx < nx - 1 and active[k + 1]:
            ridges.append(np.maximum(blocks[k, :, -1], blocks[k + 1, :, 0]).tolist())
        if k + nx < len(d) and active[k + nx]:
            ridges.append(np.maximum(blocks[k, -1, :], blocks[k + nx, 0, :]).tolist())
    # Offshore cross section. Apply the measured-in-model boundary
    # across its width, keeping tide-gauge records out of this solve.
    sec = np.array([np.interp(xx, source["x"], h) for h in source["z"]])
    t = len(sec)
    # Also sample at the original model's primary offshore location.
    cfg = {
        "nx": nx,
        "ny": ny,
        "dx": dx,
        "dy": dy,
        "depth": d.tolist(),
        "open": ocean.tolist(),
        "north": [],
        "section": sec.tolist(),
        "sea": sec.mean(1).tolist(),
        "tx": source["tx"],
        "ty": source["ty"],
        "battery": [0] * t,
        "river": probe,
        "discharge": [0] * t,
        "dtout": 360,
        "dt": {6: 2, 8: 2.5, 12: 4}[s],
        "drag": 0.0025,
        "transport": True,
        "velocity": True,
        "vector": True,
        "rotation": True,
        "active": active.tolist(),
        "terrain": [c.tolist() if a else None for c, a in zip(cells, active)],
        "ridges": ridges,
        "probes": [probe],
    }

    def position(k):
        r, c = divmod(k, nx)
        return [
            xx[c],
            yy[r],
            float(np.hypot((xx[c] - KB[0]) * 84620, (yy[r] - KB[1]) * 111195)),
        ]

    xy = position(probe)
    meta = {
        "xy": xy,
        "node_distance": float(dist[j, i]),
        "bed": float(sub[j, i]),
        "minimum": float(cells[probe].min()),
        "dx": dx,
        "dy": dy,
        "dt": cfg["dt"],
        "shape": [ny, nx],
        "edge_m": (yy[-1] - source["y"]) * 111195,
    }
    return cfg, meta, xx, yy


def run(event, scale, s):
    section = read(f"section_{event}_{scale}")
    parent = next(
        (HERE.parent / "twelfth/evidence").glob(
            f"ocean_*-direction_{event}_{scale}.json"
        )
    )
    loc = json.loads(parent.read_bytes())["locations"][0]
    cfg, meta, xx, yy = grid(section, s)
    k = int(abs(yy - loc[1]).argmin() * len(xx) + abs(xx - loc[0]).argmin())
    cfg["probes"].append(k)
    meta["old_xy"] = [xx[k % len(xx)], yy[k // len(xx)]]
    assert (
        abs(
            max(z[0] for z in section["coarse"][240:])
            - json.loads(parent.read_bytes())["propagation"][5]["level"]
        )
        < 1e-9
    )
    print(meta, flush=True)
    p = subprocess.run(
        ["node", str(HERE.parent / "ninth/momentum.mjs"), "--momentum"],
        input=json.dumps(cfg, allow_nan=False),
        capture_output=True,
        text=True,
        check=False,
    )
    if p.returncode:
        raise RuntimeError(p.stderr[-600:])
    result = json.loads(p.stdout)
    assert (
        result["lost"] == 0
        and result["peakCourant"] < 1
        and result["closure"] < 1e-9
        and result["limited"] == 0
    ), result["peakCourant"]
    z = np.array(result.pop("result"))[240:]
    result.pop("storageSeries")
    save(
        f"shore_{event}_{scale}_{s}",
        {
            "meta": meta,
            "checks": result,
            "gate": z[:, 0].tolist(),
            "old": z[:, 1].tolist(),
        },
    )


if __name__ == "__main__":
    run(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
