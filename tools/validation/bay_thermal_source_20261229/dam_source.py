"""Issue-state release conditioning. No reservoir data after the cutoff."""

from datetime import UTC, datetime
from functools import lru_cache

import numpy as np

from collect_source import FIT
from forcing_source import DAY, RANGE, observed, stamp, training
from transport_source import combine, route, transfer

VOLUME = ("reservoir", "skin", "historic")
PAST = ("neighbor", "similarity", "joint")
PRESSURE = ("proportion", "area", "threshold")
WATER = (0, 5)
RELEASE = (8, 10)


@lru_cache(maxsize=2)
def archive(clock):
    _, v, _ = training(clock)
    storage = np.stack([observed(y, clock, ("SHA15", "ORO15"))[1] for y in FIT])
    historic = np.stack([storage, v[:, :, WATER], v[:, :, RELEASE]], axis=-1)
    standard = np.nanstd(historic, axis=(0, 1))
    assert (standard > 0).all()
    return historic, standard


def quantify(x, p, clock):
    past, scale = archive(clock)
    start = stamp(str(datetime.fromtimestamp(int(x["time"][0]), UTC).year) + "-05-13")
    indices = (x["time"] - start) // DAY
    # local median within fourteen calendar days, two earlier seasons only
    center = np.empty((len(indices), 2))
    delta = np.zeros((len(indices), 2, 14, 2))
    weighted = delta.copy()
    for i, day in enumerate(indices):
        positions = np.arange(max(0, day - 14), min(day + 15, past.shape[1]))
        y, j = np.indices((len(FIT), len(positions))).reshape(2, -1)
        j = positions[j]
        samples = past[y, j]
        center[i] = np.nanmedian(samples[:, :, 0], axis=0)
        for river, (w, q) in enumerate(zip(WATER, RELEASE, strict=True)):
            at = np.array([x["storage"][i, river], p["water"][i, w], p["water"][i, q]])
            if not np.isfinite(at).all() or not (p["ready"][i, w] and p["ready"][i, q]):
                continue
            distance = np.linalg.norm((samples[:, river] - at) / scale[river], axis=1)
            for h in range(14):
                t = j + h + 1
                safe = np.minimum(t, past.shape[1] - 1)
                step = past[y, safe, river, 1:] - samples[:, river, 1:]
                ok = (t == safe) & np.isfinite(distance) & np.isfinite(step).all(axis=1)
                if ok.sum() < 10:
                    continue
                nearest = np.argsort(np.where(ok, distance, np.inf), kind="stable")[:10]
                delta[i, river, h] = np.median(step[nearest], axis=0)
                weights = 1 / np.maximum(distance[nearest], 1e-8)
                weighted[i, river, h] = np.average(
                    step[nearest], axis=0, weights=weights
                )
    return center, delta, weighted


def conditional(x, p, fit, extra, clock):
    ref, median, weighted = quantify(x, p, clock)
    seasonal = p["seasonal"]
    hold = np.broadcast_to(p["water"][:, :, None], seasonal.shape)
    result = combine(x, p, fit, extra, clock)

    def carry(name, proposal, hydro=True):
        out = proposal.copy()
        out[:, :8] = transfer(p, fit, extra, proposal)
        if hydro:
            out[:, 8:] = route(x, p, fit, proposal)
        result[name] = out

    agree = np.where(
        median * weighted > 0,
        np.sign(median) * np.minimum(abs(median), abs(weighted)),
        0.0,
    )
    for name, steps in zip(PAST, (median, weighted, agree), strict=True):
        z = hold.copy()
        z[:, WATER] += steps[..., 0]
        z[:, RELEASE] += steps[..., 1]
        carry(name, z)
    v = x["storage"]
    ok = (v > 0) & np.isfinite(v)
    relative = np.minimum(1.0, ref / np.where(ok, v, ref))
    for name, gain in zip(
        PRESSURE, (relative, relative**2, np.clip(2 - v / ref, 0.0, 1.0)), strict=True
    ):
        w = np.where(ok, gain, 1.0)[:, :, None]
        z = seasonal.copy()
        for ix in (WATER, RELEASE):
            z[:, ix] = hold[:, ix] + w * (seasonal[:, ix] - hold[:, ix])
        carry(name, z)
    q = p["water"][:, RELEASE]
    for name, effective in zip(VOLUME, (v, v * 0.1, np.minimum(v, ref)), strict=True):
        exposure = DAY * RANGE * (q / np.maximum(effective, 1.0))[:, :, None]
        w = np.where(
            (ok & p["ready"][:, RELEASE])[:, :, None], 1 - np.exp(-exposure), 1.0
        )
        z = seasonal.copy()
        z[:, WATER] = hold[:, WATER] + w * (seasonal[:, WATER] - hold[:, WATER])
        carry(name, z, False)
    return result
