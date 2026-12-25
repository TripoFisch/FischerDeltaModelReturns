"""Directional fetch, shoaling, refraction and depth-limited radiation stress at two gauges."""

import gzip
import sys
from datetime import datetime, timezone
from unittest.mock import patch

import numpy as np
import storm
import tifffile
from storm import KB, SA, WIND, compare, paths, raw, wind
from support import DATA, experiment, save, stamp, utc
from surge import STORMS

from forcing import CACHE

G = 9.81
BEARINGS = np.radians(np.arange(0, 360, 15))
V = np.column_stack((np.sin(BEARINGS), np.cos(BEARINGS)))


def transect(site, probe):
    with tifffile.TiffFile(DATA / "fifth/raritan.tif") as f:
        h = -f.asarray().astype(float)
        meta = f.geotiff_metadata
    x0, y0 = meta["ModelTiepoint"][3:5]
    sx, sy, _ = meta["ModelPixelScale"]
    meters = 111195 * np.array([np.cos(np.deg2rad(40.49)), 1])

    def sample(xy):
        c, r = np.floor((xy - [x0, y0]) / [sx, -sy]).astype(int).T
        inside = (c >= 0) & (c < h.shape[1]) & (r >= 0) & (r < h.shape[0])
        return h[r.clip(0, h.shape[0] - 1), c.clip(0, h.shape[1] - 1)], inside

    pos = np.asarray(raw("sandy" + site)["features"][0]["geometry"]["coordinates"])
    delta = (probe[:2] - pos) * meters
    length = np.linalg.norm(delta)
    axis = delta / length
    depth, valid = sample(np.linspace(probe[:2], pos, int(np.ceil(length / 46.5)) + 1))
    assert valid.all()
    depth[0] = probe[2]
    distance = np.arange(1, 900) * 46.5
    fetch = []
    for v in V:
        xy = probe[:2] + distance[:, None] * v / meters
        d, valid = sample(xy)
        first = np.flatnonzero(~valid | (d <= 0.0))
        n = first[0] if first.size else len(d)
        # Permit Atlantic energy only on rays reaching the eastern ocean edge
        # without crossing the Hook, Staten Island or intervening dry land.
        east = n < len(d) and not valid[n] and xy[n, 0] > -73.971 and xy[n, 1] > 40.476
        fetch.append(
            [
                n * 46.5,
                d[:n].mean() if n else 0.0,
                float(east),
                min(d[:n]) if n else 0.0,
            ]
        )
    return depth, axis, np.asarray(fetch).T, length


def spread(angle):
    w = np.maximum(0, np.cos(angle[:, None] - BEARINGS)) ** 2
    return w / w.sum(axis=1, keepdims=True)


def buoy(event, t):
    year = STORMS[event][0][:4]
    rows = []
    with gzip.open(DATA / "fifth" / ("44065h" + year + ".txt.gz"), "rt") as f:
        assert f.readline().split()[8:12] == ["WVHT", "DPD", "APD", "MWD"]
        for row in f:
            if row.startswith("#"):
                continue
            v = row.split()
            hs, tp, d = map(float, [v[8], v[9], v[11]])
            if 0 <= hs < 99 and 0 < tp < 99 and 0 <= d <= 360:
                ts = datetime(*map(int, v[:5]), tzinfo=timezone.utc).timestamp()
                rows.append((ts, hs, tp, np.deg2rad(d)))
    a, h, p, d = np.array(rows).T
    i = np.searchsorted(a, t)
    assert min(i) > 0 and max(i) < len(a)
    use = a[i] - a[i - 1] <= 10800
    return (
        np.where(use, np.interp(t, a, h), 0),
        np.interp(t, a, p),
        np.interp(t, a, np.unwrap(d)),
        int((~use).sum()),
    )


def local_sea(speed, depth, fetch):
    # SPM 3-39 / 3-40. Wind stress factor in SI units.
    u = 0.71 * np.maximum(speed, 0.01) ** 1.23
    d = G * np.maximum(depth, 0.1) / u**2
    f = G * fetch / u**2
    a = np.tanh(0.53 * d**0.75)
    b = np.tanh(0.833 * d**0.375)
    hs = 0.283 * u**2 / G * a * np.tanh(0.00565 * f**0.5 / a)
    tp = 7.54 * u / G * b * np.tanh(0.0379 * f ** (1 / 3) / b)
    return hs, tp


def speeds(depth, period):
    w = 2 * np.pi / np.maximum(period, 1)
    r = w * w * depth / G
    x = np.sqrt(r) + r
    for _ in range(5):
        tan = np.tanh(x)
        x -= (x * tan - r) / (tan + x * (1 - tan**2))
    c = w * depth / x
    n = 0.5 * (1 + 2 * x / np.sinh(2 * x))
    return c, n


