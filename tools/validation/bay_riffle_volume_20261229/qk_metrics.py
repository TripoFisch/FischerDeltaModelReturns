"""Station comparisons for the matched meteorological and calendar groups."""

import numpy as np
from rr_metrics import alerts, groups, scores
from source_hours import DAY, stamp

from qk_source import RS, RX, read

UNITS = ("all", "day14", "day1")


def compare(y, x, z, p):
    idx = groups(96)["full"]
    day = stamp(f"{y}-09-01")
    mask = (x["start"] <= day) & (x["start"] + 14 * DAY > day)
    assert mask.sum() == 14
    out = {}
    splits = {
        "full": idx,
        "spaced": idx[::14],
        "clean": idx,
        "cross": idx[mask],
        "without": idx[~mask],
    }
    for k, j in splits.items():
        g = scores(z, p, j, k == "clean")
        first = {
            "dates": z["dates"][:, :1],
            "daily": z["daily"][:, :1],
            "clean": z["clean"][:, :1],
        }
        one = scores(first, {key: v[:, :1] for key, v in p.items()}, j, k == "clean")[
            "all"
        ]
        out[k] = {part: g[part] for part in ("all", "day14")} | {"day1": one}
    return out


def align(y, nominal):
    if y <= 2022:
        old = read(f"points-{y}", RS)["station"]["full"]["FRA25"]
        key = "three"
    else:
        old = (
            read("choice", RX)["scores"]
            if y == 2023
            else read(f"river-{y}", RX)["scores"]["full"]
        )
        key = "bounded_early_3"
    for lead in ("all", "day14"):
        assert nominal[lead]["n"] == old[lead]["n"]
        for name, source in (("now", key), ("mean", "mean")):
            a = nominal[lead]["scores"][name]["rmse"]
            b = old[lead]["scores"][source]["rmse"]
            np.testing.assert_allclose(a, b, rtol=0, atol=1e-10)


def screen(x, z, p):
    cycle = x["cycle"]
    shape = np.where(
        np.isfinite(cycle).all(1, keepdims=True),
        cycle - cycle.mean(1, keepdims=True),
        0.0,
    )
    hourly = {
        k: v[:, :, None] + (shape[:, None] if k != "last" else 0.0)
        for k, v in p.items()
    }
    hourly["last"] = np.broadcast_to(hourly["last"], hourly["mean"].shape)
    return {
        tag: alerts(z, hourly, np.arange(len(cycle)), temperature)
        for tag, temperature in (("raw", 0.0), ("cold", -0.3), ("hot", 0.3))
    }


def gates(y, main, s, a, clocks):
    row = {"coverage": s["volume"]["valid"] >= 0.8 * 96}
    for label, r in main.items():
        if label in ("cross", "without"):
            continue
        for lead in UNITS:
            stats = r[lead]["scores"]
            for control in ("mean", "now"):
                trial = stats["volume"]["rmse"]
                comp = stats[control]["rmse"]
                row[label + "_" + lead + "_" + control] = (
                    trial < comp
                    if label == "full" and y in (2024, 2026)
                    else trial <= comp + 0.05
                )
    for key, values in clocks.items():
        for lead in UNITS:
            stats = values["full"][lead]["scores"]
            row[key + "_" + lead] = (
                stats["volume"]["rmse"] <= stats["now"]["rmse"] + 0.05
            )
    for control in ("mean", "now"):
        r = a["raw"]["scores"]
        for label in ("miss", "false"):
            row[control + "_" + label] = (
                r["volume"]["hours"][label] <= r[control]["hours"][label]
            )
    return {"all": all(row.values()), "tests": row}
