"""Track every label by individual time steps, independently of suffix bounds."""

import os
from contextlib import chdir
from pathlib import Path
import numpy as np

from fdmr_plugins.transport.channel_memory import parcel_weights
from localization import decay
from change_skill import HERE, read, save, CASES
from gauge_prediction import rt


def track(x, v, q, n):
    live = np.zeros(len(q), dtype=bool)
    coord = np.zeros(len(q))
    for i, volume in enumerate(v[:-1]):
        live[i] = True
        coord[i] = x * volume
        coord[: i + 1] += 300.0 * q[i, 0]
        live &= (coord >= 0.0) & (coord <= v[i + 1])
    arrival = coord[live] / v[-1] - x
    result = []
    for cell in (np.arange(n) + 0.5) / n - x:
        side = arrival[arrival > 0] if cell >= 0 else arrival[arrival < 0]
        result.append(np.maximum(0.0, 1.0 - cell / side).mean() if len(side) else 0.0)
    return np.asarray(result)


def reference():
    out = {}
    for c in CASES:
        with chdir(Path(os.environ["RESEARCH"]) / "hypothesis" / c):
            state, _ = rt.frozen(c)
        w, _, g, i, _, tr, clock, *_ = state
        analysis = read(HERE / (c + "-expectation.json"))["initial"]
        report = out[c] = {}
        for code, row in analysis["channels"].items():
            k = g.channel_ids.index(int(code))
            n = int(tr.net.n[k])
            x = row["distance"]
            v = w.volume[i - 300 : i + 1, k].astype(float)
            q = w.flow[i - 299 : i + 1, k].astype(float)
            weights = parcel_weights(clock[i - 300 : i + 1], v, q[:, 0], x, n)
            trial = decay(x, q, v, n, "expectation")
            check = track(x, v, q, n)
            assert 0.0 <= min(weights) <= max(weights) <= 1.0
            report[code] = dict(
                position=x,
                cells=n,
                active=int((trial > 0).sum()),
                original=float(max(abs(weights - trial))),
                direct=float(max(abs(weights - check))),
            )
            assert report[code]["active"] == row["n"]
        print(
            c,
            len(report),
            max(r["original"] for r in report.values()),
            max(r["direct"] for r in report.values()),
        )
    save("parcel-checks.json", out)
    assert all(
        max(r["original"], r["direct"]) < 1.0e-9
        for case in out.values()
        for r in case.values()
    )


if __name__ == "__main__":
    reference()
