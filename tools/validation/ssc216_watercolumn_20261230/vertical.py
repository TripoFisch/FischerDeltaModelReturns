"""Conductivity and temperature are independent indicators, never sediment proxies."""

import json
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

import benicia as b
import numpy as np
import replay
import score as field
from tide_wake import predict

PARAMS = {
    "specific_conductance": "uS/cm",
    "water_temperature": "degC",
    "suspended_sediment": "mg/L",
}
GROUPS = ("both", "saline_only", "cool_only", "neither")


def paired(path, start, end, sensor):
    columns = []
    with closing(
        sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    ) as db:
        for depth in b.DEPTHS:
            rows = {}
            for t, v, flag, receipt in db.execute(
                """SELECT o.t,o.value,o.qualifier,o.fetched_at FROM obs o JOIN series s ON s.id=o.series_id
                   WHERE s.site='11455780' AND s.source='usgs' AND s.parameter=? AND s.unit=?
                     AND o.t BETWEEN ? AND ? ORDER BY o.t""",
                (sensor + "_" + depth, PARAMS[sensor], start, end),
            ):
                if t % 900 or v is None or not np.isfinite(v) or v < 0:
                    continue
                if t in rows:
                    raise ValueError("Duplicated date")
                rows[t] = (
                    v,
                    bool((flag or "").strip()),
                    receipt if receipt is not None else end + 1,
                )
            columns.append(rows)
    when = np.array(sorted(columns[0].keys() & columns[1].keys()), dtype=int)
    values = np.array([[r[t][0] for r in columns] for t in when]).reshape(-1, 2)
    fetched = np.array([max(r[t][2] for r in columns) for t in when], dtype=int)
    status = {
        "n": len(when),
        "qualified": int(sum(any(r[t][1] for r in columns) for t in when)),
        "received": int(sum(fetched <= end)),
    }
    return when, values, fetched, status


def classes(ec, temp, offset=0):
    upper_ec = np.roll(ec[:, 0], offset)
    upper_temp = np.roll(temp[:, 0], offset)
    if offset > 0:
        upper_ec[:offset] = np.nan
        upper_temp[:offset] = np.nan
    elif offset < 0:
        upper_ec[offset:] = np.nan
        upper_temp[offset:] = np.nan
    valid = np.isfinite(upper_ec + upper_temp + ec[:, 1] + temp[:, 1])
    saline = 0.95 * ec[:, 1] > 1.05 * upper_ec
    cold = temp[:, 1] < upper_temp - 0.2
    return np.where(valid, 2 * (~saline).astype(int) + (~cold).astype(int), -1)


def sediment(x):
    if not len(x):
        return {"n": 0}
    a, bottom = x.T
    diff = bottom - a
    return {
        "n": len(x),
        "mean": diff.mean(),
        "median": np.median(diff),
        "positive": int(sum(diff > 0)),
        "positive_robust": int(sum(bottom * 0.9 > a * 1.1)),
    }


def observed(ec, temp, ssc, q):
    flags = classes(ec, temp)
    stable = (flags == classes(ec, temp, 1)) & (flags == classes(ec, temp, -1))
    complete = np.isfinite(ssc).all(axis=1) & (flags >= 0)
    out = {"expected": len(flags), "matched": int(sum(complete))}
    for name, sel in (
        ("all", complete),
        ("enter", complete & (q > 0)),
        ("leave", complete & (q < 0)),
    ):
        stats = out[name] = {
            "all": sediment(ssc[sel]),
            "stable": sediment(ssc[sel & stable]),
        }
        for i, scenario in enumerate(GROUPS):
            subset = sel & (flags == i)
            stats[scenario] = {
                "all": sediment(ssc[subset]),
                "stable": sediment(ssc[subset & stable]),
            }
    return out


