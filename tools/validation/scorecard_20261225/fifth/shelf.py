"""Raritan shelf response. Independently derived shore correction, full pairs and peak-only."""

import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import storm
import tifffile
from scipy.ndimage import label
from storm import WIND, compare, paths, raw, wind
from surge import (
    DATA,
    KB,
    SA,
    continuation,
    inputs,
    level,
    run,
    save,
    stamp,
)
from wave_bound import offshore

HERE = Path(__file__).resolve().parent


def grid(scale, extent=-74.003, min_depth=0, flood=False):
    with tifffile.TiffFile(DATA / "fifth" / "raritan.tif") as f:
        meta = f.geotiff_metadata
        sx, sy, _ = meta["ModelPixelScale"]
        x0, y0 = meta["ModelTiepoint"][3:5]
        h = -f.asarray()
    n = h.shape[0] // scale
    m = int((extent - x0) / sx) // scale
    h = np.nanmean(
        h[: n * scale, : m * scale].reshape(n, scale, m, scale), axis=(1, 3)
    )[::-1]
    x = x0 + (np.arange(m) + 0.5) * scale * sx
    y = y0 - (np.arange(n)[::-1] + 0.5) * scale * sy
    dx = 111195 * sx * scale * np.cos(np.deg2rad(40.49))
    dy = 111195 * sy * scale
    cc, _ = label(h > 0.15)
    wet = cc == cc[np.argmin(abs(y - 40.49)), np.argmin(abs(x + 74.13))]
    assert np.count_nonzero(wet) > 0.12 * wet.size
    depth = np.where(wet, h, 0)
    opens = np.flatnonzero(wet[:, -1] & (y >= 40.476) & (y < 40.587)) * m + m - 1
    assert len(opens) >= 3
    coords = [
        raw("sandy" + s)["features"][0]["geometry"]["coordinates"] for s in (KB, SA)
    ] + [[-74.125, 40.492], [-74.258, 40.495], [-74.0094, 40.47854]]
    probe = []
    locations = []
    for lon, lat in coords:
        d = np.hypot(
            (x[None, :] - lon) * dx / sx / scale, (y[:, None] - lat) * dy / sy / scale
        )
        i = np.argmin(np.where(wet & (depth >= min_depth), d, np.inf))
        r, c = divmod(i, m)
        assert wet[r, c] and d[r, c] < 2500 and depth[r, c] >= min_depth
        probe.append(int(i))
        locations.append([x[c], y[r], float(h[r, c]), d[r, c]])
    cfg = {
        "nx": m,
        "ny": n,
        "depth": depth.ravel().tolist(),
        "dx": dx,
        "dy": dy,
        "open": opens.tolist(),
        "probes": probe,
    }
    if flood:
        banks, _ = label(h > -5)
        assert banks.ravel()[probe[0]] > 0
        active = banks == banks.ravel()[probe[0]]
        cfg.update(active=active.ravel().tolist(), depth=h.ravel().tolist())
    return cfg, locations


def shelf(event, sea, t, scale, stress, min_depth=0, flood=False):
    cfg, locations = grid(scale, min_depth=min_depth, flood=flood)
    at = np.arange(t[0] - 86400, t[-1] + 1, 360)
    ta, height = np.array(sea).T
    assert ta[0] <= at[0] and ta[-1] >= at[-1] - 360
    obs = raw(event + WIND)["data"]
    st, speed, theta = np.array(
        [
            (stamp(v["t"]), float(v["s"]), np.radians(float(v["d"])))
            for v in obs
            if v["s"] and v["d"]
        ]
    ).T
    cd = (
        0.0015
        if stress == "fixed"
        else 0.001 * np.clip(0.49 + 0.065 * speed, 0.75, 2.64)
    )
    accel = -cd * speed**2 * 1.225 / 1025
    if stress == "calm":
        accel[:] = 0
    tx, ty = [np.interp(at, st, accel * k) for k in (np.sin(theta), np.cos(theta))]
    cfg.update(
        sea=np.interp(at, ta, height).tolist(),
        tx=tx.tolist(),
        ty=ty.tolist(),
        dtout=360,
        dt=6 if scale >= 6 else 3,
        drag=0.0025,
    )
    res = subprocess.run(
        ["node", str(HERE / "coast.mjs")],
        input=json.dumps(cfg, allow_nan=False),
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode:
        raise RuntimeError(res.stderr[-550:])
    result = json.loads(res.stdout)
    z = np.array(result.pop("result"))[-len(t) :]
    assert (
        result["closure"] < 1.0e-9 and result["lost"] == 0 and result["peakCourant"] < 1
    ), result
    result.update(probes=locations, dx=cfg["dx"], dy=cfg["dy"])
    result["shallow"] = [
        int(np.count_nonzero(z[:, i] + loc[2] < 0.05))
        for i, loc in enumerate(locations)
    ]
    return z, result


def assess(base, key, t, z, plain, calm=None):
    result = {}
    for i, site in enumerate((KB, SA) if key == "sandy" else (KB,)):
        ctrl = compare(base, key, site, t, plain[site])
        adj = wind(key, list(paths())[: i + 1], t)
        methods = {}
        cases = [
            ("grid", z[:, i] - plain[site]),
            ("shore", adj + z[:, i] - z[:, i + 2]),
        ]
        if calm is not None:
            # Isolate the wind response using the same tidal drive, including wetting.
            cases.append(("response", z[:, i] - calm[:, i]))
            stress_test, _ = offshore(key, t)
            cases.append(("offshore_sensitivity", z[:, i] - plain[site] + stress_test))
        for name, rise in cases:
            # Apply the identical wind availability and station masks to both models.
            v = np.where(np.isfinite(adj), rise, np.nan)
            with patch.object(storm, "wind", return_value=v):
                sc = compare(base, key, site, t, plain[site])
            assert sc["wind"]["n"] == ctrl["wind"]["n"]
            methods[name] = sc
        result[site] = dict(previous=ctrl, **methods)
    return result


def execute(key, mode, scale, stress):
    base, frozen = inputs()
    sea = continuation(frozen, mode) if key == "sandy" else level(key, "8531680")
    t, plain, _ = run(base, key, sea)
    if stress == "flood":
        z, checks = shelf(key, sea, t, scale, "wind", 2, True)
        calm = None
    elif stress == "subtidal":
        z, checks = shelf(key, sea, t, scale, "wind", 2)
        calm, null = shelf(key, sea, t, scale, "calm", 2)
        checks["calm"] = null
        setup, gap = offshore(key, t)
        checks["offshore"] = {"max_setup": float(np.max(setup)), "max_gap_s": gap}
    else:
        z, checks = shelf(key, sea, t, scale, stress)
        calm = None
    result = assess(base, key, t, z, plain, calm)
    result["checks"] = checks
    print(
        key,
        scale,
        stress,
        [
            (
                site,
                [
                    (
                        k,
                        v["wind"].get("delta_m"),
                        v["wind"].get("lag_min"),
                        v.get("peak_only", {}).get("difference_m"),
                        v.get("peak_only", {}).get("lag_minutes"),
                    )
                    for k, v in r.items()
                ],
            )
            for site, r in result.items()
            if site in (SA, KB)
        ],
        flush=True,
    )
    save(f"coast_{key}_{mode}_{scale}_{stress}", result)


if __name__ == "__main__":
    execute(sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4])
