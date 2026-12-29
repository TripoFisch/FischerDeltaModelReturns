"""Projected poleward stress and two independent no-travel-time controls."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from pyproj import Transformer
from rasterio.io import MemoryFile

from atmos import CACHE, DATES, LEADS, H
from barometer import GRAVITY, RHO, effect, forcing, memory
from collect_strait import sha
from repeat_pressure import run
from support_strait import timestamp

SHELF = ((-121.0, 35.0), (-122.0, 36.0), (-122.5, 37.0), (-123.0, 38.0))
VARIANTS = ("slow", "local", "remote", "instant", "point")


def vector(day, lead):
    label = f"{day}-{lead}"

    def raw(tag):
        path = CACHE / (label + "-" + tag)
        data = path.read_bytes()
        receipt = json.loads(Path(str(path) + ".json").read_bytes())
        assert (
            sha(data) == receipt["sha256"]
            and receipt["modified"] <= timestamp(day) + 9 * H
        )
        return data

    b = raw("uv")
    rows = [line.split(":") for line in raw("idx").decode("ascii").splitlines()]
    split = np.diff(
        [
            int(r[1])
            for r in rows
            if r[3] in ("UGRD", "VGRD") and r[4] == "10 m above ground"
        ]
    ).item()
    uv = []
    for name, component in zip(("UGRD", "VGRD"), (b[:split], b[split:])):
        assert component[:4] == b"GRIB" and component[-4:] == b"7777"
        with MemoryFile(component) as src, src.open() as g:
            tags = g.tags(1)
            assert tags["GRIB_ELEMENT"] == name and tags["GRIB_UNIT"] == "[m/s]"
            assert int(tags["GRIB_REF_TIME"].split()[0]) == timestamp(day)
            assert int(tags["GRIB_VALID_TIME"].split()[0]) == timestamp(day) + lead * H
            pts = [(x + 360 if g.bounds.left >= -1 else x, y) for x, y in SHELF]
            assert all(np.allclose(g.xy(*g.index(*q)), q) for q in pts)
            uv.append(np.array(list(g.sample(pts)))[:, 0])
    return np.column_stack(uv)


def shelf_effect(uv):
    assert uv.shape == (337, 4, 2) and np.all(np.abs(uv) < 100)
    transform = Transformer.from_crs("EPSG:4326", "EPSG:32610", always_xy=True)
    xy = np.array([transform.transform(*p) for p in SHELF])
    delta = np.diff(xy, axis=0)
    length = np.linalg.norm(delta, axis=1)
    distance = np.cumsum(length[::-1])[::-1] - length / 2
    lag = distance / (3 * H)
    stress = uv * np.linalg.norm(uv, axis=2)[:, :, None] * 1.225 * 0.0013
    slope = (stress - stress[:1]) / (RHO * GRAVITY * 100)
    edge = ((slope[:, :-1] + slope[:, 1:]) * 0.5 * delta).sum(2)
    t = np.arange(337)
    off = np.stack(
        [np.interp(t - delay, t, line, left=0) for line, delay in zip(edge.T, lag)]
    )
    point = slope[:, -1] @ delta.sum(0)
    signal = {}
    for name, v in (("remote", off.sum(0)), ("instant", edge.sum(1)), ("point", point)):
        signal[name] = memory(v[1:], 0.0, 12)[:, None]
    return signal, lag


def shelf(day):
    ready = forcing(day)
    if ready is None:
        return None, {"missing": True}
    wind = np.stack([vector(day, k) for k in LEADS])
    data = json.loads(Path(f"weather-{day}.json").read_bytes())
    np.testing.assert_allclose(
        wind[:, -1], [[r["east"][0], r["north"][0]] for r in data["fields"]]
    )
    hourly = np.stack(
        [
            np.interp(np.arange(9, 346), LEADS, line)
            for line in wind.reshape(len(LEADS), -1).T
        ],
        1,
    ).reshape(337, 4, 2)
    height, lag = shelf_effect(hourly)
    orig = effect(*ready)
    terms = {"slow": orig["slow"], "local": orig["setup"]}
    for k, v in height.items():
        terms[k] = orig["slow"] + v
    return terms, {
        "lag_h": lag.tolist(),
        "winds": wind.tolist(),
        "minmax_m": {k: [v.min(), v.max()] for k, v in height.items()},
    }


def test_wave_delay():
    x = np.ones((337, 4, 2))
    steady, _ = shelf_effect(x)
    for v in steady.values():
        np.testing.assert_allclose(v, 0, atol=1e-12)
    x[1:, :, 1] = 8.0
    effect, lag = shelf_effect(x)
    assert np.all(effect["remote"][: int(lag.min())] == 0)
    assert np.all(effect["instant"] > 0)
    assert effect["remote"][-1].item() > 0
    np.testing.assert_allclose(effect["instant"], effect["point"])


if __name__ == "__main__":
    for year in (2023, 2024):
        run(
            year,
            functions=shelf,
            names=VARIANTS,
            base="shelf",
            group=DATES,
            reference="slow",
        )
