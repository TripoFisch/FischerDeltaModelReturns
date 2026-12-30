"""Compare publication clocks without changing a hydraulic step or a field reader."""

import json
import sys
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from fdmr_plugins import transport
from fdmr_plugins.dsm2 import qual_driver
from fdmr_plugins.transport import reach, state
from study import hydro

METHODS = ("published", "averaged", "held", "limited")
STEPS = (1, 5, 15)


def mean(values, k):
    return values[1:].reshape((-1, k, *values.shape[1:])).mean(axis=1)


def probe(values, k, method, flux):
    """Additional half-minute records let the inherited reader see each desired minute midpoint."""
    m = (len(values) - 1) // k
    i = np.arange(2 * m * k + 1)
    p = np.minimum(i // (2 * k), m - 1)
    x = ((i - p * 2 * k) / (2 * k)).reshape((-1,) + (1,) * (values.ndim - 1))
    if not flux:
        return (1 - x) * values[p * k] + x * values[(p + 1) * k]
    means = mean(values, k)
    if method == "held":
        return means[p]
    if method == "limited":
        # minmod slope. No new extrema. No invented reversal across a zero crossing.
        slope = np.zeros_like(means)
        a, b = np.diff(means, axis=0)[:-1], np.diff(means, axis=0)[1:]
        slope[1:-1] = np.where(a * b > 0, np.sign(a) * np.minimum(abs(a), abs(b)), 0)
        slope = np.clip(slope, -2 * abs(means), 2 * abs(means))
        return means[p] + slope[p] * (x - 0.5)
    # Ordinary 15-minute endpoint subsampling, or just average before interpolation.
    samples = (
        values[::k] if method == "published" else np.concatenate([values[:1], means])
    )
    return samples[p] * (1 - x) + samples[p + 1] * x


def encode(w, k, method):
    assert w.dt == 60 and (w.records - 1) % k == 0

    def f(v):
        return probe(v, k, method, True)

    def storage(v):
        return probe(v, k, method, False)

    def external(v):
        # Keep incoming and outgoing amounts distinct in a general application.
        assert v.shape[1] == 0
        return np.empty((2 * (w.records - 1) + 1, 0))

    return replace(
        w,
        dt=30.0,
        flow=f(w.flow),
        volume=storage(w.volume),
        qext=external(w.qext),
        opening_flow=f(w.opening_flow)
        if w.opening_flow.size
        else external(w.opening_flow),
        pool_volume=storage(w.pool_volume),
        basin_flow=list(map(f, w.basin_flow)),
        basin_volume=list(map(storage, w.basin_volume)),
    )


def write(net, w, k, method, path):
    if method == "published":
        return reach.write(net, w, path, [], [], step=60 * k)
    return reach.write(net, encode(w, k, method), path, [], [])


def clock():
    net = transport.Network(2, [0], [1], [20000.0], [0.0], boundary_nodes=[0, 1])
    t = np.arange(61)
    shapes = {
        "steady": np.ones(61),
        "pulse": ((t >= 7) & (t <= 8)).astype(float),
        "jump": ((t >= 21) & (t <= 45)).astype(float),
        "reversal": np.where(t > 27, -0.5, 1.0),
        "smooth": np.sin(t * np.pi / 30),
        "oscillating": np.sin(t * np.pi / 3),
    }
    t0 = 86400 - 1800
    rows = []
    for shape, v0 in shapes.items():
        for sign in (1, -1):
            v = v0 * sign
            w = state.State(
                t0,
                60.0,
                np.tile((v * 10)[:, None, None], (1, 1, 2)),
                np.full((61, 1), 200000.0),
                *[np.empty((61, 0)) for _ in range(3)],
            )
            exact = np.cumsum(v[1:]) * 60
            for k in STEPS:
                for method in METHODS:
                    with TemporaryDirectory() as d:
                        lay = write(net, w, k, method, Path(d))
                        e = reach.tracer(lay, Path(d), t0, 7, 0.0)
                        e.set_time(t0)
                        e.add_release(0, 0.5, t0, 1.0, 1)
                        x = []
                        for j in range(1, 61):
                            e.step_to(t0 + j * 60)
                            ids, f = e.parcels()
                            assert (
                                list(ids) == [0] and abs(e.mass_in_water() - 1) < 1e-12
                            )
                            x.append((f[0] - 0.5) * 20000)
                    x = np.array(x)
                    sample = np.arange(k - 1, len(x), k)
                    delta = x - exact
                    endpoints = delta[sample]
                    moved = np.diff(np.r_[0.0, x[sample]])
                    truth = np.diff(np.r_[0.0, exact[sample]])
                    still = np.max(abs(v[1:].reshape(-1, k)), axis=1) < 1e-12
                    rows.append(
                        {
                            "shape": shape,
                            "direction": sign,
                            "minutes": k,
                            "method": method,
                            "peak_m": float(abs(endpoints).max()),
                            "rms_m": float(np.mean(endpoints**2) ** 0.5),
                            "minute_rms_m": float(np.mean(delta**2) ** 0.5),
                            "interior_m": float(abs(delta).max()),
                            "n_wrong": int(
                                (
                                    (abs(truth) > 0.1)
                                    & (abs(moved) > 0.1)
                                    & (moved * truth < 0)
                                ).sum()
                            ),
                            "n_still_moved": int(((abs(moved) > 0.1) & still).sum()),
                            "final_m": float(x[-1]),
                            "truth_m": float(exact[-1]),
                        }
                    )
    return rows


def balances(w, net, k, method):
    """Integrate the fields seen at native 60 s midpoints, before float32 serialization."""
    b = net.basins[0]
    q = probe(w.flow, k, method, True)[1::2]
    f = probe(w.basin_flow[0], k, method, True)[1::2]
    end = len(b.face_a)
    bank = f[:, end:]
    cell = np.zeros_like(w.basin_volume[0][1:])
    for c, sign, x in [
        (b.face_a, -1, f[:, :end]),
        (b.face_b, 1, f[:, :end]),
        (b.bank_cell, 1, bank),
    ]:
        np.add.at(cell.T, c, sign * x.T)

    def total(v):
        return (v * 60).reshape(-1, k, v.shape[1]).sum(axis=1)

    c = total(cell) - np.diff(w.basin_volume[0][::k], axis=0)
    river = total(q[:, :, 0] - q[:, :, 1]) - np.diff(w.volume[::k], axis=0)
    junc = q[:, 0, 1] - q[:, 1, 0] - bank.sum(axis=1)
    return {
        "signed_m3": float(60 * bank.sum()),
        "in_m3": float(60 * np.maximum(bank, 0).sum()),
        "cell_max_m3": float(np.max(abs(c))),
        "channel_max_m3": float(np.max(abs(river))),
        "junction_peak_m3s": float(abs(junc).max()),
        "junction_l1_m3": float(60 * abs(junc).sum()),
    }


def trace(w, lay, d, k, lag, seed, volumes=None):
    e = reach.tracer(lay, d, w.t0, seed, 0.0)
    t = w.t0 + lag * 60
    e.set_time(t)
    for c, x in enumerate((0.995, 0.005)):
        e.add_release(c, x, t, 0.5, 1000)
    occupied = []
    empty = 0
    actual = 0
    mass = 0.0
    for j in range(lag + 1, w.records):
        e.step_to(w.t0 + j * 60)
        channels, _ = e.parcels()
        code = np.asarray(channels, dtype=int)
        pool = code[code >= lay.channels] - lay.channels
        occupied.append(int(pool.size))
        vol = w.basin_volume[0]
        i = j // k * k
        a = (j - i) / k
        saved = vol[i] * (1 - a) + vol[min(i + k, w.records - 1)] * a
        if volumes is not None:
            saved = volumes[j]
        empty += int((saved[pool] <= 1e-9).sum())
        actual += int((vol[j, pool] <= 1e-9).sum())
        mass = max(mass, abs(e.mass_in_water() - 1.0))
    return {
        "seed": seed,
        "lag": lag,
        "peak": max(occupied),
        "last": occupied[-1],
        "minutes": sum(occupied),
        "mass_error": mass,
        "empty": empty,
        "empty_actual": actual,
        "series": occupied,
    }


def waves():
    groups = []
    for shape in ["bank", "closed", "thin", "dry", "deep"]:
        for mode in ["semi-implicit", "explicit"]:
            h, r, ele, pts, _ = hydro(shape, 60, mode)
            w = state.from_solver(h, r, ele, pts, dtype=np.float64)
            g = qual_driver.solver_grid(h, r, {1: 0.0, 2: 0.0}, [])
            assert len(g.net.basins) == 1 and not g.qext_at.size
            for k in STEPS:
                for method in METHODS:
                    stats = balances(w, g.net, k, method)
                    with TemporaryDirectory() as tmp:
                        lay = write(g.net, w, k, method, Path(tmp))
                        trials = [
                            trace(w, lay, Path(tmp), k, lag, seed)
                            for lag in [0, 5, 10, 15, 20, 30]
                            for seed in (7, 23, 43)
                        ]
                    groups.append(
                        {
                            "shape": shape,
                            "mode": mode,
                            "minutes": k,
                            "method": method,
                            "water": stats,
                            "trials": trials,
                        }
                    )
    return groups


def save(path, data):
    path.write_text(json.dumps(data, allow_nan=False, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    out = Path(sys.argv[1])
    save(out / "straight.json", clock())
    save(out / "banks.json", waves())
