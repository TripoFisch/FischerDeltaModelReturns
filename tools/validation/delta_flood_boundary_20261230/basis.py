"""Use only the previously measured Woodland seasons and verified inputs."""

import json
from pathlib import Path

import numpy as np
from acquire import PREVIOUS
from acquire import D as STUDY
from fetch import digest
from rasterio.transform import Affine
from transfer import errors, ground, learn, observations

D = Path(__file__).resolve().parent


def frame(source, target):
    prior = json.loads((STUDY / "verified.json").read_bytes())["sha256"]
    for file, h in prior.items():
        assert digest(STUDY / file) == h
    base = json.loads((STUDY / "transfer.json").read_bytes())
    a = ground(source)
    z = a[0]
    obs, _ = observations(source, target)
    folders = {}
    for year in ("2006", "2011"):
        _, _, data = learn(*a, year)
        good = np.stack([m for _, m, _ in data.values()])
        wet = np.stack([b for b, _, _ in data.values()])
        freq = np.divide(
            (wet & good).sum(axis=0),
            good.sum(axis=0),
            out=np.zeros_like(z),
            where=good.sum(axis=0) > 0,
        )
        assert all(d[:4] != year for d in data)
        folders[year] = freq
    trans = Affine(
        *json.loads((PREVIOUS / "sources.json").read_bytes())["grid"]["affine"][:6]
    ) * Affine.translation(40, 57)
    return base, z, obs, folders, trans


def measure(field, ob):
    result = {}
    for key in ("all", "nir", "swir"):
        truth = ob["flag"] if key == "all" else ob[key]
        good = ob["ok"] if key == "all" else ob["joint"]
        result[key] = errors(field, truth, good)
    return result


def totals(base, rows):
    output = {}
    for th, trials in base.items():
        result = {}
        for method in next(iter(rows.values())):
            pct = {}
            for key in ("all", "nir", "swir"):
                values = [
                    sum(rows[day][method][key]) / r["groups"][key]["n"]
                    for day, r in trials.items()
                ]
                pct[key] = 100 * float(np.mean(values))
            result[method] = pct
        output[th] = result
    return output
