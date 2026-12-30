"""Adaptive publication probes with a single time grid for the entire connected reach."""

import itertools
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from experiment import hydro, qual_driver, reach, save, state, trace


def parts(w):
    n = w.records - 1
    coarse = set(range(0, n + 1, 15))
    uniform = set(range(0, n + 1, 5))
    change = coarse.copy()
    wet = w.basin_volume[0] > 1.0e-9
    for j in np.flatnonzero((wet[1:] != wet[:-1]).any(axis=1)):
        change.update([int(j), int(j) + 1])
    f = np.column_stack((w.flow[1:].reshape(n, -1), w.basin_flow[0][1:]))
    signs = np.sign(f)
    change.update(
        int(j) + 1 for j in np.flatnonzero((signs[1:] != signs[:-1]).any(axis=1))
    )
    # Shared partition minimizing worst absolute error in integrated water passing a face.
    total = np.vstack((np.zeros((1, f.shape[1])), f.cumsum(axis=0) * 60))
    optimal = coarse.copy()
    for start in range(0, n, 15):
        last = start + 15
        cost = {}
        for l in range(start, last):
            for r in range(l + 1, last + 1):
                pred = total[l] + (total[r] - total[l]) * np.arange(r - l)[:, None] / (
                    r - l
                )
                cost[l, r] = float(abs(total[l:r] - pred).max())
        _, i, j = min(
            (max(cost[start, i], cost[i, j], cost[j, last]), i, j)
            for i in range(start + 1, last - 1)
            for j in range(i + 1, last)
        )
        optimal.update([i, j])
    return {
        "minute": set(range(n + 1)),
        "quarter": coarse,
        "uniform": uniform,
        "passage": optimal,
        "edges": change,
        "both": change | optimal,
    }


def expand(w, points):
    n = w.records - 1
    idx = np.arange(n * 2 + 1)
    a = np.array(sorted(points))
    u = np.minimum(np.searchsorted(2 * a, idx, side="right") - 1, len(a) - 2)
    i, j = a[u], a[u + 1]

    def fill(v, flux):
        if v.shape[1] == 0:
            return np.empty((len(idx), 0))
        dims = (-1,) + (v.ndim - 1) * (1,)
        if flux:
            out = np.empty_like(v)
            for l, r in itertools.pairwise(a):
                out[l + 1 : r + 1] = v[l + 1 : r + 1].mean(axis=0)
            return out[i + 1]
        f = ((idx / 2 - i) / (j - i)).reshape(dims)
        return v[i] * (1 - f) + v[j] * f

    assert not w.qext.size and not w.opening_flow.size
    return replace(
        w,
        dt=30.0,
        flow=fill(w.flow, True),
        volume=fill(w.volume, False),
        basin_flow=[fill(w.basin_flow[0], True)],
        basin_volume=[fill(w.basin_volume[0], False)],
        qext=fill(w.qext, True),
        pool_volume=fill(w.pool_volume, False),
        opening_flow=fill(w.opening_flow, True),
    )


def study(case, choose=parts):
    period, shape, mode = case
    h, r, e, pts, _ = hydro(shape, 60, mode, period=period)
    w = state.from_solver(h, r, e, pts, dtype=np.float64)
    g = qual_driver.solver_grid(h, r, {1: 0.0, 2: 0.0}, [])
    rows = []
    for label, points in choose(w).items():
        v = expand(w, points)
        q = v.flow[1::2]
        f = v.basin_flow[0][1::2]
        bank = f[:, -2:]
        residual = abs(60 * np.cumsum(f - w.basin_flow[0][1:], axis=0))
        a = sorted(points)
        junc = q[:, 0, 1] - q[:, 1, 0] - bank.sum(axis=1)
        with TemporaryDirectory() as tmp:
            d = Path(tmp)
            lay = reach.write(g.net, v, d, [], [])
            counts = [
                trace(w, lay, d, 1, lag, seed, volumes=v.basin_volume[0][::2])
                for lag in [0, 5, 10, 15, 20, 30]
                for seed in (7, 23, 43)
            ]
        rows.append(
            {
                "period": period,
                "mode": mode,
                "shape": shape,
                "method": label,
                "cuts": a,
                "net": float(bank.sum() * 60),
                "gross": float(np.maximum(0, bank).sum() * 60),
                "max_face_error": float(residual.max()),
                "max_cut_error": float(residual[np.array(a[1:]) - 1].max()),
                "junction": float(abs(junc).max()),
                "trials": counts,
            }
        )
    return rows


if __name__ == "__main__":
    cases = [
        (p, h, m)
        for p in [3600, 5400]
        for h in ["bank", "thin", "dry", "deep", "closed"]
        for m in ["semi-implicit", "explicit"]
    ]
    with ProcessPoolExecutor(3) as pool:
        save(
            Path(sys.argv[1]) / "adaptive.json",
            [v for rows in pool.map(study, cases) for v in rows],
        )
