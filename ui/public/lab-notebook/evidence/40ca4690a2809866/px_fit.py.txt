"""Thermal memory fit on calendar days in two earlier summers only."""

import os
from pathlib import Path
from unittest.mock import patch

import collect_spawn
import numpy as np
from prepare_spawn import SITES, TIDX, average, records
from ri_methods import CHAINS, DAY, pool

from px_source import FIT, check, save


def series():
    out = []
    for y in FIT:
        with patch.object(collect_spawn, "CACHE", Path(os.environ["BIOCACHE"])):
            t, h, _ = records(y)
            assert t.shape == (80,) and np.all(np.diff(t) == 86400)
            out.append(average(h[:, TIDX]))
    values = np.stack(out)
    assert values.shape == (2, 80, 9)
    return values


def cycle(t):
    u = (t - 40) / 40
    return np.stack([np.ones_like(u), u, u * u], -1)


def normalize(data):
    x = cycle(np.arange(80))
    basis = np.tile(x, (len(data), 1))
    y = data.reshape(-1, 9)
    rows = []
    for v in y.T:
        mask = np.isfinite(v)
        assert mask.sum() >= 20
        rows.append(np.linalg.lstsq(basis[mask], v[mask], rcond=None)[0])
    return np.stack(rows, axis=1)


def pulse(history):
    # Each entry ends at the last allowed observation, independently by gauge.
    center = pool(history[..., -8:-1], minimum=5)
    recent = pool(history[..., -3:], minimum=2)
    earlier = pool(history[..., -8:-3], minimum=3)
    return history[..., -1] - center, recent - earlier


def local_signal(v, omit=False):
    local = np.full_like(v, np.nan)
    for chain in CHAINS:
        for i in chain:
            idx = chain[chain != i] if omit else chain
            local[..., i] = v[..., i] - pool(v[..., idx], minimum=2)
    return local


def fit(x, truth):
    # No-intercept projection of future cooling on the original anomaly.
    valid = np.isfinite(x[..., None]) & np.isfinite(truth)
    over = tuple(range(x.ndim - 1))
    n = valid.sum(over)
    xx = np.where(valid, x[..., None] ** 2, 0.0).sum(over)
    xy = np.where(valid, x[..., None] * truth, 0.0).sum(over)
    eligible = (n >= 20) & (xx > 1e-7)
    slope = np.where(eligible, xy / np.maximum(xx, 1e-7), 0)
    return {
        "counts": n,
        "support": eligible,
        "slope": slope,
        "bounded": np.clip(slope, 0, 1),
    }


def calibrate(data, coef):
    a = data - cycle(np.arange(80)) @ coef
    i = np.arange(7, 66)
    past = a[:, i[:, None] + np.arange(-7, 1)].transpose(0, 1, 3, 2)
    later = a[:, i[:, None] + DAY].transpose(0, 1, 3, 2)
    cooling = past[..., -1:] - later
    now, robust = pulse(past)
    signals = {
        "pulse": now,
        "robust": robust,
        "local": local_signal(now),
        "outside": local_signal(now, True),
    }
    return {name: fit(z, cooling) for name, z in signals.items()}


def training():
    check("pre")
    water = series()
    settings = {
        "years": FIT,
        "sites": SITES,
        "observations": np.isfinite(water).sum(axis=1),
    }
    for name, data in (("both", water), ("one", water[:1]), ("two", water[1:])):
        coef = normalize(data)
        settings[name] = {"cycle": coef, "models": calibrate(data, coef)}
    save("calibration", settings)
    for name in ("both", "one", "two"):
        print(
            name,
            [
                (k, v["support"].sum(), round(np.mean(v["bounded"][:, -1]), 3))
                for k, v in settings[name]["models"].items()
            ],
        )


if __name__ == "__main__":
    training()
