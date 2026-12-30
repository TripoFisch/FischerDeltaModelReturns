"""A bounded historical test of buoyancy in the existing bulk heat component."""

import json
import multiprocessing as mp
import sys
from pathlib import Path
from unittest.mock import patch

import cross
import numpy as np
from fdmr_plugins.river_routing import heat
from restart import KEYS

MODES = ("both", "lift", "stable")


def speed(wind, b, mode):
    if mode not in MODES:
        raise ValueError(mode)
    up = np.sqrt(wind**2 + np.maximum(b, 0.0))
    den = np.sqrt(wind**2 + np.maximum(-b, 0.0))
    down = np.divide(wind**2, den, out=np.zeros_like(b, dtype=float), where=den > 0.0)
    return np.where(b >= 0.0, up if mode != "stable" else wind, down if mode != "lift" else wind)


def tendency(water, air, dew, wind, p, mode):
    def q(temp):
        e = 133.322368 * heat.vapour_mmhg(temp)
        return 0.622 * e / (p - 0.378 * e)

    qs, qa = q(water), q(dew)
    tvs = (water + 273.15) * (1.0 + 0.608 * qs)
    tva = (air + 273.15) * (1.0 + 0.608 * qa)
    buoyancy = 9.81 * 2.0 * (tvs - tva) / tva
    diff = speed(wind, buoyancy, mode) - wind
    rho = p / (287.05 * tva)
    sensible = 0.0014 * 1005.0 * (water - air)
    latent = 0.001 * (2.501e6 - 2370.0 * water) * (qs - qa)
    return -0.5 * rho * diff * (sensible + latent)


def wrap(surface, mode):
    old = surface.flux

    def flux(i, water):
        base = old(i, water)
        if not surface.future[i]:
            return base
        met = surface.other
        return base + tendency(water, met.air[i], met.dew[i], met.wind[i], surface.pressure[i], mode)

    surface.flux = flux
    return surface


def run(job):
    d, m, w, x, db, folder = job
    out = folder / m
    original = cross.inputs

    def altered(*args):
        src, t0, surface = original(*args)
        return src, t0, wrap(surface, m)

    with patch.object(cross, "inputs", altered):
        cross.run((d, ("C",), w, x, db, out))
    r = json.loads((out / (d + "-C.json")).read_bytes())
    print("ready", d, m, r["budget"]["relative_error"], flush=True)


def main(w, x, db, out):
    for mode in MODES:
        (out / mode).mkdir(exist_ok=True)
    tasks = [(k, m, w, x, db, out) for m in MODES for k in KEYS]
    with mp.get_context("spawn").Pool(3) as pool:
        list(pool.imap_unordered(run, tasks, chunksize=1))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
