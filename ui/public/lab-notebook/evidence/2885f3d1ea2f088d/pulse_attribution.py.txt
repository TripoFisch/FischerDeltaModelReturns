"""Retrospective, signed branch accounting for first-day forecast differences."""

from __future__ import annotations

import json
import sys
from contextlib import closing
from pathlib import Path

import numpy as np
from actual_hold import ORIGIN, SITES, STEP, sources, verifying
from calibration_box import decomposition
from ledger_cases import receipt
from receipts import save
from source_case import connect, epoch, frame, issues, load_window

ROOT = Path(__file__).resolve().parents[1]


def six_hour(x):
    if len(x) != 96:
        raise ValueError("Only full days")
    return [
        np.nanmean(y) if np.isfinite(y).sum() >= 18 else None for y in x.reshape(4, 24)
    ]


def decompose(y, h, x):
    use = np.isfinite(y)
    if not use.any():
        return {"n": 0}
    obs = y[use]
    hold = h[use]
    u = x[use]
    raw = hold - obs
    trial = raw + u.sum(axis=1)
    effect = -u.T @ (raw + trial)
    gain = raw @ raw - trial @ trial
    if not np.isclose(effect.sum(), gain, rtol=1e-10, atol=1e-6):
        raise ArithmeticError("Contribution mismatch")
    net = u.sum(axis=1).mean()
    actual = -raw.mean()
    return {
        "n": int(use.sum()),
        "held": hold.mean(),
        "observed_change": actual,
        "predicted_change": net,
        "branch_change": u.mean(axis=0).tolist(),
        "branch_gain_ss": effect.tolist(),
        "total_gain_ss": gain,
        "held_rmse": np.sqrt(np.mean(raw**2)),
        "trial_rmse": np.sqrt(np.mean(trial**2)),
        "held_mae": np.mean(abs(raw)),
        "trial_mae": np.mean(abs(trial)),
        "opposite": bool(net * actual < 0),
        "larger": bool(abs(net) > abs(actual)),
    }


def totals(rows):
    valid = {k: v for k, v in rows.items() if v["n"]}
    deltas = {k: v["trial_rmse"] - v["held_rmse"] for k, v in valid.items()}
    result = {"worst": max(deltas, key=deltas.get), "best": min(deltas, key=deltas.get)}
    for group, sign in (("wins", 1), ("losses", -1), ("all", 0)):
        x = [v for v in valid.values() if sign == 0 or sign * v["total_gain_ss"] > 0]
        result[group] = {
            "n": len(x),
            "opposite": sum(z["opposite"] for z in x),
            "larger": sum(z["larger"] for z in x),
            "net_ss": sum(z["total_gain_ss"] for z in x),
            "branch_gain_ss": np.sum([z["branch_gain_ss"] for z in x], axis=0).tolist(),
        }
    return result


def study(path):
    original = json.loads(
        (ROOT / "budget216_feasibility_20261230/results.json").read_bytes()
    )["rows"]
    moving = json.loads((ROOT / "budget216_days_20261230/results.json").read_bytes())[
        "days"
    ]
    net = receipt()
    feeds = sources()
    record = {k: {"original": {}, "shifted": {}} for k in SITES}
    with closing(connect(Path(path))) as db:
        for day, t in issues().items():
            full = frame(load_window(db, day, receipt=net), t, STEP)
            for i in range(14):
                time = t + 86400 * i
                q = {s: v[96 * i :] for s, v in full.items()}
                for name, site in SITES.items():
                    r = net["network"]["routes"][name]
                    history = {
                        k: q[k][: ORIGIN - 3].copy() for k in (site, *r["dist_m"])
                    }
                    h, x, w = decomposition(name, r, time, history, feeds[site])
                    y = verifying(q[site], w)[:96]
                    row = decompose(y, h[:96], x[:96])
                    if i:
                        prev = moving[name]["1"][day][str(i)]["metrics"]["first"]
                    else:
                        prev = {
                            k: v["first"]
                            for k, v in original[name]["1"][day]["metrics"].items()
                        }
                    if row["n"] != prev["direct"]["n"]:
                        raise ValueError("Changed target support")
                    if row["n"]:
                        for key, k in (("held", "hold"), ("trial", "direct")):
                            if not np.isclose(
                                row[key + "_rmse"],
                                prev[k]["rmse"],
                                rtol=1e-8,
                                atol=1e-8,
                            ):
                                raise ValueError("Changed score")
                    row.update(
                        utc=epoch(time),
                        before={k: six_hour(history[k][-96:]) for k in r["dist_m"]},
                        after={
                            k: six_hour(q[k][ORIGIN + 1 : ORIGIN + 97])
                            for k in r["dist_m"]
                        },
                    )
                    record[name]["shifted" if i else "original"][day + "/" + str(i)] = (
                        row
                    )
    return {
        name: {
            "branches": list(net["network"]["routes"][name]["dist_m"]),
            "rows": rows,
            "groups": {k: totals(v) for k, v in rows.items()},
        }
        for name, rows in record.items()
    }


if __name__ == "__main__":
    obj = study(sys.argv[1])
    save(obj, sys.argv[2])
    for name, x in obj.items():
        s = x["groups"]["shifted"]
        print(name, x["branches"], s)
        print(x["rows"]["shifted"][s["worst"]])
