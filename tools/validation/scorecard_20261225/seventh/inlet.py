"""Resolve both sides of the Narrows with separate sea, harbour and river ports."""

import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import storm
import tifffile
from scipy.ndimage import label
from storm import KB, SA, WIND, compare, interpolate, level, raw, stamp, usgs
from support import DATA, save, utc
from surge import continuation, inputs, run
from traces import pack

SOURCE = "https://www.gmrt.org/services/GridServer?minlongitude=-74.39&maxlongitude=-73.90&minlatitude=40.385&maxlatitude=40.708&format=geotiff&resolution=high&layer=topo"
HERE = Path(__file__).resolve().parent


def domain(scale, mode, east_limit=-73.965):
    with tifffile.TiffFile(DATA / "seventh/harbor.tif") as f:
        meta = f.geotiff_metadata
        sx, sy, _ = meta["ModelPixelScale"]
        x0, y0 = meta["ModelTiepoint"][3:5]
        h = -f.asarray()
    # Stop at Battery Park. Keep the same bay cut in the sealed comparison.
    north = 40.7 if mode != "sealed" else 40.61
    i = int((y0 - north) / sy)
    j = scale
    n = int((north - 40.39) / sy) // scale
    m = (int((east_limit - x0) / sx) - j) // scale
    block = h[i : i + n * scale, j : j + m * scale].reshape(n, scale, m, scale)
    assert np.isfinite(block).all()
    depth = block.mean((1, 3))[::-1]
    x = x0 + sx * (j + (np.arange(m) + 0.5) * scale)
    y = y0 - sy * (i + (np.arange(n)[::-1] + 0.5) * scale)
    dx = sx * scale * 111195 * np.cos(np.radians(40.54))
    dy = sy * scale * 111195
    X, Y = np.meshgrid(x, y)

    def distance(lon, lat):
        return np.hypot((X - lon) * dx / (sx * scale), (Y - lat) * dy / (sy * scale))

    # End the ocean boundary on the seaward side of Sandy Hook rather than
    # imposing a water level down its bay side. No imposed levels in Newark Bay.
    off = (Y < 40.467) & (X > -74.001)
    connected, _ = label((depth > (-5 if mode == "banks" else 0.15)) & ~off)
    group = connected.flat[distance(-74.13, 40.49).argmin()]
    assert group
    active = connected == group
    east = np.zeros_like(active)
    east[:, -1] = (y >= 40.467) & (y < 40.58)
    east[np.flatnonzero(y >= 40.467)[0], :] = x > -74.001
    opened = np.flatnonzero(active & east & (depth > 0.15))
    upper = np.zeros_like(active)
    if mode != "sealed":
        upper[-1, :] = (x > -74.06) & (x < -73.99)
    top = np.flatnonzero(active & upper & (depth > 0.15))
    assert len(opened) >= 20 and (mode == "sealed" or len(top) >= 3)
    probes = []
    info = []

    def point(lon, lat, minimum):
        d = distance(lon, lat)
        k = int(np.argmin(np.where(active & (depth >= minimum), d, np.inf)))
        assert active.flat[k] and depth.flat[k] >= minimum and d.flat[k] < 2600, (
            lon,
            lat,
            d.flat[k],
        )
        info.append([X.flat[k], Y.flat[k], float(depth.flat[k]), d.flat[k]])
        return k

    targets = [
        raw("sandy" + s)["features"][0]["geometry"]["coordinates"] for s in (KB, SA)
    ]
    for limit in (2.0, -0.15):
        probes.extend(point(*site, limit) for site in targets)
    for site in (
        (-74.01, 40.468),
        (-74.125, 40.492),
        (-74.258, 40.495),
        (-74.05, 40.60),
    ):
        probes.append(point(*site, 1))
    # Use the same tidal Raritan branch on all grids, avoiding isolated marsh ends.
    river = point(-74.315, 40.501, 0.2)
    return {
        "nx": m,
        "ny": n,
        "dx": dx,
        "dy": dy,
        "depth": depth.ravel().tolist(),
        "active": active.ravel().tolist(),
        "probes": probes,
        "river": river,
        "open": opened.tolist(),
        "north": top.tolist(),
    }, info


