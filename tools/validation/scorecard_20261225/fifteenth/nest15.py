"""Propagate modeled side stages, pressure and gate opening scenarios."""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from gates import read
from shore import grid
from support import save

HERE = Path(__file__).resolve().parent


from gradient import pressure


def flanks(cfg, inc, history):
    # Stop at the first dry bank. Never prescribe stages on a floodplain,
    # an isolated creek or a partially dry interpolation stencil.
    lookup = {j: i for i, j in enumerate(history["wet"])}
    z = np.asarray(history["edge"])
    nx, ny = cfg["nx"], cfg["ny"]
    added = []
    for col in (0, nx - 1):
        start = len(added)
        for j in range(ny - 2, -1, -1):
            k = j * nx + col
            if not cfg["active"][k] or min(-v for v in cfg["terrain"][k]) < 0.15:
                break
            weights = inc["weights"][str(k)]
            if not all(i in lookup for i, w in weights):
                break
            added.append(sum(w * z[:, lookup[i]] for i, w in weights))
            cfg["open"].append(k)
        assert len(added) > start
    cfg["section"] = np.column_stack([np.array(cfg["section"]), *added]).tolist()
    return len(added)


def portal(cfg, mode):
    k = cfg["probes"][0]
    nx = cfg["nx"]
    faces = [
        (i, j)
        for i, a in enumerate(cfg["active"])
        if a
        for j in [i + 1, i + nx]
        if j < len(cfg["active"]) and (j != i + 1 or j % nx) and cfg["active"][j]
    ]
    e = faces.index((k, k + 1))
    assert len(faces) == len(cfg["ridges"])
    # The entrance turns east immediately inland of the downstream gauge.
    # Represent only the documented clear span. Keep the adjacent bank
    # ridge elevations and flow paths, including possible overtopping.
    bed = np.sort(cfg["ridges"][e])
    steps = 256
    width = cfg["dy"]
    n = 2 * round(9.144 / width * steps / 2)
    assert 0 < n < steps // 2 and bed.min() < 0
    original = bed[np.floor((np.arange(steps) + 0.5) / steps * len(bed)).astype(int)]
    profiles = []
    for state in range(3):
        z = original.copy()
        z[n * state // 2 : n] = 100.0
        profiles.append(z.tolist())
    cfg["ridges"][e] = profiles[-1]
    cfg["structure"] = {"face": e, "outside": k, "mode": mode, "profiles": profiles}
    return {
        "face": e,
        "span": n * width / steps,
        "minimum": bed.min(),
        "bank_extent": width,
    }


def run(event, scale, s, mode):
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

    inc = read(f"incident_{event}_{scale}")
    cfg.update(waves=inc["waves"], weights=inc["weights"][str(s)], flux=inc["flux"])
    flags = mode.split("-")
    if "side" in flags:
        meta["flanks"] = flanks(cfg, cfg, read(f"flanks_{event}_{scale}"))
    if "air" in flags:
        assert event == "sandy"
        cfg["pressure"] = pressure(cfg)
    if flags[-1] in ("shut", "free", "stage"):
        meta["portal"] = portal(cfg, flags[-1])
    cfg["probes"].append(cfg["probes"][0] + 1)
    p = subprocess.run(
        ["node", str(HERE / "tidegate.mjs"), "--nest"],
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
        f"{mode}_{event}_{scale}_{s}",
        {
            "meta": meta,
            "checks": result,
            "gate": z[:, 0].tolist(),
            "old": z[:, 1].tolist(),
            "inside": z[:, 2].tolist(),
        },
    )


if __name__ == "__main__":
    run(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
