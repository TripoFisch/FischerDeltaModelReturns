"""Hydraulic consequence of replacing only the rounded area rows."""

import hashlib
import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pool
from cover import codes, load_evidence
from guard import proposal, trial
from survey import datasets, exact, methods, serialized


def fingerprint(*columns):
    return hashlib.sha256(np.array(columns, dtype="<f8").tobytes()).hexdigest()


def tables():
    frozen = json.loads(
        Path(__file__)
        .resolve()
        .parents[1]
        .joinpath("storage_export_guard_20261230/guard.json")
        .read_bytes()
    )
    rows = {}
    for path, bed, dx in datasets():
        actual = trial(bed, dx)
        assert actual == frozen[path.stem]
        _, h, a = next(methods(bed, dx))
        z, ref = serialized(h, a)
        original = fingerprint(z, ref)
        item = {"installed": (z, ref)}
        for kind in ("volume", "slope"):
            losses = actual[kind]["fallback"]
            if losses:
                item[kind] = (z.copy(), ref.copy())
                assert fingerprint(*item[kind]) == original
            else:
                item[kind] = serialized(
                    z, proposal(bed, dx**2, z, ref, kind == "slope")
                )
                assert np.array_equal(z, item[kind][0])
                assert fingerprint(*item[kind]) != original
        rows[path.stem] = item
    return rows


def record(*args):
    # Tap the public element reads already made by the control, without
    # extra solver advances, changing its forcing or rewriting its code.
    native = pool.fdmr_py.SaintVenant
    history = []

    class Observer:
        def __init__(self, *a, **kw):
            self.engine = native(*a, **kw)

        def __getattr__(self, name):
            return getattr(self.engine, name)

        def elements(self):
            row = self.engine.elements()
            history.append(row.copy())
            return row

    with patch.object(pool.fdmr_py, "SaintVenant", Observer):
        result = pool.simulate(*args, diagnose=True)
    return result, np.array(history)


def stats(x):
    return {
        "mean_abs": float(abs(x).mean()),
        "max_abs": float(abs(x).max()),
        "bias": float(x.mean()),
        "count": len(x),
    }


def statistics(rows, reference, bed, area, dt):
    state = rows[:, 0]
    _, direct = exact(np.sort(bed), area, state)
    error = rows[:, -1] - direct
    compare = rows - reference
    out = {
        "curve_m3": stats(error),
        "stage_change_m": stats(compare[:, 0]),
        "storage_change_m3": stats(compare[:, -1]),
        "flow_change_m3s": [stats(x) for x in compare[:, 1:-1].T],
    }
    for hours in (1, 6, 24):
        offset = 3600 * hours // dt
        out[str(hours)] = stats(error[offset:] - error[:-offset])
    return out


def run():
    p, levels, areas, gates = pool.inputs()
    settings = tables()
    fingerprints = {
        k: {n: fingerprint(*v) for n, v in variants.items()}
        for k, variants in settings.items()
    }
    bedsets = settings[p.name]
    _, bed, area, owner, z, _, _ = load_evidence()
    valid, c = codes(owner, z[:, :, 4])
    recorded = json.loads(Path(pool.__file__).with_name("pool.json").read_bytes())
    rows = {}
    for baseline in recorded["runs"]:
        dt = baseline["dt"]
        runs = {}
        for name, (knots, a) in bedsets.items():
            assert np.array_equal(knots, levels[:-1])
            combined = np.r_[a, a[-1]]
            if name == "installed":
                assert np.array_equal(areas, combined)
            r, history = record(
                dt, levels, combined, gates, bed, area, valid[0], c[0] == 6
            )
            if name == "installed":
                assert r == baseline
                control = history
            runs[name] = {"hydraulics": r}
            if "failure" not in r:
                runs[name].update(statistics(history, control, bed, area, dt))
        rows[str(dt)] = runs
    return {"hashes": fingerprints, "runs": rows}


if __name__ == "__main__":
    print(json.dumps(run(), indent=1, allow_nan=False))
