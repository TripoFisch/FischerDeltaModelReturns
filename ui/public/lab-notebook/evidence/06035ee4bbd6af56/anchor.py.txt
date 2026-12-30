"""Recenter the previous daily and tidal cycles using pre-issue measurements only."""

import json
import sys
from contextlib import closing
from pathlib import Path

import numpy as np
from check_anchor import summarize, verify
from imports import HERE, HOUR, KEYS, PAST, connect, evaluate
from waves import basis


def update(t, past, constant, support):
    origin = t[PAST - 1]
    assert all(origin - 7 * 24 * HOUR < s <= origin for s in past)
    stamps = np.array(sorted(past), dtype=int)
    out = {key: np.full(len(t) - PAST, constant, dtype=float) for key in ("latest", "robust", "daily")}
    applied = {k: False for k in out}
    if not past or origin - stamps[-1] > 4 * HOUR:
        return out, applied
    prior = basis(stamps - origin)
    y = np.array([past[u][0] for u in stamps])
    future = basis(t[PAST:] - origin)
    recent = stamps > origin - 6 * HOUR
    periods = len(set((origin - stamps[recent]) // HOUR))
    for k in out:
        n = 4 if k == "daily" else 6
        if not support["solar" if n == 4 else "both"] or (k != "latest" and periods < 3):
            continue
        coef, _, rank, _ = np.linalg.lstsq(prior[:, :n], y, rcond=None)
        assert rank == n and np.linalg.cond(prior[:, :n]) < 100
        residual = y - prior[:, 2:n] @ coef[2:]
        level = residual[-1] if k == "latest" else np.median(residual[recent])
        values = level + future[:, 2:n] @ coef[2:]
        if np.isfinite(values).all() and -2 <= values.min() <= values.max() <= 45:
            applied[k] = True
            out[k] = values
    return out, applied


def run(work, root, archive, folder):
    old = json.loads((HERE.parent / "delta_temp_cycles_20261230/rhythm.json").read_bytes())["records"]
    ref = json.loads((HERE.parent / "delta_temp_transfer_20261230/aligned.json").read_bytes())["issues"]
    with closing(connect(archive)) as db:
        rows = {day: evaluate(day, work, root, db, old[day], ref[day]["meta"], update) for day in KEYS}
    d = {"records": rows, "summary": summarize(rows)}
    verify(d)
    (folder / "anchor.json").write_text(json.dumps(d, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
