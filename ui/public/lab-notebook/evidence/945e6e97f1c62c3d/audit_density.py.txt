"""Verify disjoint paired temperature and conductivity diagnostics. No salt forecasts."""

import hashlib
import json
import math
from collections import Counter
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
THERMAL = ("base", "pair", "hold", "common")


def error(rows, name):
    return math.sqrt(mean((r["predicted"][name] - r["reference"]) ** 2 for r in rows))


def subset(rows):
    if not rows:
        return {"blocks": 0, "supports": False}
    dates = sorted({v["date"] for v in rows})
    stations = Counter(v["station"] for v in rows)
    events = {k: [x for x in rows if x["date"] == k] for k in dates}
    eligible = sum(n >= 10 for n in stations.values())
    coverage = sum(len({z["station"] for z in part}) >= 2 for part in events.values())
    largest = max(stations, key=stations.get)
    others = [v for v in rows if v["station"] != largest]
    by_start = {k: {m: error(v, m) for m in THERMAL} for k, v in events.items()}
    rmse = {m: error(rows, m) for m in THERMAL}
    gains = sum(v["pair"] < min(v["common"], v["hold"]) for v in by_start.values())
    rich = len(rows) >= 30 and eligible >= 2 and len(dates) >= 5
    return {
        "blocks": len(rows),
        "dates": len(dates),
        "sites": dict(stations),
        "largest": largest,
        "two_sites_per_date": coverage,
        "supports": rich,
        "error": rmse,
        "wins": gains,
        "by_start": by_start,
        "passes": rich
        and gains >= 5
        and rmse["pair"] < min(rmse["common"], rmse["hold"]),
        "omitting_largest": {m: error(others, m) for m in THERMAL} if others else None,
        "absolute_thermal": mean(abs(r["thermal"]) for r in rows),
        "relative_thermal": mean(
            abs(r["thermal"]) / r["predicted"]["common"] for r in rows
        ),
        "over_tenth": sum(
            abs(r["thermal"]) > 0.1 * r["predicted"]["common"] for r in rows
        ),
        "still_over_tenth": sum(
            min(abs(v) for v in r["shift"]) > 0.1 * r["predicted"]["common"]
            and math.prod(r["shift"]) > 0
            for r in rows
        ),
        "reversals": sum(r["reverse"] for r in rows),
        "positive": sum(r["thermal"] > 0 for r in rows),
        "uncertain_sign": sum(math.prod(r["shift"]) <= 0 for r in rows),
    }


def results(study, case):
    original = json.loads(
        (HERE.parent / "delta_heat_branches_20261230/levels.json").read_bytes()
    )
    assert (
        case["registry"]
        == hashlib.sha256(
            (HERE.parents[2] / "regions/sf-bay-delta/dsm2.toml").read_bytes()
        ).hexdigest()
    )
    assert (
        case["archive"]
        == "5fe13ba5f3590d169d702021c0195232bdf259c5934d1cb12b9cd2489c0c11da"
    )
    index = {(r["date"], r["station"]): r for r in case["coverage"]}
    assert len(index) == 42 and sum(v["eligible"] for v in index.values()) == 39
    size = 25 if study == "hourly" else 100
    for (date, s), row in index.items():
        assert s in case["channels"]
        r = original["issues"][date]
        assert row["eligible"] == (s in r["metrics"]["all"])
        assert row["full_blocks"] * size + row["tail"] == int(
            r["meta"]["supported_h"] * size / 25
        )
    seen = set()
    for v in case["rows"]:
        group = index[v["date"], v["station"]]
        assert group["eligible"] and 0 <= v["block"] < group["full_blocks"]
        key = (v["date"], v["station"], v["block"], v["fraction"])
        assert key not in seen
        seen.add(key)
        assert v["fraction"] in (10, 5) and 0.8 * size <= v["pairs"] <= size
        assert v["salinity_difference"] >= 0.5
        assert math.isclose(v["reference"] - v["predicted"]["common"], v["thermal"])
        assert v["predicted"]["common"] > 0.0
    summary = {
        "blocks": sum(x["blocks"] for x in index.values()),
        "pairs": sum(x["paired"] for x in index.values()),
        "sites": {
            s: sum(x["paired"] for x in index.values() if x["station"] == s)
            for s in case["channels"]
        },
    }
    passed = True
    for d in (10, 5):
        for qualified in (True, False):
            rows = [
                v
                for v in case["rows"]
                if v["fraction"] == d and (v["actual"] or not qualified)
            ]
            item = subset(rows)
            summary[str(d) + ("-limited" if qualified else "-all")] = item
            passed = (
                passed
                and item["passes"]
                and (study != "hourly" or item["two_sites_per_date"] >= 5)
                if rows
                else False
            )
    summary["passes"] = passed
    return summary


if __name__ == "__main__":
    for key in ("density", "hourly"):
        doc = json.loads((HERE / (key + ".json")).read_bytes())
        report = results(key, doc)
        assert report == json.loads((HERE / (key + "-checks.json")).read_bytes())
        print(key, report["pairs"], report["blocks"], report["passes"])
