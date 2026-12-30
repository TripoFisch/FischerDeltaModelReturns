"""Treat forecast irradiance as interval energy rather than endpoint flux."""

from functools import partial
from pathlib import Path
import json
import sys

import numpy as np

from fdmr_plugins.river_routing import heat
from fdmr_runner import delta
from sky import simulate, digest, HERE, CONTROL

PIN = "55da5f997d8e5be6d7c35e03bb2a22af5b5cc7eb22a330889ad2a244caa85816"
RECEIPT = HERE.parent / "delta_sky_radiation_20261230" / "driver.json"
ARMS = ("L", "solar", "flat", "sky")


def distribute(rows, clock, origin, scalars):
    dt = int(clock[1] - clock[0])
    assert dt == 300 and np.all(np.diff(clock) == dt)
    assert len(rows) == 336 and rows[0]["from_s"] == origin
    assert rows[-1]["t"] == origin + 14 * 86400
    starts = np.array([q["from_s"] for q in rows])
    ends = np.array([q["t"] for q in rows])
    assert np.all(ends - starts == 3600)
    np.testing.assert_array_equal(ends[:-1], starts[1:])
    flux = np.array([q["shortwave_wm2"] for q in rows], dtype=float)
    assert np.isfinite(flux).all() and flux.min() >= 0.0
    steps = 3600 // dt
    middle = starts[:, None] + dt * (np.arange(steps) + 0.5)
    clear = heat.sunlight(
        middle.ravel(), scalars["lat"], -scalars["long"], scalars["elev"] * 0.3048, 0.0
    ).reshape(len(rows), steps)
    average = clear.mean(axis=1)
    shape = np.divide(
        clear, average[:, None], out=np.ones_like(clear), where=average[:, None] > 0.0
    )
    power = flux[:, None] * shape
    energy = power.sum(axis=1) * dt
    np.testing.assert_allclose(energy, flux * 3600, rtol=1.0e-10, atol=1.0e-6)
    ratio = np.divide(flux, average, out=np.ones_like(average), where=average > 0.0)
    cloud_squared = np.clip((1.0 - ratio) / 0.65, 0.0, 1.0)
    flat = np.broadcast_to(flux[:, None], power.shape)
    np.testing.assert_allclose(flat.sum(axis=1) * dt, energy, rtol=1.0e-10, atol=1.0e-6)
    ix = np.flatnonzero((clock > origin) & (clock <= ends[-1]))
    assert ix.size > 0 and clock[ix[0]] == origin + dt
    pos = ((clock[ix] - origin) // dt - 1).astype(int)
    np.testing.assert_array_equal((middle + dt / 2).ravel()[pos], clock[ix])
    summary = dict(
        night_positive=int(np.sum((average == 0) & (flux > 0))),
        night_energy=float(3600 * flux[average == 0].sum()),
        max_residual_J_m2=float(abs(energy - flux * 3600).max()),
        exceeds_clear=int(np.sum((ratio > 1) & (average > 0))),
        below_cloud_limit=int(np.sum((ratio < 0.35) & (average > 0))),
        incident_J_m2=float(energy.sum()),
    )
    return (
        ix,
        power.ravel()[pos],
        flat.ravel()[pos],
        np.repeat(np.sqrt(cloud_squared), steps)[pos],
        clear.ravel()[pos] > 0,
        summary,
    )


def alter(surface, data, clock, name, stop, *, rows, scalars):
    ix, solar, flat, clouds, sunlit, diag = distribute(
        rows, clock, data["issue"], scalars
    )
    target = clock[ix] <= stop
    assert int(clock[ix[target][-1]]) == int(stop)
    rs = flat if name == "flat" else solar
    new_c = (
        np.where(sunlit, clouds, surface.cloud[ix])
        if name == "sky"
        else surface.cloud[ix].copy()
    )
    delta_sun = (rs - surface.sun[ix]) * (1.0 - heat.ALBEDO)
    delta_sky = (
        (new_c**2 - surface.cloud[ix] ** 2)
        * heat.CLOUD_LONGWAVE
        * (1.0 - heat.LONGWAVE_REFLECTED)
        * heat.SIGMA
        * (surface.air[ix] + 273.15) ** 4
        * (heat.BRUNT_A + heat.BRUNT_B * np.sqrt(heat.vapour_mmhg(surface.dew[ix])))
    )
    diag.update(
        short_change=float(delta_sun[target].mean()),
        long_change=float(delta_sky[target].mean()),
        support_steps=int(target.sum()),
    )
    for side in (surface, surface.other):
        side.sun[ix] = rs
        side.cloud[ix] = new_c
    return diag


def run(key, work, archive, out):
    path = archive / "radiation" / "driver.json"
    assert PIN == digest(path) == json.loads(RECEIPT.read_bytes())["driver_sha256"]
    sky = json.loads(path.read_bytes())[key]
    meta = json.loads(CONTROL.read_bytes())["issues"][key]["meta"]
    assert (
        sky["origin"] == meta["issue"] and sky["cycle"] == meta["cycle"] < sky["origin"]
    )
    config = delta.load(Path("regions/sf-bay-delta"))["temperature"]["scalars"]
    method = partial(alter, rows=sky["points"], scalars=config)
    simulate(key, work, archive, out, ARMS, method)


if __name__ == "__main__":
    run(sys.argv[1], *map(Path, sys.argv[2:]))
