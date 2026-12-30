"""Build sufficient statistics for shared-observation uncertainty at fixed forecasts."""

import json
import os
from contextlib import closing
from pathlib import Path

import numpy as np
from density import ARCHIVE, KEYS, SITES, THERMAL, connect, digest, get, load, readings

ROOT = Path(__file__).resolve().parent
PRIOR = ROOT / "slip-levels.json"


def leverage(diff, quarter):
    # Positive difference is competitor minus candidate. Preserve each clock.
    blocks = quarter // 100
    grouped = np.bincount(blocks, weights=diff)
    slope = 2.0 / len(quarter)
    return {
        "mean": slope * diff.sum(),
        "tide": slope * abs(grouped).sum(),
        "independent": slope * abs(diff).sum(),
    }


def compare(db, day, prior, series):
    rec = prior["issues"][day]
    metrics = rec["metrics"]["all"]
    issue = rec["meta"]["issue"]
    n = 4 * int(rec["meta"]["supported_h"])
    ticks = series["times"][:n]
    assert (
        ticks[0] == issue + 900
        and np.all(np.diff(ticks) == 900)
        and series["sites"].tolist() == list(SITES)
    )
    evidence = []
    for j, s in enumerate(SITES):
        if s not in metrics:
            continue
        obs, _ = get(db, s, THERMAL, ticks[0], ticks[-1])
        hist = readings(db, s, issue - 90000, issue)
        held = hist[max(hist)][0]
        i = np.array([k for k, t in enumerate(ticks) if t in obs])
        actual = np.array([obs[ticks[k]] for k in i])
        assert len(i) == len(obs) == metrics[s]["base"]["n"]
        for name, controls in [
            ("slip", ("pair", "normal", "backwards", "hold")),
            ("slip_solver", ("base", "normal_solver", "backwards_solver", "hold")),
        ]:
            y = {
                q: np.full(len(i), held) if q == "hold" else series[q][i, j]
                for q in (name, *controls)
            }
            for k, v in y.items():
                err = v - actual
                np.testing.assert_allclose(
                    [np.sqrt(np.mean(err**2)), np.mean(err)],
                    [metrics[s][k]["rmse"], metrics[s][k]["bias"]],
                    rtol=0.0,
                    atol=1.0e-10,
                )
            evidence.append(
                {
                    "station": s,
                    "day": day,
                    "method": name,
                    "n": len(i),
                    "alternatives": {b: leverage(y[b] - y[name], i) for b in controls},
                }
            )
    return evidence


def run():
    out = Path(os.environ["U"])
    dbfile = Path(os.environ["REF"])
    assert digest(dbfile) == ARCHIVE
    prior = load(PRIOR)
    rows = []
    with closing(connect(dbfile)) as db:
        for d in KEYS:
            with np.load(out / "slip" / "point" / (d + ".npz")) as arrays:
                rows.extend(compare(db, d, prior, arrays))
    assert len(rows) == 78 and sum(r["n"] for r in rows) == 100690
    stats = {"archive": ARCHIVE, "previous": digest(PRIOR), "rows": rows}
    (out / "windbias.json").write_text(
        json.dumps(stats, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run()
