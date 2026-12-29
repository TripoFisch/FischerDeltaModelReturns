"""Retain the computed tide and use only levels from completed daily cycles."""

import json
import numpy as np
from past_only import data
from port_source import CASES, Path, baseline, digest

D = Path("bounds")
D.mkdir(exist_ok=True)


def corrections(y, curve, h):
    obs = np.stack([y[-100 * k - 100 : len(y) - 100 * k] for k in range(3)])
    ok = np.isfinite(obs) & (obs >= 0)
    if ok[0].sum() < 75:
        return {}
    shifts = np.array(
        [
            (x[q] - curve[:100][q]).mean() if q.sum() >= 75 else np.nan
            for x, q in zip(obs, ok)
        ]
    )
    margin = np.array(
        [max(5.0, 0.03 * x[q].mean()) if q.sum() else np.inf for x, q in zip(obs, ok)]
    )
    conservative = shifts.clip(min=0) - np.minimum(shifts.clip(min=0), margin)
    conservative += np.minimum(0, shifts + margin)
    shared = (
        min(conservative)
        if np.all(conservative > 0)
        else max(conservative)
        if np.all(conservative < 0)
        else 0.0
    )
    bound = 0.25 * min(float(np.std(obs[0, ok[0]])), float(np.std(curve[:100][ok[0]])))
    return {
        k: np.maximum(curve + d, 0.0)
        for k, d in dict(
            supported=shared * np.exp(-h / 120),
            limited=np.clip(shifts[0], -bound, bound) * np.exp(-h / 120),
            both=np.clip(shared, -bound, bound) * np.exp(-h / 336),
        ).items()
    }


for c in CASES:
    t, prior, names, targets = data(c)
    time, x = baseline(c)
    assert np.array_equal(targets, time) and time[0] - 900 == t[-1]
    h = (time - t[-1]) / 3600
    meta = {}
    for s, loss, scale in [
        ("usual", 0, 1.0),
        ("low", 0, 0.97),
        ("high", 0, 1.03),
        ("outage", 96, 1.0),
    ]:
        keep = t[::3] <= t[-1] - 900 * loss
        y = prior[::3][keep] * scale
        assert len(y) >= 300
        data_out = {k: x.copy() for k in ("supported", "limited", "both")}
        active = []
        for j in range(x.shape[1]):
            updates = corrections(y[:, j], x[:, j], h)
            if updates:
                active.append(j)
            for k, p in updates.items():
                data_out[k][:, j] = p
        extras = {}
        for method, z in data_out.items():
            check = z.copy()
            check[:, 2:10] = x[:, 2:10]
            extras[method + "blind"] = check
        data_out.update(extras)
        f = D / f"{c}-{s}.npz"
        np.savez_compressed(f, t=time, **data_out)
        meta[s] = dict(
            first=int(time[0]),
            last=int(time[-1]),
            cutoff=int(t[::3][keep][-1]),
            sha256=digest(f),
            adjusted=active,
        )
    (D / f"{c}.json").write_text(json.dumps(meta, indent=2) + "\n")
