"""Compare an unchanged simulation with original, unconverted optical readings."""

import json
import sys
from collections import Counter
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import patch

import analyze
import numpy as np
import replay
from bottle_bands import panel
from detector import inverse, losses, originals
from river_events import SPECS, observations
from score import fixed_rules


def calibration(train, measured, site, rule, issue, delay):
    cutoff = (
        datetime.fromtimestamp(issue, UTC) - timedelta(days=delay, hours=8)
    ).date()
    rows = [
        t
        for t in train
        if t.site == site and t.day < cutoff and t.analyzed and t.analyzed < cutoff
    ]
    if len(rows) < 10:
        return {"n": len(rows), "factor": 1.0}
    c = np.array([t.y for t in rows])
    y = np.array([measured[t.site, t.day] for t in rows])
    ratios = y / inverse(rule, c)
    return {"n": len(c), "factor": np.median(ratios), "minmax": (c.min(), c.max())}


def scores(z, y, h):
    if not len(z):
        return {"n": 0, "winner": "missing"}
    if not np.isfinite(z + y).all() or min(y.min(), z.min()) < 0:
        raise ValueError("Invalid data")
    model = losses(z - y)
    if h is None:
        return {"n": len(y), "model": model, "winner": "unpaired"}
    ref = losses(h - y)
    a, b = (model[k] - ref[k] for k in ("mae", "rmse"))
    state = "channel" if max(a, b) < 0 else "hold" if min(a, b) > 0 else "split"
    return {"n": len(y), "model": model, "hold": ref, "winner": state}


def audience(z, raw, proxy, site, issue, parts, observed):
    train, held = parts
    t = raw[:100]
    available = np.flatnonzero(np.isfinite(t))
    h = t[available[-1]] if len(available) else None
    rule = fixed_rules()[site]
    y = raw[100:]
    usable = np.isfinite(y)
    if not np.array_equal(np.isfinite(raw), np.isfinite(proxy)):
        raise ValueError("Changed supports")
    active = np.isfinite(raw)
    if not active.any():
        return {
            "n": 0,
            "unit": SPECS[site]["parameter"].split("_")[-1].upper(),
            "valid_history": 0,
            "optical_zeros": 0,
        }
    np.testing.assert_allclose(
        inverse(rule, proxy[active]), raw[active], atol=1.0e-11, rtol=1.0e-11
    )
    out = {
        "n": int(usable.sum()),
        "unit": SPECS[site]["parameter"].split("_")[-1].upper(),
        "valid_history": len(available),
        "optical_zeros": int((y == 0).sum()),
    }
    if not usable.any():
        return out
    mass_hold = proxy[available[-1]] if len(available) else None
    baseline = scores(z[usable], proxy[100:][usable], mass_hold)
    out["mass_mg_L"] = baseline
    c = calibration(train + held, observed, site, rule, issue, 90)
    options = {
        "ordinary": {**c, "factor": 1.0},
        "prior90": c,
        "prior180": calibration(train + held, observed, site, rule, issue, 180),
        "first_half": calibration(train, observed, site, rule, issue, 90),
    }
    predicted = inverse(rule, z)
    remove = usable.copy()
    remove[np.nanargmax(y)] = False
    first = np.arange(len(y)) < 672
    out["options"] = {}
    winners = set()
    for key, info in options.items():
        a = info["factor"] * predicted
        board = {}
        for tag, mask in (
            ("all", usable),
            ("week1", usable & first),
            ("week2", usable & ~first),
            ("omit_one", remove),
        ):
            board[tag] = scores(a[mask], y[mask], h)
            winners.add(board[tag]["winner"])
        if info["n"] >= 10:
            low, high = info["minmax"]
            inside = (z >= low) & (z <= high)
            board["inside"] = scores(a[usable & inside], y[usable & inside], h)
            board["outside"] = scores(a[usable & ~inside], y[usable & ~inside], h)
        out["options"][key] = {"calibration": info, "scores": board}
    stable = (
        h is not None
        and len(winners) == 1
        and winners.issubset({"channel", "hold"})
        and all(w["n"] >= 10 for w in options.values())
    )
    out["stable"] = next(iter(winners)) if stable else "uncertain"
    out["paired"] = h is not None
    return out


def run(obs, folder):
    partition = panel()
    originals_by_day = originals()
    records = {}
    ref = json.loads(replay.REFERENCE.read_bytes())["inputs"]
    with patch.object(analyze, "DATES", replay.DATES):
        data = {(d, s): r for d, s, r in observations(obs)}
    for d in replay.DATES:
        info = json.loads((folder / f"{d}-both.json").read_bytes())
        if (
            info["water"] != ref[d]["water_sha256"]
            or info["source"] != ref[d]["input_sha256"]
            or info["channel_hash"] != ref[d]["sediment"]["channel_sha256"]
            or info["closure"]["relative_error"] > 1.0e-7
        ):
            raise ValueError("Control changed")
        with np.load(folder / f"{d}-both.npz") as bundle:
            if bundle["sites"].tolist() != list(SPECS):
                raise ValueError("Station order")
            for j, s in enumerate(SPECS):
                t, raw, y, *_ = data[d, s]
                np.testing.assert_array_equal(bundle["times"], t[100:])
                z = bundle["ssc"][:, j].astype(float)
                records[d + "-" + s] = audience(
                    z, raw, y, s, ref[d]["issue"], partition, originals_by_day
                )
    future = sum(v["n"] for v in records.values())
    paired = [v for v in records.values() if v.get("paired")]
    used = sum(v["n"] for v in paired)
    if [future, used] != [17745, 17128]:
        raise ValueError("Clock coverage")
    board = {
        k: Counter(v["options"][k]["scores"]["all"]["winner"] for v in paired)
        for k in ("ordinary", "prior90", "prior180", "first_half")
    }
    board["mass"] = Counter(v["mass_mg_L"]["winner"] for v in paired)
    board["stable"] = Counter(v["stable"] for v in paired)
    return {"future": future, "paired": used, "summary": board, "cases": records}


if __name__ == "__main__":
    result = run(*map(Path, sys.argv[1:3]))
    payload = (
        json.dumps(result, indent=2, allow_nan=False, default=lambda x: x.item()) + "\n"
    )
    with Path(sys.argv[3]).open("x") as f:
        f.write(payload)
    print(result["summary"])
    for tag, row in result["cases"].items():
        if not row.get("paired"):
            continue
        op = row["options"]
        base = op["ordinary"]["scores"]
        print(
            tag,
            row["unit"],
            row["mass_mg_L"]["winner"],
            base["all"]["winner"],
            row["stable"],
            base["outside"]["n"],
            row["n"],
            round(float(op["prior90"]["calibration"]["factor"]), 3),
            [
                round(float(x["rmse"]), 3)
                for x in (
                    base["all"]["model"],
                    base["all"]["hold"],
                    op["prior90"]["scores"]["all"]["model"],
                )
            ],
        )
