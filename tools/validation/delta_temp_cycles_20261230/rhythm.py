"""Short-memory boundary predictions on identical measured temperatures."""

from pathlib import Path
import sqlite3
import sys
import json
import numpy as np
from inflow import evaluate, summarize, fit, DT, HOUR, PAST, heat, ARCHIVE, digest
from waves import basis, DAY

NAMES = ("constant", "solar", "both", "binned", "replaced")


def predict(t, met, past, constant):
    origin = t[PAST - 1]
    assert all(origin - 7 * DAY < s <= origin for s in past)
    hours = {(origin - s) // HOUR for s in past}
    active = len(hours) >= 72 and len({h // 24 for h in hours}) >= 5
    out = np.full((len(t) - PAST, len(NAMES)), constant, dtype=float)
    info = dict(
        history=active,
        hours=len(hours),
        solar=False,
        both=False,
        binned=False,
        replaced=False,
    )
    if not active:
        return out, info
    times = np.array(sorted(past))
    observed = np.array([past[s][0] for s in times])
    X = basis(times - origin)
    forecast = basis(t[PAST:] - origin)
    centre = basis(np.arange(-99, 1) * DT).mean(axis=0)
    for k, count in enumerate((4, 6), start=1):
        if np.linalg.cond(X[:, :count]) >= 100:
            continue
        coef, _, rank, _ = np.linalg.lstsq(X[:, :count], observed, rcond=None)
        if rank == count:
            out[:, k] += (forecast - centre)[:, 2:count] @ coef[2:]
            info[NAMES[k]] = True
    hr = (times // HOUR) % 24
    if all(len(set(times[hr == i] // DAY)) >= 4 for i in range(24)):
        bins = np.array([observed[hr == i].mean() for i in range(24)])
        out[:, 3] += bins[t[PAST:] // HOUR % 24] - bins.mean()
        info["binned"] = True
    q = heat.net_flux(constant, *met[:PAST].T)
    factor = DT / heat.RHO_CP
    scale = fit(t[:PAST], past, np.cumsum(q) * factor, origin)
    if scale is not None and 0.0 < scale <= 1.0:
        reference = q.mean()
        y = constant
        for j, atm in enumerate(met[PAST:]):
            heat_step = scale * factor * (heat.net_flux(y, *atm) - reference)
            y = constant + (y - constant) * np.exp(-DT / DAY) + heat_step
            out[j, 4] = y
        info["replaced"] = True
    assert np.isfinite(out).all() and out.min() >= -2 and out.max() <= 45
    return out, info


if __name__ == "__main__":
    work, root, archive = map(Path, sys.argv[1:])
    assert digest(archive) == ARCHIVE
    db = sqlite3.connect(archive.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    result = summarize(evaluate(work, root, db, predict, NAMES), NAMES)
    db.close()
    print(json.dumps(result, indent=2, allow_nan=False))
