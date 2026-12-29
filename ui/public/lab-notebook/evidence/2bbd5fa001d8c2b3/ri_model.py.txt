"""Archive corrections at the issue clock. Hold out all verification observations."""

from collections import defaultdict

import numpy as np

from ri_methods import DAY, correction, known


def at_launch(index, history, forecasts, slot, delay):
    report, pairs = known(index[: slot + 1], history[slot], forecasts[:slot], delay)
    return correction(report), pairs, report


def guarded(inputs, delay):
    index, history, base, last = inputs
    future = index[:, None] + DAY
    absolute = history[:, :, -1:]
    outputs = defaultdict(list)
    summary = []
    for row in range(len(index)):
        offsets, pairs, err = at_launch(index, history, base, row, delay)
        # Destroy or truncate later forecasts, later histories, and history
        # samples not yet available to the correction under this delay.
        short = history[: row + 1].copy()
        if delay:
            short[-1, :, -delay:] = np.nan
        truncated = base[: row + 1].copy()
        withheld = at_launch(index[: row + 1], short, truncated, row, delay)
        np.testing.assert_array_equal(err, withheld[2])
        assert pairs == withheld[1]
        for k, v in offsets.items():
            np.testing.assert_array_equal(v, withheld[0][k])
            outputs[k].append(base[row] + v)
        summary.append(
            {
                "issue_day": index[row],
                "pairs": pairs,
                "distinct_days": len({a[1] for a in pairs}),
                "finite": np.isfinite(err).sum((-1, -2)),
                "verified_mask": True,
            }
        )
    pred = {k: np.stack(v) for k, v in outputs.items()}
    pred["last"] = np.broadcast_to(last[..., None], base.shape)
    pred["mean"] = np.broadcast_to(absolute, base.shape)
    np.testing.assert_array_equal(base, pred["base"])
    return future, pred, summary


def paired(truth, pred, clean=None):
    ok = np.isfinite(truth) & np.isfinite(np.stack(list(pred.values()))).all(0)
    if clean is not None:
        ok &= clean
    return ok


def rmse(e2):
    finite = np.isfinite(e2)
    n = finite.sum((0, 2))
    by = np.divide(np.nansum(e2, axis=(0, 2)), np.maximum(n, 1))
    return {
        "n": n.sum(),
        "counts": n,
        "error": np.sqrt(by[n > 0].mean()) if n.any() else None,
        "stations": [
            v if use else None for v, use in zip(np.sqrt(by), n > 0, strict=True)
        ],
    }


def coverage(ok, future):
    return {
        "actual_dates": len(
            np.unique(np.broadcast_to(future[:, None, :], ok.shape)[ok])
        ),
        "available": ok.sum(),
        "potential": ok.size,
        "launches": ok.any((1, 2)).sum(),
    }


def scores(truth, pred, days, clean=None):
    ok = paired(truth, pred, clean)
    cert = coverage(ok, days)
    results = {}
    for key, h in pred.items():
        err = np.where(ok, (h - truth) ** 2, np.nan)
        values = {}
        for part, selection in [
            ("all", slice(None)),
            ("first", slice(0, 1)),
            ("seventh", slice(6, 7)),
            ("week2", slice(7, 14)),
            ("last", slice(-1, None)),
        ]:
            a = rmse(err[..., selection])
            values[part] = a
        values["change"] = ((h != pred["base"]) & ok).sum()
        results[key] = values
    return {"coverage": cert, "scores": results}


def rank(summary):
    rows = summary["scores"]
    old = rows["base"]
    eligible = [k for k in rows if k not in ("last", "mean")]
    return {
        k: 0.5
        * sum(
            rows[k][label]["error"] / old[label]["error"] for label in ("all", "last")
        )
        for k in eligible
    }


def criteria(summary):
    table = {}
    old = summary["scores"]["base"]
    for k, v in summary["scores"].items():
        baseline = np.asarray(old["all"]["stations"])
        new = np.asarray(v["all"]["stations"])
        assert np.isfinite(new).all() and np.all(baseline > 0)
        wins = (new < baseline - 1e-10).sum()
        damage = new / baseline - 1
        full = v["all"]["error"] < old["all"]["error"]
        last = v["last"]["error"] < old["last"]["error"]
        table[k] = {
            "wins": wins,
            "max_damage": damage.max(),
            "all": full,
            "last": last,
            "pass": bool(full and last and wins >= 5 and damage.max() <= 0.05),
        }
    return table


def stress(truth, pred, days, clean):
    ok = paired(truth, pred)
    _, mapping = np.unique(days, return_inverse=True)
    blocks = [
        np.arange(j, min(stop, j + 7))
        for start, stop in ((0, 22), (22, 39))
        for j in range(start, stop, 7)
    ]

    def summary(e2):
        dates = []
        for i, a in enumerate(np.moveaxis(e2, 1, 0)):
            active = np.isfinite(a)
            sums = np.bincount(mapping[active], weights=a[active])
            sizes = np.bincount(mapping[active])
            dates.append(np.mean(sums[sizes > 0] / sizes[sizes > 0]))

        def sub(z):
            return rmse(z)["error"]

        return {
            "equal_dates": np.sqrt(np.mean(dates)),
            "clean": sub(np.where(clean, e2, np.nan)),
            "spring": sub(e2[:22]),
            "july": sub(e2[22:]),
            "omit_sites": [sub(np.delete(e2, j, axis=1)) for j in range(9)],
            "omit_blocks": [sub(np.delete(e2, b, axis=0)) for b in blocks],
        }

    return {
        "blocks": blocks,
        "scores": {
            k: summary(np.where(ok, (h - truth) ** 2, np.nan)) for k, h in pred.items()
        },
    }
