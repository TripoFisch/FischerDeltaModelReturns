"""Width from July 2022 aerial transects and alternative travel-time laws."""

import os
from pathlib import Path

import fdmr_py as f
import numpy as np
import rasterio
from scipy.ndimage import binary_closing
from scipy.stats import invgauss

from pw_source import OX, H, digest, read, save

RAW = Path(os.environ["OXRAW"])
# DWR Bulletin 132-18, Table 1-1. Gross storage and surface area.
DEPTH = 13400.0 / 320.0 * 0.3048


def widths():
    raw = RAW / "tile-pool.bin"
    record = read("imagery", OX)["receipts"]["tile-pool"]
    assert digest(raw) == record["sha256"]
    with rasterio.open(raw) as r:
        assert r.width == r.height == 1024 and r.crs.to_epsg() == 32610
        green, nir = r.read([2, 4]).astype(float)
        transform = r.transform
    route = read("path", OX)
    xy = np.array(route["path"])
    cum = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
    assert np.isclose(cum[-1], route["distance_m"]["curve"])

    def at(s):
        return np.stack([np.interp(s, cum, v) for v in xy.T], axis=1)

    centers = np.arange(100.0, cum[-1] - 99.0, 50.0)
    along = at(centers + 50.0) - at(centers - 50.0)
    normals = (
        along[:, ::-1] * np.array([-1, 1]) / np.linalg.norm(along, axis=1)[:, None]
    )
    transect = (
        at(centers)[:, None] + normals[:, None] * np.arange(-600, 601)[None, :, None]
    )
    px, py = ~transform @ (transect[..., 0], transect[..., 1])
    i = py.astype(int)
    j = px.astype(int)
    assert np.all((i >= 0) & (i < green.shape[0]) & (j >= 0) & (j < green.shape[1]))
    g = green[i, j]
    n = nir[i, j]
    profiles = {}
    for cutoff in (-0.1, 0.0, 0.1):
        wet = g - n > cutoff * (g + n)
        spans = []
        for row in wet:
            # Close gaps smaller than two coarse pixels along this
            # transect. If the center is not wet, leave the width missing.
            z = binary_closing(row, np.ones(10))
            if not z[600]:
                spans.append(None)
                continue
            lo = np.flatnonzero(~z[:600])[-1]
            hi = 600 + np.flatnonzero(~z[600:])[0]
            spans.append(int(hi - lo - 1) if lo > 5 and hi < 1195 else None)
        sizes = np.array([a for a in spans if a is not None])
        profiles[str(cutoff)] = {
            "m": spans,
            "n": len(sizes),
            "percentiles": np.quantile(sizes, [0.1, 0.5, 0.9]).tolist()
            if sizes.size
            else None,
        }
    mid = profiles["0.0"]
    assert mid["n"] >= len(centers) / 2
    return {
        "grid_m": transform.a,
        "distance": route["distance_m"],
        "centers_m": centers.tolist(),
        "raw": record,
        "width": profiles,
        "w": mid["percentiles"][1],
        "depth": DEPTH,
    }


def plug(hours):
    bins = np.zeros(48)
    a = int(np.floor(hours))
    assert 0 <= a < 47
    bins[a] = 1.0 - (hours - a)
    bins[a + 1] = hours - a
    return bins


def kernel(method, length, u, w, h, ratio, n=16384, seed=1966, steps=128):
    transit = length / u
    shear = u * ratio
    k = f.fischer_k(u, w, h, shear)
    eps = f.transverse_mixings([u], [w], [h], [shear])[0]
    info = {
        "method": method,
        "length": length,
        "u": u,
        "width": w,
        "depth": h,
        "shear": shear,
        "K": k,
        "lateral": eps,
        "mixing_hours": w**2 / (np.pi**2 * eps * H),
        "transit_h": transit / H,
        "illustrative_discharge": h * w * u,
    }
    if method == "plug":
        p = plug(transit / H)
        rest = 0.0
    elif method == "river":
        # Inverse Gaussian first passage for one-dimensional drift
        # and spreading. Keep all mass beyond the observed lag range.
        lam = length**2 / (2 * k)
        ends = (np.arange(48) + 0.5) * H
        c = invgauss.cdf(ends, transit / lam, scale=lam)
        p = np.diff(np.r_[0.0, c])
        rest = 1.0 - c[-1]
    elif method == "shear":
        # Actual parcel first arrivals under native transverse mixing.
        a = np.array(
            f.reach_arrivals(
                [0.0] * n, length, u, w, eps, 0.0, transit / steps, 48 * H, seed
            )
        )
        info.update(
            {"n": n, "seed": seed, "steps": steps, "censored": np.sum(~np.isfinite(a))}
        )
        p = np.histogram(a[np.isfinite(a)], bins=(np.arange(49) - 0.5) * H)[0] / n
        rest = 1.0 - p.sum()
    else:
        raise ValueError()
    assert (
        np.all(p >= -1e-13) and -1e-13 <= rest <= 1 and abs(p.sum() + rest - 1) < 1e-12
    )
    # Unresolvable lags become stationary background in the forecast.
    info.update(
        {
            "weights": p.tolist(),
            "unresolved": rest,
            "center_of_resolved": np.average(np.arange(48), weights=p),
        }
    )
    return info


def setup():
    geo = widths()
    length = geo["distance"]["curve"]
    w = geo["w"]
    # Seven hours came from the prior temperature lag audit. It is
    # conditional, not a measured current. Vary this scale separately.
    speed = length / (7 * H)
    args = (length, speed, w, DEPTH, 0.1)
    allcases = {k: kernel(k, *args) for k in ("plug", "river", "shear")}
    for key, length_m, velocity, depth, ratio in (
        ("chord", geo["distance"]["straight"], speed, DEPTH, 0.1),
        ("slow", length, 0.10, DEPTH, 0.1),
        ("fast", length, 0.25, DEPTH, 0.1),
        ("surface", length, speed, 3.0, 0.1),
        ("drag", length, speed, DEPTH, 0.17),
    ):
        for method in ("plug", "river", "shear"):
            if method == "plug" and key in ("surface", "drag"):
                continue
            allcases[method + "_" + key] = kernel(
                method, length_m, velocity, w, depth, ratio
            )
    # Hyatt only, at the published nominal capacity and simple
    # fractions thereof. Other outlets and pumpback are unresolved.
    for percent in (100, 50, 25):
        discharge = 17000 * 0.028316846592 * percent / 100
        u = discharge / (w * DEPTH)
        for method in ("plug", "river", "shear"):
            label = method + "_capacity_" + str(percent)
            allcases[label] = kernel(method, length, u, w, DEPTH, 0.1)
    audit = {
        name: kernel("shear", *args, **kw)
        for name, kw in (
            ("refine", {"steps": 256}),
            ("repeat", {"seed": 2024}),
            ("more", {"n": 32768}),
        )
    }
    save("geometry", geo)
    save("arrival", {"cases": allcases, "sensitivity": audit})


if __name__ == "__main__":
    setup()
