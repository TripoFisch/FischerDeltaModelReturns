"""Break paired mean square into 25-hour and within-period components."""

import json
import sys
from contextlib import closing
from pathlib import Path

import numpy as np
from check_cases import (
    DIAGNOSTIC,
    KEYS,
    SITES,
    connect,
    load,
    readings,
    reviewed_inputs,
)


def split(matrix, valid, size):
    weights = 0
    terms = np.zeros((matrix.shape[1], 3))
    useful = 0
    for start in range(0, len(valid) - size + 1, size):
        keep = valid[start : start + size]
        if 5 * keep.sum() < 4 * size:
            continue
        err = matrix[start : start + size][keep]
        center = err.mean(axis=0)
        terms[:, 0] += (err**2).sum(axis=0)
        terms[:, 1] += len(err) * center**2
        terms[:, 2] += ((err - center) ** 2).sum(axis=0)
        weights += len(err)
        useful += 1
    assert weights > 0
    terms /= weights
    np.testing.assert_allclose(terms[:, 0], terms[:, 1] + terms[:, 2], rtol=1e-10, atol=1e-12)
    return int(weights), useful, terms


def run(root, archive, out):
    prior = load(out / "retrospective.json")
    records = {}
    with closing(connect(archive)) as conn:
        for day in KEYS:
            data, _, delta, _, n, _ = reviewed_inputs(root, out, day, DIAGNOSTIC)
            issue = prior[day]["issue"]
            t = data["times"][:n]
            cases = records[day] = {}
            for j, s in enumerate(SITES):
                if s not in prior[day]["sites"]:
                    continue
                actual = readings(conn, s, issue + 1, int(t[-1]))
                truth = np.array([actual.get(q, (np.nan, None))[0] for q in t])
                valid = np.isfinite(truth)
                cols = []
                for key in ("base", "pair"):
                    err = data[key][:n, j].astype(float) - truth
                    for k in ("original", *DIAGNOSTIC):
                        y = err if k == "original" else err + delta[k][:n, j]
                        assert abs(np.sqrt(np.mean(y[valid] ** 2)) - prior[day]["sites"][s][key][k]) < 1e-10
                        cols.append((key, k, y))
                matrix = np.column_stack([r[2] for r in cols])
                cases[s] = {}
                for hours in (24, 25, 48):
                    support, count, terms = split(matrix, valid, hours * 4)
                    r = cases[s][str(hours)] = {"quarters": support, "windows": count}
                    for (key, k, _), values in zip(cols, terms, strict=True):
                        r.setdefault(key, {})[k] = dict(
                            zip(("total", "slow", "fast"), values.tolist(), strict=True)
                        )
    (out / "windows.json").write_text(json.dumps(records, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
