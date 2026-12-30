"""Implicit flood storage and no-fit alternatives over matched imagery."""

import json
import math
import sys
from datetime import date, timedelta
from pathlib import Path

from score import hydro, save
from transfer import compare, ground, observations, summarize

LENGTH = 23400
SLOPE = 0.00011
WIDTH = 2000
MANNING = 0.04
Q = 100.0
DEPTH = (MANNING * Q / (WIDTH * math.sqrt(SLOPE))) ** 0.6
VOLUME = DEPTH * WIDTH * LENGTH


def step(volume, inflow, power, v0, dt):
    """Monotone root of V1 + dt Q(V1) = V0 + dt Qin."""
    hi = volume + dt * inflow
    lo = 0.0
    if power == 1.0:
        value = hi / (1 + dt * Q / v0)
    else:
        available = hi
        for _ in range(54):
            value = (lo + hi) / 2
            if value + dt * Q * (value / v0) ** power > available:
                hi = value
            else:
                lo = value
        value = (lo + hi) / 2
    return value, Q * (value / v0) ** power


def route(index, power, scale, dt):
    assert 3600 % dt == 0
    v0 = VOLUME * scale
    runs = []
    previous = None
    output = {}
    for day, flow in sorted(index.items()):
        q = flow[0]
        if previous is None or day - previous != timedelta(days=1):
            volume = v0 * (q / Q) ** (1 / power)
            runs.append(
                {
                    "start": str(day),
                    "start_m3": volume,
                    "received_m3": 0.0,
                    "returned_m3": 0.0,
                    "max_daily_residual_m3": 0.0,
                    "min_m3": volume,
                }
            )
        previous = day
        record = runs[-1]
        opening = volume
        total = 0.0
        sent = 0.0
        for t in range(dt, 86401, dt):
            before = volume
            volume, out = step(volume, q, power, v0, dt)
            total += (before + volume) / 2 * dt
            sent += out * dt
            assert 0 <= out * dt <= before + q * dt + 1e-6 and volume >= 0
            if t == 11 * 3600:
                eleven = volume
            record["min_m3"] = min(record["min_m3"], volume)
        residual = opening + 86400 * q - sent - volume
        record["max_daily_residual_m3"] = max(
            abs(residual), record["max_daily_residual_m3"]
        )
        record["received_m3"] += 86400 * q
        record["returned_m3"] += sent
        record["end"] = str(day)
        record["end_m3"] = volume
        output[day] = (Q * (total / 86400 / v0) ** power, Q * (eleven / v0) ** power)
    for r in runs:
        r["residual_m3"] = (
            r["start_m3"] + r["received_m3"] - r["returned_m3"] - r["end_m3"]
        )
        assert abs(r["residual_m3"]) < 0.001 and r["max_daily_residual_m3"] < 0.0001
    return output, runs


def fields(source):
    x = {}
    for year in (1998, 2006, 2011):
        index, _ = hydro(source if year == 2011 else source / str(year), year)
        x.update(index)
    result = {day: dict(v) for day, v in x.items()}
    for day in x:
        yesterday = day - timedelta(days=1)
        if yesterday in x:
            result[day]["previous"] = x[yesterday][0]
    budgets = {}
    for name, power in [("linear", 1.0), ("manning", 5 / 3)]:
        for ident, scale in [("short", 1 / 3), ("main", 1.0), ("long", 3.0)]:
            for dt in [3600, 1800]:
                pair, ledger = route(x, power, scale, dt)
                key = name + "_" + ident + ("_half" if dt == 1800 else "")
                budgets[key] = ledger
                for day, (avg, moment) in pair.items():
                    result[day][key] = avg
                    if ident == "main" and dt == 3600:
                        result[day][name + "_11"] = moment
    return result, budgets


def replay(source, target, out):
    images, _ = observations(source, target)
    z, prior, train = ground(source)
    index, budgets = fields(source)
    dates = {}
    for d, row in images.items():
        if row["flow"] is not None:
            row["flow"] = index[date.fromisoformat(d)]
            if row["ok"].mean() >= 0.65:
                dates[d] = row["flow"]
    for d, (w, o, _) in train.items():
        train[d] = (w, o, index[date.fromisoformat(d)])
        dates[d] = train[d][-1]
    assert all("previous" in v for v in dates.values())
    save(
        out,
        "budgets.json",
        {
            "days": len(index),
            "reference_depth_m": DEPTH,
            "reference_volume_m3": VOLUME,
            "reference_days": VOLUME / Q / 86400,
            "receipts": budgets,
            "throughput_m3s": dates,
        },
    )
    rows = {}
    for th in (65, 80):
        estimates = compare(images, (z, prior, train), th / 100)
        primary = json.loads(Path(__file__).with_name("transfer.json").read_bytes())[
            str(th)
        ]
        assert estimates.keys() == primary.keys()
        bydate = {}
        for d, r in estimates.items():
            bydate[d] = {"fractions": r["fractions"]}
            for k, stats in r["groups"].items():
                orig = primary[d]["groups"][k]
                for key, pair in orig["counts"].items():
                    assert stats["counts"][key] == pair
                bydate[d][k] = {
                    key: pair
                    for key, pair in stats["counts"].items()
                    if key.endswith("-history")
                    or key in ("hold", "qmanning_main-bed", "qlinear_main-bed")
                }
        agg = summarize(estimates)
        yr = {}
        for year in ("2006", "2011"):
            y = summarize({d: r for d, r in estimates.items() if d.startswith(year)})
            yr[year] = {
                key: p for key, p in y["all"]["pct"].items() if key.endswith("-history")
            }
        for v in agg.values():
            v["pct"] = {
                key: p
                for key, p in v["pct"].items()
                if key.endswith("-history")
                or key in ("hold", "qmanning_main-bed", "qlinear_main-bed")
            }
        rows[str(th)] = {"dates": bydate, "annual": yr, "aggregate": agg}
    save(out, "storage.json", rows)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    replay(*map(Path, sys.argv[1:]))
