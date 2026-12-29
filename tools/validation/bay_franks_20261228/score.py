"""Matched scores by station, start and lead. Keep dependence and support visible."""

import json
import sys

import numpy as np
from exchange import CASES

from audit import series
from ledger import HERE

BANDS = {
    "whole": (0, 336),
    "d1-2": (0, 48),
    "d3-5": (48, 120),
    "d6-10": (120, 240),
    "d11-14": (240, 336),
    "week2": (168, 336),
    "d14": (312, 336),
}
PRIMARY = ("Old R at Bacon Island", "Holland Cut near Bethel Island")
ARMS = ("reference", "separate", "lower", "loop")


def measure(error):
    return {
        "rmse": float(np.mean(error**2) ** 0.5),
        "mae": float(np.abs(error).mean()),
        "bias": float(error.mean()),
    }


def compare(case, arms):
    ref, ctrl = series(case, "reference")
    t = ctrl["t"]
    with np.load(HERE / (case + "-observed.npz")) as source:
        np.testing.assert_array_equal(source["t"], t)
        actual = source["actual"]
        hold = source["hold"]
        names = source["names"].tolist()
    assert np.all(np.diff(t) == 900)
    y = {"hold": np.broadcast_to(hold, actual.shape), "reference": ctrl["y"]}
    neutral, zero = series(case, "neutral")
    assert neutral["max_change"] < 1e-5
    np.testing.assert_allclose(zero["y"], ctrl["y"], rtol=0, atol=1e-5)
    for arm in arms[1:]:
        rec, p = series(case, arm)
        if arm not in ("west", "history"):
            assert (
                rec["max_partition_residual"] < 1e-9
                and rec["min_sector"] >= 0
                and rec["max_draw"] <= 1
            )
        np.testing.assert_array_equal(t, p["t"])
        assert p["y"].shape == actual.shape and np.isfinite(p["y"]).all()
        y[arm] = p["y"]
    h = (t - ref["issue"]) / 3600
    assert h[0] == 0.25 and h[-1] in (332, 336)
    report = {}
    for band, (lo, hi) in BANDS.items():
        rows = report[band] = {}
        for j, name in enumerate(names):
            ok = (h > lo) & (h <= hi) & np.isfinite(actual[:, j])
            count = int(ok.sum())
            row = rows[name] = {"n": count, "eligible": count >= 24}
            for arm, v in y.items():
                e = v[ok, j] - actual[ok, j]
                row[arm] = measure(e) if count and np.isfinite(e).all() else None
    return report


def wins(row, arm, metric="rmse", against="reference"):
    return bool(
        row["eligible"] and row[against] and row[arm][metric] < row[against][metric]
    )


def decide(report, arm):
    whole = {k: d["whole"] for k, d in report.items()}
    metrics = {}
    for site in PRIMARY:
        full = sum(
            wins(rows[site], arm) and wins(rows[site], arm, "mae")
            for rows in whole.values()
        )
        late = sum(wins(d["week2"][site], arm) for d in report.values())
        metrics[site] = [full, late]
    losses = []
    for case, rows in whole.items():
        for name, r in rows.items():
            if r["eligible"] and r[arm]["rmse"] > 1.05 * r["reference"]["rmse"]:
                losses.append([case, name, r["reference"]["rmse"], r[arm]["rmse"]])
    eligible = all(min(v) >= 3 for v in metrics.values()) and not losses
    return {"sites": metrics, "losses": losses, "advance": eligible}


def tally(rows, arm, against):
    valid = [r for r in rows.values() if r["eligible"] and r[against]]
    changes = np.array([r[arm]["rmse"] - r[against]["rmse"] for r in valid])
    return [int(sum(changes < -1e-6)), int(sum(changes > 1e-6)), len(valid)]


def save(name, d, check):
    path = HERE / name
    if check:
        assert json.loads(path.read_bytes()) == d
    else:
        path.write_text(json.dumps(d, allow_nan=False, indent=2) + "\n")


def summarize(arms=ARMS, stem="scores", check=False):
    report = {case: compare(case, arms) for case in CASES}
    save(stem + ".json", report, check)
    verdicts = {arm: decide(report, arm) for arm in arms[1:]}
    save(stem + "-decisions.json", verdicts, check)
    for case, bands in report.items():
        rows = bands["whole"]
        print(
            case,
            "vs hold W/L/N",
            *[tally(rows, a, "hold") for a in arms[:2]],
            "vs control",
            tally(rows, arms[1], "reference"),
        )
        for name in (
            *PRIMARY,
            "False River near Oakley",
            "Dutch Slough at Jersey Island",
            "OH4",
            "VCU",
        ):
            row = rows[name]
            print(
                name[:13],
                row["n"],
                *[round(row[k]["rmse"], 2) if row[k] else "-" for k in ("hold", *arms)],
            )
    print(verdicts[arms[1]])
    return report, verdicts


if __name__ == "__main__":
    summarize(check="--check" in sys.argv)