def score(forecast, target):
    ob = target[:, 1] - target[:, 0]
    pr = forecast[:, 1] - forecast[:, 0]
    delta = pr - ob
    return {
        "mae": np.mean(abs(delta)),
        "rmse": np.sqrt(np.mean(delta**2)),
        "correct": int(sum(np.sign(pr) == np.sign(ob))),
        "n": len(ob),
    }


def history(archive, sensor, issue, clock, q):
    times, x, receipt, support = paired(archive, issue - 7 * b.DAY, issue, sensor)
    output = {}
    details = {"support": support}
    for case, available in (("collected", times), ("received", receipt)):
        valid = available <= issue
        selected = x[valid & (times > issue - b.WINDOW)]
        if not len(selected):
            details[case] = {"refusal": "No prior pair"}
            continue
        try:
            y = predict(int(issue), clock, q, times, available, x)
        except ValueError as exc:
            details[case] = {"refusal": str(exc)}
            continue
        output[case] = {
            "wake": y,
            "last": np.broadcast_to(selected[-1], y.shape),
            "daily": np.broadcast_to(selected.mean(axis=0), y.shape),
        }
    return output, details


def verify(inputs, archive, backfill):
    issue, clock, flow, _ = inputs
    forecast = {s: history(archive, s, issue, clock, flow) for s in PARAMS}
    ticks = clock[(clock > issue) & (clock % 900 == 0)]
    future = np.searchsorted(clock, ticks)
    records = []
    result = {}
    for sensor, (choices, info) in forecast.items():
        t, y, _, counts = paired(backfill, int(issue) + 1, int(clock[-1]), sensor)
        row = result[sensor] = info | {"verification": counts}
        full = np.full((len(ticks), 2), np.nan)
        ids = np.searchsorted(ticks, t)
        np.testing.assert_array_equal(ticks[ids], t)
        full[ids] = y
        records.append(full)
        for case, values in choices.items():
            if not len(t):
                row[case] = {"refusal": "No target pairs"}
                continue
            index = future[ids] - np.searchsorted(clock, issue, side="right")
            scored = {k: score(p[index], y) for k, p in values.items()}
            metrics = all(
                scored["wake"][k] < scored[r][k]
                for k in ("mae", "rmse")
                for r in ("daily", "last")
            )
            row[case] = {
                "scores": scored,
                "passed": bool(
                    metrics and scored["wake"]["correct"] > scored["daily"]["correct"]
                ),
            }
    result["conditions"] = observed(*records, flow[future])
    return result


def bottles():
    selected = list(field.pairs(field.read_samples()[field.BEN]))
    out = {}
    for name, flag in (("warm", True), ("cool", False)):
        values = [
            [u["ssc"], low["ssc"]]
            for u, low in selected
            if u["warm"] == flag
            and abs((u["time"] - low["time"]).total_seconds()) <= 900
        ]
        out[name] = sediment(np.array(values).reshape(-1, 2))
    return out


def run(water, archive, backfill):
    if (
        b.prior.sha(archive) != b.prior.ARCHIVE
        or b.check.sha(backfill) != b.check.SNAPSHOT
    ):
        raise ValueError("Unknown archives")
    records = {
        d: verify(b.load(water, d), archive, backfill if d == "11-19" else archive)
        for d in replay.DATES
    }
    return {"bottles": bottles(), "origins": records}


if __name__ == "__main__":
    result = run(*map(Path, sys.argv[1:4]))
    Path(sys.argv[4]).write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print("Lab", result["bottles"])
    for d, v in result["origins"].items():
        r = v["conditions"]
        print(
            d,
            r["matched"],
            [
                (
                    k,
                    r["all"][k]["all"]["n"],
                    round(float(r["all"][k]["all"].get("mean", -1)), 2),
                )
                for k in GROUPS
            ],
        )
        for key in PARAMS:
            x = v[key]
            print(
                key,
                x["support"],
                x["collected"].get("passed", x["collected"].get("refusal")),
                [
                    round(float(a["rmse"]), 3)
                    for a in x["collected"].get("scores", {}).values()
                ],
            )
