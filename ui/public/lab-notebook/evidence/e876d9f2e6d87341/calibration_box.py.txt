"""Station-level error envelopes for the linear direct fixed forecast."""

from __future__ import annotations

import json
import sys
from contextlib import closing
from dataclasses import replace
from itertools import product
from pathlib import Path

import numpy as np
from actual_hold import (
    AHEAD,
    GROUPS,
    ORIGIN,
    SITES,
    START,
    STEP,
    centered,
    fallback,
    sources,
    travel,
    verifying,
)
from arrival_cases import prepare
from duration import classify
from finite_boundary import delays
from ledger_cases import receipt
from receipts import save
from source_case import connect, frame, issues, load_window
from support_gate import FIXED, direct

ROOT = Path(__file__).resolve().parents[1]


def decomposition(name, r, t, prefix, feed):
    anchor = fallback(feed, t, prefix[r["target"]])
    p = prepare(name, r, {k: v[::4] for k, v in prefix.items()}, 1)
    clocks = delays(p)
    contributions = []
    for k, v in p.u.items():
        member = replace(p, u={k: v})
        _, q, _ = travel(member, prefix, FIXED, clocks, classify(member, "transit"))
        x = centered(q, anchor.width)
        contributions.append(x[START:] - x[anchor.time])
    hold = np.full(AHEAD, anchor.held)
    return hold, np.stack(contributions, axis=1), anchor.width


def gain_amps(n, level, drift):
    data = 1 + level * np.array(list(product((-1, 1), repeat=n - 1 + int(drift))))
    return data if drift else data[:, [0, 0, *range(1, n - 1)]]


def paired(matrix, gains):
    """Each row of the response has hold, negative target and feeder changes."""
    full = np.sum((gains @ matrix) * gains, axis=1)
    base = np.sum((gains[:, :2] @ matrix[:2, :2]) * gains[:, :2], axis=1)
    return base, full


def stress(matrix, n, drift):
    amps = gain_amps(len(matrix), 0.05, drift)
    raw, trial = paired(matrix, amps)
    margin = raw - trial
    i = int(np.argmin(margin))

    def worst(level):
        x, y = paired(matrix, gain_amps(len(matrix), level, drift))
        return float(np.min(x - y))

    lo, hi = 0.0, 0.20
    if worst(0.0) <= 0:
        threshold = 0.0
    elif worst(hi) > 0:
        threshold = None
    else:
        for _ in range(45):
            mid = (lo + hi) / 2
            if worst(mid) > 0:
                lo = mid
            else:
                hi = mid
        threshold = hi
    return {
        "n": len(margin),
        "adverse": int((margin <= 0).sum()),
        "min_gain_ss": margin[i],
        "hold_at_worst": np.sqrt(raw[i] / n),
        "trial_at_worst": np.sqrt(trial[i] / n),
        "gain_levels": amps[i].tolist(),
        "break_even": threshold,
    }


def matrix_for(q, name, net, stamp, ref, spans):
    r = net["network"]["routes"][name]
    site = r["target"]
    feed = sources()[site]
    history = {k: q[k][: ORIGIN - 3].copy() for k in (site, *r["dist_m"])}
    h, u, w = decomposition(name, r, stamp, history, feed)
    pred, _ = direct(name, r, stamp, 1, history, feed, FIXED)
    ok = np.isfinite(pred)
    if not np.allclose((h + u.sum(axis=1))[ok], pred[ok], rtol=1e-9, atol=1e-9):
        raise ArithmeticError("Unscaled basis")
    gains = [1.05, *[0.95 if i % 2 == 0 else 1.05 for i in range(len(r["dist_m"]))]]
    varied = {k: g * history[k] for k, g in zip(history, gains, strict=True)}
    actual, _ = direct(name, r, stamp, 1, varied, feed, FIXED)
    if not np.array_equal(ok, np.isfinite(actual)) or not np.allclose(
        (gains[0] * h + u @ np.array(gains[1:]))[ok], actual[ok], rtol=1e-9, atol=1e-9
    ):
        raise ArithmeticError("Nonlinear response")
    y = verifying(q[site], w)
    totals = {}
    for k in spans:
        stop = GROUPS[k][1]
        if len(y) < stop:
            continue
        obs = y[:stop]
        ok = np.isfinite(obs)
        rows = np.column_stack([h[:stop], -obs, u[:stop]])[ok]
        if not np.isfinite(rows).all():
            raise ValueError("Uncovered issue")
        matrix = rows.T @ rows
        n = len(rows)
        base, trial = paired(matrix, np.ones((1, len(matrix))))
        if ref[k]["direct"]["n"] != n:
            raise ValueError("Unmatched observations")
        if n:
            for metric, val in (("hold", base), ("direct", trial)):
                if not np.isclose(
                    ref[k][metric]["rmse"],
                    np.sqrt(max(0, val[0]) / n),
                    rtol=1e-7,
                    atol=2e-6,
                ):
                    raise ArithmeticError("Changed original score")
        totals[k] = (matrix, n)
    return totals


def aggregate(records):
    values = {}
    for k, counts in records.items():
        matrix = sum(q for q, n in counts)
        n = sum(n for _, n in counts)
        hold, trial = paired(matrix, np.ones((1, len(matrix))))
        values[k] = {
            "targets": n,
            "origins": sum(count > 0 for _, count in counts),
            "hold": np.sqrt(hold[0] / n),
            "trial": np.sqrt(trial[0] / n),
            "gain_ss": hold[0] - trial[0],
            "continuous": stress(matrix, n, False),
            "drift": stress(matrix, n, True),
            "scatter": matrix.tolist(),
        }
    return values


def study(path):
    primary = json.loads(
        (ROOT / "budget216_feasibility_20261230/results.json").read_bytes()
    )["rows"]
    days = json.loads((ROOT / "budget216_days_20261230/results.json").read_bytes())[
        "days"
    ]
    net = receipt()
    rows = {k: {} for k in SITES}
    with closing(connect(Path(path))) as db:
        for d, t in issues().items():
            x = frame(load_window(db, d, receipt=net), t, STEP)
            for name in SITES:
                for i in range(14):
                    q = {k: v[96 * i :] for k, v in x.items()}
                    if i:
                        ref = days[name]["1"][d][str(i)]["metrics"]
                        keys = ("first", "week1")
                        label = "moving"
                    else:
                        old = primary[name]["1"][d]["metrics"]
                        keys = ("first", "full")
                        ref = {
                            k: {method: item[k] for method, item in old.items()}
                            for k in keys
                        }
                        label = "original"
                    result = matrix_for(q, name, net, t + 86400 * i, ref, keys)
                    for k, v in result.items():
                        rows[name].setdefault(label + "_" + k, []).append(v)
    return {
        k: {
            "columns": [
                "receiver_hold",
                "minus_receiver_target",
                *net["network"]["routes"][k]["dist_m"],
            ],
            "scores": aggregate(v),
        }
        for k, v in rows.items()
    }


if __name__ == "__main__":
    obj = study(sys.argv[1])
    save(obj, sys.argv[2])
    for k, site in obj.items():
        for a, z in site["scores"].items():
            print(k, a, z["targets"], *[z[m] for m in ("continuous", "drift")])
