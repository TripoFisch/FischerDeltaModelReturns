"""Evaluate independent implementation and half-length prior on all lead bands."""

import sys

import numpy as np

from audit import series
from history_scores import DATES, gate
from ledger import HERE
from score import BANDS, PRIMARY, measure, save


def evaluate(case):
    arms = ["native", "prior", "short"]
    data = {a: series(case, a) for a in arms}
    issue = series(case, "west")[0]["issue"]
    with np.load(HERE / (case + "-observed.npz")) as z:
        names = z["names"].tolist()
        t = z["t"]
        actual = z["actual"]
        hold = z["hold"]
    for a, (r, values) in data.items():
        np.testing.assert_array_equal(values["t"], t)
        if a != "short":
            _, old = series(case, "west" if a == "native" else "history")
            np.testing.assert_allclose(values["y"], old["y"], rtol=0, atol=1e-5)
    h = (t - issue) / 3600
    out = {}
    for band, (lo, hi) in BANDS.items():
        rows = out[band] = {}
        for j, name in enumerate(names):
            ok = (h > lo) & (h <= hi) & np.isfinite(actual[:, j])
            row = rows[name] = {"n": int(ok.sum()), "eligible": bool(ok.sum() >= 24)}
            obs = actual[ok, j]
            row["hold"] = (
                measure(hold[j] - obs) if np.isfinite(hold[j]) and len(obs) else None
            )
            for a in arms:
                row[a] = measure(data[a][1]["y"][ok, j] - obs) if len(obs) else None
    return out


if __name__ == "__main__":
    report = {case: evaluate(case) for case in DATES}
    decisions = {a: gate(report, "native", a) for a in ("prior", "short")}
    save("native-scores.json", report, "--check" in sys.argv)
    save("native-decisions.json", decisions, "--check" in sys.argv)
    print(decisions)
    for site in PRIMARY:
        for c, d in report.items():
            print(
                site[:6],
                c,
                *[
                    round(d["whole"][site][k]["rmse"], 2)
                    for k in ("hold", "native", "prior", "short")
                ],
            )
