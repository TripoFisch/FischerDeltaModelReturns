"""Controlled transfers from real solver output through the native parcel engine."""

import json
import sys
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from archive import read
from compare import fields
from fdmr_plugins.transport import reach
from fdmr_plugins.transport.state import State

SEEDS = (7, 23, 43)
LOCATIONS = (0.05, 0.5, 0.95)
PER_SITE = 4
METHODS = (
    "reference",
    "sample",
    "five",
    "mean",
    "flat",
    "slope",
    "slope_coarse_area",
    "reference_coarse_area",
    "limited",
    "curve",
    "center_sample",
    "center_five",
    "center_mean",
)


def hours(w, cuts):
    # Start the hourly grid at the first available quarter after issue.
    n = (len(cuts) - 1) // 4
    a = w.flow[cuts[0] + 1 : cuts[0] + 1 + 12 * n]
    sign = np.sign(a.reshape(n, 4, 3, -1))
    changes = np.count_nonzero(sign[:, :, 1:] != sign[:, :, :-1], axis=(1, 2, 3))
    for k in (
        0,
        *(int(i[np.argmax(changes[i])]) for i in np.array_split(np.arange(n), 4)),
    ):
        yield 4 * k, int(changes[k])


def linear(x, stride):
    coord = np.arange(121, dtype=float) / (10 * stride)
    a = np.minimum(coord.astype(int), 12 // stride - 1)
    b = (coord - a)[:, None]
    return x[stride * a] * (1 - b) + x[stride * (a + 1)] * b


def build(w, g, cuts, paths, k, mode):
    a = int(cuts[k])
    raw = fields(g, w, a, a + 13)
    c = w.flow.shape[1]
    z = 2 * c + w.opening_flow.shape[1]
    start = w.t0 + 300 * a
    volume = w.volume[a : a + 13]
    pool = w.pool_volume[a : a + 13]
    if mode.startswith("center_"):
        stride = 1 if mode == "center_five" else 3
        v = linear(volume, stride)
        pv = linear(pool, stride)
        if mode == "center_mean":
            rate = raw[1:].reshape(4, 3, -1).mean(axis=1, dtype=float)
            position = (np.arange(121) - 15) / 30
        else:
            rate = raw[::stride].astype(float)
            position = (np.arange(121) + 5) / (10 * stride)
        pos = np.clip(position, 0, len(rate) - 1)
        left = np.minimum(pos.astype(int), len(rate) - 2)
        frac = (pos - left)[:, None]
        q = rate[left] * (1 - frac) + rate[left + 1] * frac
        step = 30
    elif mode in ("sample", "five"):
        stride = 3 if mode == "sample" else 1
        q = raw[::stride]
        v = volume[::stride]
        pv = pool[::stride]
        step = 300 * stride
    else:
        stride = 3 if mode.endswith("coarse_area") else 1
        v = linear(volume, stride)
        pv = linear(pool, stride)
        base = mode.removesuffix("_coarse_area")
        if base == "mean":
            rate = np.repeat(
                raw[1:].reshape(4, 3, -1).mean(axis=1, dtype=float), 3, axis=0
            )
        elif base == "reference":
            rate = raw[1:]
        else:
            rate = np.zeros_like(raw[1:])
            rate[:, paths["ids"]] = paths[base][k : k + 4].reshape(12, -1)
        # A minute of engine time samples at +30 seconds. Always supply
        # the correct five-minute mean at the exact midpoint in both directions.
        q = rate[np.minimum(np.arange(121) // 10, 11)]
        step = 30
    flow = np.stack([q[:, :c], -q[:, c : 2 * c]], axis=2)
    ext = np.where(np.asarray(g.qext_pool, dtype=bool)[None, :], q[:, z:], -q[:, z:])
    if mode == "five":
        np.testing.assert_array_equal(ext, w.qext[a : a + 13])
        np.testing.assert_array_equal(flow, w.flow[a : a + 13])
    return State(int(start), step, flow, v, pv, q[:, 2 * c : z], ext)


def run_engine(lay, d, t, sign, seed):
    e = reach.tracer(lay, d, t, seed, 0.0, t + 3600)
    start, end = (t, t + 3600) if sign > 0 else (t + 3600, t)
    e.set_time(start)
    total = lay.channels * len(LOCATIONS) * PER_SITE
    for channel in range(lay.channels):
        for x in LOCATIONS:
            e.add_release(channel, x, start, float(PER_SITE), PER_SITE)
    assert e.mass_in_water() == total
    if sign > 0:
        e.step_to(end)
    else:
        e.step_back_to(end)
    assert e.time() == end
    ids, x = e.parcels()
    assert e.mass_in_water() == len(ids)
    places = lay.channels + lay.pools
    h = np.bincount(
        10 * np.asarray(ids) + np.minimum(9, (10 * np.asarray(x)).astype(int)),
        minlength=10 * places + 1,
    )
    assert len(h) == 10 * places + 1 and h[-1] == 0
    h[-1] = total - len(ids)
    assert h[-1] >= 0
    site = np.r_[h[:-1].reshape(-1, 10).sum(axis=1), h[-1]]
    return h, site


def compare(test, ref, channels):
    bins, places = test
    h, p = ref
    assert h.sum() == bins.sum()
    assert abs(bins - h).sum() >= abs(places - p).sum()
    return {
        "bins": int(abs(bins - h).sum() // 2),
        "places": int(abs(places - p).sum() // 2),
        "gone": int(places[-1]),
        "outside": int(places[channels:].sum()),
        "lost_difference": int(abs(places[-1] - p[-1])),
    }


def run(root, data, day):
    g, w, cuts = read(root, day)
    idx = np.load(data / (day + "-index.npz"))
    np.testing.assert_array_equal(idx["cuts"], cuts)
    paths = {"ids": idx["ids"]}
    for method in ("flat", "slope", "limited", "curve"):
        paths[method] = np.load(data / (day + "-" + method + ".npy"), mmap_mode="r")
    assert all(not np.any(x[cuts[0] : cuts[-1] + 1]) for x in w.basin_flow)
    net = replace(g.net, basins=[])
    results = []
    signs = []
    for block, (k, events) in enumerate(hours(w, cuts)):
        control = {}
        for mode in METHODS:
            water = build(w, g, cuts, paths, k, mode)
            if water.dt == 30:
                channel = water.flow[1::2]
                if mode == "reference":
                    exact = channel
                signs.append(
                    {
                        "block": block,
                        "method": mode,
                        "mismatch": int(
                            np.count_nonzero(np.sign(channel) != np.sign(exact))
                        ),
                        "opposed": int((channel * exact < 0).sum()),
                        "samples": int(channel.size),
                    }
                )
            with TemporaryDirectory() as tmp:
                d = Path(tmp)
                lay = reach.write(
                    net, water, d, g.qext_at, g.qext_pool, write_geometry=False
                )
                for sign in (1, -1):
                    for seed in SEEDS:
                        ans = run_engine(lay, d, water.t0, sign, seed)
                        if mode == "reference":
                            control[sign, seed] = ans
                        row = compare(ans, control[sign, seed], lay.channels)
                        results.append(
                            dict(
                                block=block,
                                quarter=k,
                                changes=events,
                                method=mode,
                                direction=sign,
                                seed=seed,
                                **row,
                            )
                        )
        print(day, block, k, events, flush=True)
    return {
        "day": day,
        "channels": lay.channels,
        "pools": lay.pools,
        "released": lay.channels * len(LOCATIONS) * PER_SITE,
        "results": results,
        "signs": signs,
    }


if __name__ == "__main__":
    day = sys.argv[3]
    data = Path(sys.argv[2])
    out = run(Path(sys.argv[1]), data, day)
    (data / ("motion-" + day + ".json")).write_text(
        json.dumps(out, indent=1, allow_nan=False) + "\n"
    )
