"""Public replay of the join comparison, independent of raw observations."""

from pathlib import Path
from statistics import mean

from audit import scores
from fetch import DAYS, load

BANDS = {
    "first6": (0, 6),
    "rest_day": (6, 24),
    "day1": (0, 24),
    "days2_7": (24, 168),
    "second_week": (168, 336),
    "all": (0, 336),
}


def assess(data, mode):
    day = data["day1"]
    delta = {k: r["current"] - r[mode] for k, r in day["starts"].items()}
    wins = sum(w > 0 for w in delta.values())
    stability = min(mean(w for k, w in delta.items() if k != excepted) for excepted in delta)
    worst = max(
        row[mode] / row["current"] for band in ("all", "day1") for row in data[band]["sites"].values()
    )
    leads = max(item["mean"][mode] / item["mean"]["current"] for item in data.values())
    overall = data["all"]["mean"]
    checks = {
        "starts": set(delta) == set(DAYS),
        "first": mean(delta.values()) > 0,
        "whole": overall[mode] < overall["current"],
        "station": worst <= 1.05,
        "lead": leads <= 1.05,
        "stable": stability > 0,
        "wins": wins >= 4,
    }
    return {
        "passed": all(checks.values()),
        "checks": checks,
        "wins": wins,
        "worst_station_ratio": worst,
        "worst_lead_ratio": leads,
        "min_drop_one": stability,
    }


def describe(cases):
    result = {}
    for width in ("1800", "900"):
        out = result[width] = {}
        for f in ("air_temperature", "wind_speed"):
            data = {b: scores(cases, f, width, b) for b in BANDS}
            for rec in data.values():
                del rec["contrast_points"], rec["contrast_rmse"]
            out[f] = {"lead": data, "gates": {k: assess(data, k) for k in ("raw", "short", "aligned")}}
    return result


def audit(root):
    cases = load(root / "join-scores.json")
    history = load(root / "scores.json")["cases"]
    frozen = load(root / "join-frozen.json")
    initial = load(root / "forecasts.json")["runs"]
    assert set(cases) == set(frozen) == set(DAYS)
    for day, items in cases.items():
        assert frozen[day]["issue"] == initial[day]["issue"]
        for f, r in items.items():
            for width, groups in r["scores"].items():
                for site, original in groups["all"]["sites"].items():
                    rows = {k: v["sites"][site] for k, v in groups.items()}
                    assert original["n"] == sum(rows[k]["n"] for k in ("day1", "days2_7", "second_week"))
                    assert rows["day1"]["n"] == rows["first6"]["n"] + rows["rest_day"]["n"]
                    for name, row in rows.items():
                        if not row["n"]:
                            continue
                        if BANDS[name][0] >= 24:
                            assert row["current"] == row["raw"] == row["short"] == row["aligned"]
                        if f == "air_temperature" and name in ("all", "day1", "days2_7", "second_week"):
                            earlier = history[day][f]["scores"][width][name]["sites"][site]
                            assert row["raw"] == earlier["center"] and row["current"] == earlier["L"]
    d = describe(cases)
    assert d == load(root / "join-summary.json")
    return d


if __name__ == "__main__":
    results = audit(Path(__file__).resolve().parent)
    for width, fields in results.items():
        for field, item in fields.items():
            print(width, field)
            for band in ("first6", "rest_day", "day1", "all"):
                r = item["lead"][band]
                print(band, r["n"], {k: round(v, 4) for k, v in r["mean"].items()})
            print(item["gates"]["raw"])
