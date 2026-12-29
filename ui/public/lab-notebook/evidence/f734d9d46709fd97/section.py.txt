"""Reconstruct permitted profiles and three independent spatial supports."""

import hashlib
import json
import os
import sys
from contextlib import chdir
from datetime import datetime
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import rasterio
from pyproj import Transformer

PREV = Path(os.environ["VAL"]) / "bay_bed_density_20261229"
sys.path.insert(0, str(PREV))
import bearing
import compare
import gradient
from fetch import MO, SITES, ST

gradient.RAW = ST.parent / "bed-density" / "raw"


def read(k):
    return json.loads((PREV / (k + ".json")).read_text())


def save(k, data):
    Path(k + ".json").write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def quant(x):
    return np.quantile(x, [0, 0.05, 0.5, 0.95, 1]).tolist() if len(x) else []


def trace(dem, s, angle):
    tr = Transformer.from_crs(4326, 26910, always_xy=True)
    lat, lon = gradient.POS[s]
    xy = np.array(tr.transform(lon, lat))
    # Rotate a true-north heading into local grid coordinates via a 100 m geodetic offset.
    from pyproj import Geod

    x, y, _ = Geod(ellps="WGS84").fwd(lon, lat, angle, 100)
    f = np.array(tr.transform(x, y)) - xy
    f = f / np.linalg.norm(f)
    normal = np.array([f[1], -f[0]])
    out = {}
    for off in [-100, 0, 100]:
        across = np.arange(-1000, 1001, 10)
        line = xy + off * f + across[:, None] * normal
        a = np.array([float(r[0]) for r in dem.sample(line)])
        valid = np.isfinite(a) & (abs(a) < 100)
        if dem.nodata is not None:
            valid &= a != dem.nodata
        wet = valid & (a < 1.0)
        k = 100
        keep = wet.copy()
        keep[k:] = np.logical_and.accumulate(wet[k:])
        keep[: k + 1] = np.logical_and.accumulate(wet[: k + 1][::-1])[::-1]
        d = 1 - a[keep]
        out[str(off)] = {
            "valid": int(valid.sum()),
            "elevation_navd88_m": float(a[k]) if valid[k] else None,
            "width_m": len(d) * 10,
            "truncated": bool(keep[0] or keep[-1]),
            "depths_m": quant(d),
            "area_m2": float(d.sum() * 10),
            "fraction_4ft": float(np.mean(d >= 4 * 0.3048)) if len(d) else None,
            "fraction_30ft": float(np.mean(d >= 30 * 0.3048)) if len(d) else None,
            "bed_at_50m_steps": [
                round(float(x), 3) if good else None
                for x, good in zip(a[::5], valid[::5])
            ],
        }
    return out


def pressure(z, s):
    def op(name):
        return z.open("Suisun Bay UL ADCP Data/" + s + " " + name + ".csv")

    t = np.array(
        [
            bearing.stamp(datetime.strptime(l.decode().strip(), "%d-%b-%Y %H:%M:%S"))
            + 480
            for l in op("Timestamp")
        ]
    )
    use = np.logical_or.reduce(
        [
            (t >= bearing.stamp(m + "-01")) & (t < bearing.stamp(m + "-01") + 28 * 1440)
            for m in MO
        ]
    )
    with op("Water Surface") as f:
        depth = np.loadtxt([l for i, l in enumerate(f) if use[i]], delimiter=",")
    return t[use], depth


def build():
    dem = Path(os.environ["RESEARCH"]) / "input" / "dem.zip"
    archive = ST.parent / "bed-observed" / "raw" / "observed.zip"
    assert (
        digest(dem)
        == "6cdda568e4d5ecd7d42d3c425a1e108fe487417eb8ca6b13319e967df3c7d06a"
    )
    assert digest(archive) == read("inputs")["adcp"]["sha256_local"]
    expected = read("bearing")
    ref = read("overturn")
    ec_index = read("water")
    sensors = read("sensors")
    keys = [
        "fetch.py",
        "bearing.py",
        "gradient.py",
        "compare.py",
        "alternatives.py",
        "overturn.py",
        "water.json",
        "bearing.json",
        "sensors.json",
        "regional.json",
        "overturn.json",
    ]
    report = {
        "sha256": {k: digest(PREV / k) for k in keys},
        "terrain": {},
        "profiles": {},
        "depth_hash": digest(dem),
    }
    with (
        ZipFile(archive) as z,
        rasterio.open("zip://" + str(dem) + "!dem_delta_10m_20250312.tif") as terrain,
    ):
        assert terrain.crs.to_epsg() == 26910
        for s in SITES:
            info = bearing.process(z, s)
            t, h = pressure(z, s)
            axis = next(r["full"]["heading"] for r in info.values() if "full" in r)
            report["terrain"][s] = trace(terrain, s, axis)
            for m in MO:
                r = info[m]
                k = m + "-" + s
                base = expected[s][m]
                assert r["wet"] == base["wet"]
                if "full" not in r:
                    report["profiles"][k] = {"wet": r["wet"], "missing": True}
                    continue
                assert (
                    r["n"] == base["n"]
                    and abs(r["full"]["heading"] - base["full"]["heading"]) < 1e-8
                )
                pair = np.load(ST / (s + m + ".npy"))
                clock = bearing.stamp(m + "-01") + np.arange(2688) * 15
                depth = np.full(len(clock), np.nan)
                use = np.isin(t, clock)
                depth[np.searchsorted(clock, t[use])] = h[use]
                p = depth[np.isfinite(pair[:, 0])]
                assert np.isfinite(p).all() and p.min() > 0
                with chdir(PREV):
                    coast, _ = compare.prior("MRZ", m, clock)
                    land, _ = compare.prior("MAL", m, clock)
                ec = {i: gradient.unpack(m, i, sensors, ec_index)[0] for i in SITES}
                a, b = ("CM31", "TOL") if s == "TOL" else ("CM24", "CM31")
                _, length = gradient.chord(a, b)
                west, east = ec[a][:, 0], ec[b][:, 0]
                low, high = ec[s].T
                inst = (west - east)[192:] / length
                slow = (gradient.avg(west) - gradient.avg(east))[192:] / length
                keep = np.isfinite(pair.mean(1) + inst + slow + coast + land)
                jump = np.full_like(inst, np.nan)
                if s != "CM31":
                    j = low - high
                    jump = j[192:]
                    keep &= np.isfinite(jump + j[191:-1])
                n = [int(keep[i : i + 1344].sum()) for i in (0, 1344)]
                if k in ref:
                    assert n == [r["n"] for r in ref[k]["halves"]]
                np.savez(
                    ST / (k + ".npz"),
                    pair=pair,
                    clock=clock,
                    keep=keep,
                    depth=depth,
                    inst=inst,
                    slow=slow,
                    jump=jump,
                    west=west[192:],
                    east=east[192:],
                    low=low[192:],
                    length=length,
                    h=r["sampled_m"],
                )
                report["profiles"][k] = {
                    "support": n,
                    "wet": r["wet"],
                    "profiles": r["n"],
                    "pressure_m": quant(p),
                    "sample_m": r["sampled_m"],
                    "first_m": r["first_m"],
                    "last_m": r["last_m"],
                    "above30ft": int(sum(p >= 9.144)),
                    "heading": axis,
                }
    save("section", report)


if __name__ == "__main__":
    build()
