"""Apply the documented theta weighting to saved pool inputs without touching archives."""

import json
import sys
from pathlib import Path

import numpy as np
from archive import DATES, read
from pools import rounding


def audit(root, day):
    g, w, c = read(root, day)
    p = g.pool_names.index("clifton_court")
    window = slice(c[0], c[-1] + 1)
    v = w.pool_volume[window, p]
    opening = w.opening_flow[window][:, g.net.open_pool == p]
    direct = w.qext[window][:, (g.qext_at == p) & g.qext_pool]
    target = np.diff(v.astype(float)) - 300 * opening[1:].astype(float).sum(axis=1)
    x = direct.astype(float).sum(axis=1)
    vp = rounding(v)
    qp = rounding(opening)[1:].sum(axis=1)
    xp = rounding(direct).sum(axis=1)
    rows = {}
    for label, theta in [
        ("right", 1.0),
        ("equal", 0.5),
        ("reverse", 0.4),
        ("driver_default", 0.6),
    ]:
        supplied = theta * x[1:] + (1.0 - theta) * x[:-1]
        diff = target - 300 * supplied
        bound = vp[:-1] + vp[1:] + 300 * (qp + theta * xp[1:] + (1 - theta) * xp[:-1])
        rows[label] = {
            "peak": float(abs(diff).max()),
            "rms": float(np.mean(diff**2) ** 0.5),
            "signed": float(diff.sum()),
            "above": int((abs(diff) > bound).sum()),
            "over100": int((abs(diff) > 100).sum()),
            "bound_peak": float(bound.max()),
        }
    return rows


if __name__ == "__main__":
    results = {day: audit(Path(sys.argv[1]), day) for day in DATES}
    Path(sys.argv[2]).write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")
    for day, d in results.items():
        for key, r in d.items():
            print(day, key, *[round(v, 5) for v in r.values()])