def transform(d, hs2, period, cosine, gamma):
    # Directional Hs². E/(rho g) = Hs²/16. Conserve normal energy flux
    # between breaking points and retain energy lost to breaking downstream.
    if d.shape[1] < 1:
        raise ValueError("Empty transect")
    prev = last = entrance = field = None
    flux = None
    setup = np.zeros(d.shape[0])
    dissipated = np.zeros(len(setup))
    for i, depth in enumerate(d.T):
        col = depth[:, None]
        c, n = speeds(col, period)
        if flux is None:
            sin_over_c = np.sqrt(np.maximum(0, 1 - cosine**2)) / c
            flux = hs2 * c * n * cosine
        ct = np.sqrt(np.maximum(0, 1 - (sin_over_c * c) ** 2))
        flux = np.where(ct > 1e-6, flux, 0.0)
        field = flux / np.maximum(c * n * ct, 1e-6)
        limit = np.minimum(1, (gamma * depth) ** 2 / np.maximum(field.sum(1), 1.0e-15))
        dissipated += (1 - limit) * flux.sum(1)
        flux *= limit[:, None]
        field *= limit[:, None]
        stress = (field * (n * (1 + ct * ct) - 0.5)).sum(1) / 16
        if i:
            setup -= (stress - prev) / (0.5 * (depth + last))
        else:
            entrance = field.sum(1) ** 0.5
        prev, last = stress, depth
    return setup, entrance, field.sum(1) ** 0.5, dissipated


def waves(event, site, probe, t, level):
    profile, axis, (fetch, mean, open_sea, sill), length = transect(site, probe)
    s, w, b = np.array(
        [
            (stamp(r["t"]), float(r["s"]), np.deg2rad(float(r["d"])))
            for r in raw(event + WIND)["data"]
            if r["s"] and r["d"]
        ]
    ).T
    # Smooth the vector over the preceding local wind record. No future wind.
    u = np.column_stack([np.interp(t, s, w * a) for a in (np.sin(b), np.cos(b))])
    memory = np.exp(-360 / 1800)
    for i in range(1, len(u)):
        u[i] = (1 - memory) * u[i] + memory * u[i - 1]
    speed = np.linalg.norm(u, axis=1)
    wind_weights = spread(np.arctan2(u[:, 0], u[:, 1]))
    local_h, local_t = local_sea(speed[:, None], mean + level[:, None], fetch)
    windsea = local_h**2 * wind_weights
    hs, tp, bearing, gaps = buoy(event, t)
    swell = hs[:, None] ** 2 * spread(bearing) * open_sea
    swell *= np.minimum(
        1,
        (0.6 * np.maximum(0, sill + level[:, None])) ** 2
        / np.maximum(hs[:, None] ** 2, 1e-15),
    )
    normal = np.maximum(0, V @ axis)
    depths = level[:, None] + profile
    supported = depths.min(1) > 0.15
    safe = np.maximum(0.15, depths)
    diag = {
        "length": length,
        "depths": profile,
        "fetch": fetch,
        "direct_rays": int(open_sea.sum()),
        "buoy_gaps": gaps,
        "unsupported": int((~supported).sum()),
        "n": len(t),
    }
    out = {}
    for label, gamma, swell_on in (
        ("local", 0.60, False),
        ("sheltered", 0.60, True),
        ("early_break", 0.45, True),
        ("late_break", 0.78, True),
    ):
        # Retain the larger directional variance to avoid counting sea twice.
        ocean = swell > windsea if swell_on else np.zeros_like(windsea, dtype=bool)
        energy = np.where(ocean, swell, windsea)
        period = np.where(ocean, tp[:, None], local_t)
        setup, h0, h1, loss = transform(safe, energy, period, normal, gamma)
        result = np.where(supported, setup, 0.0)
        peak = int(np.argmax(level + result))
        assert supported[peak] and np.isfinite(result).all()
        out[label] = result
        diag[label] = {
            "setup_at_peak": result[peak],
            "time": utc(t[peak]),
            "entrance_hs": h0[peak],
            "instrument_hs": h1[peak],
            "min_setup": result.min(),
            "max_setup": result.max(),
            "breaking_samples": int(np.sum(supported & (loss > 0))),
            "peak_depth": depths[peak, -1],
        }
    return out, diag


def run(event, name=None):
    name = name or event
    cached = np.load(CACHE / (name + ".npz"))
    t, z = cached["t"], cached["z"]
    base = experiment(105).c102_mod
    outputs = {}
    for i, site in enumerate((KB, SA) if event == "sandy" else (KB,)):
        plain = cached["plain"][i]
        adj = wind(event, list(paths())[: i + 1], t)
        cases, diag = waves(event, site, cached["probes"][i], t, z[:, i])
        ref = compare(base, event, site, t, plain)
        record = {"previous": ref}
        for mode, offset in {"grid": np.zeros(len(t)), **cases}.items():
            correction = np.where(np.isfinite(adj), z[:, i] - plain + offset, np.nan)
            with patch.object(storm, "wind", return_value=correction):
                val = compare(base, event, site, t, plain)
            assert val["wind"]["n"] == ref["wind"]["n"]
            record[mode] = val
        outputs[site] = {"cases": record, "diagnostics": diag}
        print(
            event,
            site,
            diag["direct_rays"],
            diag["sheltered"],
            record["sheltered"].get("peak_only", record["sheltered"]["wind"]),
            flush=True,
        )
    save("wave_" + name, outputs)


if __name__ == "__main__":
    for event in sys.argv[1:]:
        run(event)
