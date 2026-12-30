"""Match the number of periods in each quarter using two alternative schedules."""

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from adaptive import parts, save, study


def matched(w):
    variants = parts(w)
    n = w.records - 1
    f = np.column_stack((w.flow[1:].reshape(n, -1), w.basin_flow[0][1:]))
    v = np.vstack((np.zeros((1, f.shape[1])), f.cumsum(axis=0) * 60))
    result = {}
    for source in ("edges", "both"):
        even = {0}
        optimum = {0}
        for first in range(0, n, 15):
            stop = first + 15
            count = sum(first < t <= stop for t in variants[source])
            even.update(map(int, np.rint(np.linspace(first, stop, count + 1))))
            cost = {}
            for l in range(first, stop):
                for r in range(l + 1, stop + 1):
                    line = v[l] + (v[r] - v[l]) * np.arange(r - l)[:, None] / (r - l)
                    cost[l, r] = float(abs(line - v[l:r]).max())
            best = {first: (0.0, ())}
            for step in range(1, count + 1):
                best = {
                    r: min(
                        (max(val, cost[l, r]), cuts + (r,))
                        for l, (val, cuts) in best.items()
                        if l < r
                    )
                    for r in range(first + step, stop + 1)
                }
            optimum.update(best[stop][1])
        result[source + "_even"] = even
        result[source + "_minimax"] = optimum
    return result


def pair(case):
    return study(case, matched)


if __name__ == "__main__":
    cases = [
        (p, h, m)
        for p in [3600, 5400]
        for h in ["bank", "thin", "dry", "deep", "closed"]
        for m in ["semi-implicit", "explicit"]
    ]
    with ProcessPoolExecutor(3) as pool:
        save(
            Path(sys.argv[1]) / "matched.json",
            [v for rows in pool.map(pair, cases) for v in rows],
        )
