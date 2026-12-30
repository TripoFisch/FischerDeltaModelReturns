"""Aggregate without parcel coordinates. Retain the direction, date and elapsed time."""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from long import HOURS, MODES, ROLLOVER, SEEDS, TOTAL

DAYS = ("10-18", "11-02", "11-19")


def cross(v):
    # Only products of distinct paired seeds. E[di.dj] = square of mean response.
    gram = v @ v.T
    n = len(v)
    return float((gram.sum() - gram.trace()) / (n * (n - 1) * TOTAL**2))


def statistics(x, ref, control):
    # Each row holds counts for a seed. TV includes the common exit bin.
    def tv(a, b):
        return abs(a - b).sum(axis=-1) / (2 * TOTAL)

    pair = tv(x, ref)
    other = tv(x[:, None, :], ref[None, :, :])
    independent = other[~np.eye(len(x), dtype=bool)]
    pooled = []
    for size in (1, 2, 3, 6):
        a, b = (v.reshape(-1, size, v.shape[-1]).mean(axis=1) for v in (x, ref))
        pooled.append(float(tv(a, b).mean()))
    delta = x - ref
    bench = control - ref
    omit = [
        cross(np.delete(bench, i, axis=0)) - cross(np.delete(delta, i, axis=0))
        for i in range(len(x))
    ]
    return {
        "matched": float(pair.mean()),
        "independent": float(independent.mean()),
        "pooled": pooled,
        "cross": cross(delta),
        "advantage": cross(bench) - cross(delta),
        "leave_min": min(omit),
        "leave_max": max(omit),
        "wins": int((pair < tv(control, ref)).sum()),
    }


def collapse(x):
    return np.column_stack((x[:, :-1].reshape(len(x), -1, 10).sum(axis=2), x[:, -1]))


def analyse(root, day):
    base = {}
    rolls = {}
    starts = set()
    for name in MODES:
        key = day + "-" + name
        receipt = json.loads((root / (key + ".json")).read_bytes())
        assert day == receipt["day"] and name == receipt["method"]
        starts.add(receipt["start"])
        x = np.load(root / (key + ".npy")).astype(np.int64)
        assert (
            x.shape[:3] == (2, len(SEEDS), 5)
            and (x >= 0).all()
            and (x.sum(axis=-1) == TOTAL).all()
        )
        base[name] = x
        if name in ROLLOVER:
            rolls[name] = {
                k: receipt[k]
                for k in ("days", "same_counts", "same_endpoints", "hashes")
            }
    assert len(starts) == 1
    r = []
    for i, sign in enumerate((1, -1)):
        for j, h in enumerate(HOURS):
            row = {}
            truth = base["reference"][i, :, j]
            control = base["sample"][i, :, j]
            for name, data in base.items():
                v = data[i, :, j]
                mass = abs(v[:, -1] - truth[:, -1]) / TOTAL
                row[name] = {
                    "bins": statistics(v, truth, control),
                    "places": statistics(
                        collapse(v), collapse(truth), collapse(control)
                    ),
                    "mass": float(mass.mean()),
                    "max_mass": float(mass.max()),
                    "exits": v[:, -1].tolist(),
                }
            r.append({"sign": sign, "hours": h, "methods": row})
    return {
        "day": day,
        "start": starts.pop(),
        "seeds": SEEDS,
        "water": TOTAL,
        "rolls": rolls,
        "rows": r,
    }


if __name__ == "__main__":
    path = Path(sys.argv[1])
    out = Path(sys.argv[2])
    for day in DAYS:
        p = path / "factor"
        diagnostics = {
            k: json.loads((p / ("precision-" + day + "-" + k + ".json")).read_bytes())
            for k in ROLLOVER
        }
        cache = Path(sys.argv[3])
        inputs = {
            f.name: hashlib.sha256(f.read_bytes()).hexdigest()
            for f in (
                cache / (day + "-" + k)
                for k in ("limited.npy", "curve.npy", "index.npz")
            )
        }
        report = {
            "old": analyse(path, day),
            "both": analyse(path / "both", day),
            "diagnostics": diagnostics,
            "decoded": inputs,
        }
        (out / (day + ".json")).write_text(
            json.dumps(report, indent=1, allow_nan=False) + "\n"
        )
