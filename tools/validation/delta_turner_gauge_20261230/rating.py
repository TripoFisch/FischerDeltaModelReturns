"""Station-only diagnostic of possible phase disagreement. Never predict with this fit."""

import sys
from pathlib import Path

import numpy as np
from offset import shift
from timing import KEYS, MAPS, PRIOR, load, read, record, screen

CLOCKS = {"early60": -4, "early30": -2, "same": 0, "late30": 2, "late60": 4}


def inputs(d, x):
    m = load(PRIOR / "cohorts.json")[d]
    t = m["issue"] + np.arange(1, int(m["hours"] * 4) + 1) * 900
    rows, hashes = read(x / "turner", d)
    refs = load(MAPS / "flow.json")["receipts"]
    assert all(refs[key] == v for key, v in hashes.items())
    obs, _ = screen(rows, t)
    return np.array([obs["TRN", s] for s in (1, 21, 20)])


def design(z, v, reference):
    d = z - reference
    return np.column_stack((np.ones_like(v), v, d, v * d))


def fit(rows):
    x = np.hstack(rows)
    z, v, q = x[:, np.isfinite(x).all(axis=0)]
    ref = float(np.mean(z))
    terms = design(z, v, ref)
    assert np.linalg.matrix_rank(terms) == 4
    return {
        "n": len(z),
        "ref": ref,
        "full": np.linalg.lstsq(terms, q, rcond=None)[0].tolist(),
        "speed": np.linalg.lstsq(terms[:, :2], q, rcond=None)[0].tolist(),
    }


def compare(data, rating):
    z, v, q = data
    levels = {k: shift(z, offset) for k, offset in CLOCKS.items()}
    ok = np.isfinite(q + v)
    for a in levels.values():
        ok &= np.isfinite(a)
    ref = rating["ref"]
    designs = {k: design(a[ok], v[ok], ref) for k, a in levels.items()}
    predictions = {k: a @ rating["full"] for k, a in designs.items()}
    predictions["speed"] = designs["same"][:, :2] @ rating["speed"]
    report = {}
    for k, mask in (
        ("all", np.ones(int(ok.sum()), dtype=bool)),
        ("positive", q[ok] > 0),
        ("negative", q[ok] < 0),
    ):
        scores = {"n": int(mask.sum())}
        for name, y in predictions.items():
            e = (y - q[ok])[mask]
            if len(e):
                scores[name] = float(np.sqrt(np.mean(e * e)))
        report[k] = scores
    return report


def main(w, x, ref, out):
    data = {d: inputs(d, x) for d in KEYS}
    rows = {}
    for d, row in data.items():
        train = [t for t in ("11-02", "11-19") if t != d]
        r = fit([data[t] for t in train])
        result = compare(row, r)
        rows[d] = {"train": train, "fit": r, "scores": result, "quarters": row.shape[1]}
        print(d, r["full"], result["all"])
        if d == "10-18":
            print(result["positive"], result["negative"])
    record(rows, out / "rating.json")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
