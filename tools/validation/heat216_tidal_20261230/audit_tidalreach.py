"""Verify geometry-locked thermometer locations and aggregate equal launch estimates."""

import math
import sys
from pathlib import Path
from statistics import fmean

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT.parent / "heat216_weather_20261230"))
sys.path.insert(0, str(ROOT.parent / "heat216_residence_20261230"))
from records import PRIOR, finish, load
from thermblocks import contrast
from weather_review import avg

NEW = load(ROOT / "newwater.json")["locations"]
OLD = load(PRIOR / "coolwindow.json")
SHORT = load(PRIOR / "shortweather.json")


def reduced(rows, methods):
    names = []
    for band in next(iter(rows.values())):
        dates = [d for d, v in rows.items() if v[band] is not None]
        if not dates:
            continue
        tmp = {"starts": len(dates), "n": sum(rows[d][band]["n"] for d in dates)}
        for k in ("rmse", "mae", "bias"):
            values = [dict(zip(methods, rows[d][band][k], strict=True)) for d in dates]
            assert all(math.isfinite(v) for y in values for v in y.values())
            tmp[k] = avg(values)
        names.append((band, tmp))
    return dict(names)


def review(rows, methods, trial, previous):
    by_date = {
        d: dict(zip(methods, row["all"]["rmse"], strict=True))
        for d, row in rows.items()
    }
    answer = reduced(rows, methods)
    paired = {
        k: contrast([r[trial] - r[k] for r in by_date.values()])
        for k in ("channel", "hold", *previous)
    }
    wins = sum(v[trial] < min(v["channel"], v["hold"]) for v in by_date.values())
    guards = {
        "joint": wins >= 5,
        "previous": all(paired[k]["mean"] < 0 for k in previous),
        "range": all(
            "central_95" in row and row["central_95"][1] < 0 for row in paired.values()
        ),
        "omissions": len(rows) > 1
        and all(
            fmean(v[trial] - v[k] for dt, v in by_date.items() if dt != d) < 0
            for k in ("channel", "hold")
            for d in by_date
        ),
    }
    for key in ("all", "days_8_14", "changes"):
        guards[key] = key in answer and answer[key]["rmse"][trial] < min(
            answer[key]["rmse"][c] for c in ("channel", "hold")
        )
    return {
        "scores": answer,
        "tests": {
            "paired": paired,
            "wins": wins,
            "gates": guards,
            "pass": all(guards.values()),
        },
    }


def inspect(folder):
    raw = load(folder / "tidalreach.json")
    assert (
        raw["issues"].keys() == OLD["issues"].keys()
        and raw["archive"] == OLD["archive"]
    )
    methods = raw["methods"]
    assert methods == ["channel", "hold", "damped", "daily", "rolling"]
    stamps = {}
    previous = 0
    closure = 0
    for d, data in raw["issues"].items():
        ref = SHORT["issues"][d]["meta"]["modes"]["channel"]
        meta = data["meta"]
        assert (
            meta["water"] == ref["water"]
            and meta["issue"] == ref["issue"]
            and meta["cycle"] == ref["cycle"]
        )
        assert meta["thermal"] == ref["thermal"] and meta["unchanged"] == ref["columns"]
        assert (
            meta["weather"] == ref["driver"]
            and meta["quarters"] == ref["projected_steps"]
        )
        assert 0 <= meta["relative_error"] < 1e-7
        closure = max(closure, meta["relative_error"])
        old = sum(r["all"][0] for r in OLD["issues"][d]["scores"].values())
        assert old == data["previous_readings"]
        previous += old
        assert {
            s for s, r in NEW.items() if r.get("starts", {}).get(d, {}).get("usable")
        } == data["new"].keys()
        for s, v in data["new"].items():
            registered = NEW[s]["starts"][d]
            h = v["history"]
            assert (
                h["channel"] == NEW[s]["channel"]
                and h["n"] == registered["prior"]["valid"]
            )
            assert h["donors"] >= 3 and h["hours"] >= 120 and h["condition"] < 1000
            assert h["last"] == meta["issue"] - registered["age"]
            row = v["scores"]
            assert row["all"]["n"] == registered["later"]["valid"]
            assert (
                sum(row[k]["n"] for k in ("day_one", "days_2_7", "days_8_14"))
                == row["all"]["n"]
            )
            for a in row.values():
                if a:
                    for e, b, m in zip(a["rmse"], a["bias"], a["mae"], strict=True):
                        assert abs(b) <= m + 1e-10 <= e + 2e-10
            stamps.setdefault(s, {})[d] = row
    assert previous == 68376
    return {
        "sites": {
            k: review(rows, methods, "rolling", ("damped", "daily"))
            for k, rows in stamps.items()
        },
        "closure": closure,
        "previous": previous,
    }


if __name__ == "__main__":
    finish("tidalreach", inspect)
