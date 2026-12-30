"""Native forward and backward transport across a UTC day boundary, with repeated releases."""

import hashlib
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

MODES = ("reference", "sample", "five", "center", "limited", "curve", "limited_coarse")
ROLLOVER = ("reference", "sample", "limited")
SEEDS = (7, 23, 43, 73, 101, 151)
HOURS = (1, 3, 6.5, 10, 13)
TOTAL = 553 * 3 * 2
HALF = 23400
COUNT = 156


def timing(w, cuts):
    t = w.t0 + 300 * cuts
    ok = np.flatnonzero((t % 86400 == 0) & (t >= t[0] + HALF) & (t <= t[-1] - HALF))
    k = int(ok[len(ok) // 2]) - 26
    assert t[k + 52] - t[k] == 2 * HALF
    return k


def linear(x, stride):
    position = np.arange(10 * COUNT + 1) / (10.0 * stride)
    left = np.minimum(position.astype(int), COUNT // stride - 1)
    weight = (position - left)[:, None]
    return x[stride * left] * (1.0 - weight) + x[stride * (left + 1)] * weight


def prepare(g, w, cuts, k, ids, path, mode):
    a = int(cuts[k])
    raw = fields(g, w, a, a + COUNT + 1)
    start = int(w.t0 + a * 300)
    assert start % 86400 == 86400 - HALF
    c = w.flow.shape[1]
    z = 2 * c + w.opening_flow.shape[1]
    v = w.volume[a : a + COUNT + 1]
    pv = w.pool_volume[a : a + COUNT + 1]
    stride = 3 if mode in ("sample", "center", "limited_coarse") else 1
    if mode in ("sample", "five"):
        step = 300 * stride
        q = raw[::stride]
        v = v[::stride]
        pv = pv[::stride]
    else:
        step = 30
        v = linear(v, stride)
        pv = linear(pv, stride)
        if mode == "center":
            # Keep the final flow into the last half of the last five minutes.
            x = np.minimum((np.arange(10 * COUNT + 1) + 5) / 30, COUNT / 3)
            i = np.minimum(x.astype(int), COUNT // 3 - 1)
            fraction = (x - i)[:, None]
            q = raw[3 * i] * (1.0 - fraction) + raw[3 * (i + 1)] * fraction
        else:
            if mode == "reference":
                flow = raw[1:]
            else:
                flow = np.zeros_like(raw[1:])
                data = np.load(
                    path + mode.removesuffix("_coarse") + ".npy", mmap_mode="r"
                )
                flow[:, ids] = data[k : k + 52].reshape(COUNT, -1)
                assert np.array_equal(np.sign(flow), np.sign(raw[1:]))
            q = flow[np.minimum(np.arange(10 * COUNT + 1) // 10, COUNT - 1)]
    ext = np.where(np.array(g.qext_pool, bool)[None, :], q[:, z:], -q[:, z:])
    ch = np.stack([q[:, :c], -q[:, c : 2 * c]], axis=2)
    return State(start, step, ch, v, pv, q[:, 2 * c : z], ext)


def trajectory(lay, d, t, sign, seed):
    assert lay.channels == 553
    end = t + 2 * HALF
    start = t if sign == 1 else end
    engine = reach.tracer(lay, d, t, seed, 0.0, end)
    engine.set_time(start)
    for channel in range(lay.channels):
        for pos in (0.05, 0.50, 0.95):
            engine.add_release(channel, pos, start, 2.0, 2)
    assert engine.mass_in_water() == TOTAL
    hashes = []
    histories = []
    for hours in HOURS:
        when = start + int(sign * 3600 * hours)
        (engine.step_to if sign == 1 else engine.step_back_to)(when)
        assert engine.time() == when
        ids, fracs = engine.parcels()
        assert len(ids) == engine.mass_in_water()
        c = np.asarray(ids, dtype="<u4")
        f = np.asarray(fracs, dtype="<f4")
        hashes.append(hashlib.sha256(c.tobytes() + f.tobytes()).hexdigest())
        assert np.all((f >= 0) & (f <= 1))
        n = 10 * (lay.channels + lay.pools)
        h = np.bincount(
            10 * c + np.minimum(9, (10 * f.astype(float)).astype(int)), minlength=n + 1
        )
        assert len(h) == n + 1 and h[n] == 0
        h[-1] = TOTAL - len(ids)
        assert h.min() >= 0 and h.sum() == TOTAL
        histories.append(h.astype("<i4"))
    return np.array(histories), hashes


def run(root, cache, out, day, mode):
    g, w, cuts = read(root, day)
    assert all(not np.any(v[cuts[0] : cuts[-1] + 1]) for v in w.basin_flow)
    net = replace(g.net, basins=[])
    path = str(cache / day) + "-"
    k = timing(w, cuts)
    with np.load(path + "index.npz") as ix:
        assert np.array_equal(cuts, ix["cuts"])
        ids = ix["ids"]
    water = prepare(g, w, cuts, k, ids, path, mode)
    shifts = [0, 7 * 3600] if mode in ROLLOVER else [0]
    values = []
    receipt = {
        "day": day,
        "method": mode,
        "start": water.t0,
        "quarter": k,
        "days": [],
        "hashes": [],
    }
    for offset in shifts:
        with TemporaryDirectory() as td:
            d = Path(td)
            block = replace(water, t0=water.t0 + offset)
            lay = reach.write(
                net, block, d, g.qext_at, g.qext_pool, write_geometry=False
            )
            days = len(list(d.glob("*.nodes.fdf")))
            assert days == (1 if offset else 2)
            receipt["days"].append(days)
            run_hashes = []
            rows = []
            for sign in (1, -1):
                hist = []
                for seed in SEEDS[:1] if offset else SEEDS:
                    x, h = trajectory(lay, d, block.t0, sign, seed)
                    hist.append(x)
                    run_hashes.append(h)
                rows.append(hist)
            receipt["hashes"].append(run_hashes)
            if not offset:
                values = np.asarray(rows)
            else:
                receipt["same_counts"] = bool(
                    np.array_equal(np.asarray(rows), values[:, :1])
                )
                receipt["same_endpoints"] = bool(
                    run_hashes == receipt["hashes"][0][:: len(SEEDS)]
                )
    np.save(out / (day + "-" + mode + ".npy"), values)
    (out / (day + "-" + mode + ".json")).write_text(
        json.dumps(receipt, indent=1) + "\n"
    )
    print(day, mode, k, receipt.get("same_endpoints"), flush=True)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]), *sys.argv[4:])