def solve(cfg):
    result = subprocess.run(
        ["node", str(HERE / "ports.mjs")],
        input=json.dumps(cfg, allow_nan=False),
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        raise RuntimeError(result.stderr[-640:])
    out = json.loads(result.stdout)
    z = np.array(out.pop("result"))
    assert out["peakCourant"] < 1 and out["lost"] == 0 and out["closure"] < 1e-9
    return z, out


def travel(cfg):
    """Fastest linear shallow-water path from Sandy Hook to an open ocean face."""
    import heapq

    m = cfg["nx"]
    queue = [(0.0, cfg["probes"][4])]
    done = set()
    while queue:
        cost, i = heapq.heappop(queue)
        if i in done:
            continue
        if i in cfg["open"]:
            return cost
        done.add(i)
        for offset in (m, -m, 1, -1):
            j = i + offset
            if j < 0 or j >= len(cfg["depth"]) or not cfg["active"][j]:
                continue
            if abs(offset) == 1 and i // m != j // m:
                continue
            h = min(cfg["depth"][i], cfg["depth"][j])
            if h > 0.15:
                dl = cfg["dx"] if abs(offset) == 1 else cfg["dy"]
                heapq.heappush(queue, (cost + dl / np.sqrt(9.81 * h), j))
    raise ValueError("Sandy Hook is disconnected")


def trial(event, mode, scale=8):
    fit = mode == "hook"
    if fit:
        mode = "river"
    assert mode in ("sealed", "narrows", "banks", "river")
    cfg, locations = domain(scale, mode)
    base, frozen = inputs()
    sea = continuation(frozen, "wave") if event == "sandy" else level(event, "8531680")
    t, plain, _ = run(base, event, sea)
    at = np.arange(t[0] - 86400, t[-1] + 1, 360)
    speed = np.array(
        [
            (stamp(v["t"]), float(v["s"]), np.radians(float(v["d"])))
            for v in raw(event + WIND)["data"]
            if v["s"] and v["d"]
        ]
    )
    st, u, d = speed.T
    accel = -0.001 * np.clip(0.49 + 0.065 * u, 0.75, 2.64) * u**2 * 1.225 / 1025
    tx, ty = [np.interp(at, st, accel * k) for k in (np.sin(d), np.cos(d))]
    b = interpolate(level(event, "8518750"), at, 360)
    flow = interpolate(usgs(event, "01403060"), at, 900)
    assert np.all(np.isfinite(b + flow)) and np.min(flow) >= 0
    cfg.update(
        sea=np.interp(at, *np.asarray(sea).T).tolist(),
        battery=b.tolist(),
        tx=tx.tolist(),
        ty=ty.tolist(),
        dtout=360,
        dt=6 if scale >= 8 else 3,
        drag=0.0025,
        discharge=(flow if mode in ("banks", "river") else flow * 0).tolist(),
    )
    z, checks = solve(cfg)
    desired = np.array(cfg["sea"])
    if fit:
        # This is an inverse historical boundary. The Hook is a forcing station.
        # Never use either validation gauge to infer the offshore stage.
        from scipy.ndimage import gaussian_filter1d

        tau = travel(cfg)
        residual = desired - z[:, 4]
        delta = gaussian_filter1d(residual, sigma=tau / 360)
        cfg["sea"] = (desired + np.interp(at + tau, at, delta)).tolist()
        z, corrected = solve(cfg)
        checks = {
            "uncorrected": checks,
            "travel_seconds": float(tau),
            "initial_hook_rmse": float(np.mean(residual[-len(t) :] ** 2) ** 0.5),
            **corrected,
        }
        mode = "hook"
    z = z[-len(t) :]
    checks["hook_rmse"] = float(np.mean((desired[-len(t) :] - z[:, 4]) ** 2) ** 0.5)
    out = {
        "event": event,
        "mode": mode,
        "grid": scale,
        "dx": cfg["dx"],
        "dy": cfg["dy"],
        "ports": [len(cfg["open"]), len(cfg["north"])],
        "locations": locations,
        "checks": checks,
        "sites": {},
    }
    out["propagation"] = [
        {"level": float(np.max(v)), "time": utc(t[np.argmax(v)])}
        for v in [np.asarray(cfg["sea"])[-len(t) :], *z[:, 4:].T, *z[:, :4].T]
    ]
    for k, s in enumerate((KB, SA) if event == "sandy" else (KB,)):
        mask = np.isfinite(storm.wind(event, list(storm.paths())[: k + 1], t))
        obs = interpolate(usgs(event, s), t, 360)
        rise = np.where(mask, z[:, k] - plain[s], np.nan)
        with patch.object(storm, "wind", return_value=rise):
            score = compare(base, event, s, t, plain[s])
        assert np.min(z[:, k] + locations[k][2]) > 0.02
        target = (
            4.20624 if s == KB and event == "sandy" else score["observed"]["crest_m"]
        )
        near = z[:, k + 2]
        score["near"] = {
            "peak_error_m": float(near.max() - target),
            "time": utc(t[near.argmax()]),
            "dry_steps": int(np.sum(near + locations[k + 2][2] < 0.02)),
        }
        out["sites"][s] = score
        if event == "sandy":
            score["trace"] = {
                **pack(obs, z[:, k]),
                "first": utc(t[0]),
                "interval": 360,
                "near": near.tolist(),
            }
        print(
            mode,
            event,
            scale,
            s,
            round(
                score["wind"].get(
                    "delta_m", score.get("peak_only", {}).get("difference_m", 0)
                ),
                4,
            ),
            round(score["near"]["peak_error_m"], 4),
            round(score["wind"]["rmse"], 4),
            score["wind"].get("lag_min", score.get("peak_only", {}).get("lag_minutes")),
            flush=True,
        )
    save(f"inlet_{mode}_{event}_{scale}", out)


def mask():
    # Save the common wind-availability criterion separately. A handful
    # of valid South Amboy observations fall outside that paired mask.
    t0 = stamp("2012-10-29T06")
    t = t0 + np.arange(421) * 360
    rows = {
        s: np.flatnonzero(
            ~np.isfinite(storm.wind("sandy", list(storm.paths())[: i + 1], t))
        ).tolist()
        for i, s in enumerate((KB, SA))
    }
    save("weather", {"first": utc(t0), "interval": 360, "excluded": rows})


if __name__ == "__main__":
    if sys.argv[1] == "mask":
        mask()
        raise SystemExit
    trial(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 8)
