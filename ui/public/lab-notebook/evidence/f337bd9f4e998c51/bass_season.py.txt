"""Score the seasonal component on later interview outcomes without exposing individual trips."""
from collections import Counter
import json
from math import ceil, fsum
from statistics import fmean
import tomllib

from interviews import HERE, PERIODS, check, save

MONTHS = range(1, 13)
TRAIN = range(2014, 2020)
EVAL = range(2021, 2026)
GROUPS = {"spring": (4, 5), "fall": (10, 11), "other": (1, 2, 3, 6, 7, 8, 9, 12)}
METHODS = ("flat", "season", "monthly")


def calendar():
    file = HERE.parents[2] / "regions/ny-harbor/fishing.toml"
    conf = tomllib.loads(file.read_text("utf-8"))["hudson_striped_bass"]
    assert conf["migration_months"] == [4, 5, 10, 11]
    return dict(enumerate(conf["monthly_season"], 1))


def grouped(years, selected, months=MONTHS):
    return [(y, m, row) for y in selected for m in months
            if (row := years[str(y)]["months"].get(str(m))) is not None]


def pool(rows):
    out = Counter()
    for _, __, r in rows:
        out.update(r)
    return out


def fit(rows, weights):
    """Match the mean earlier encounter frequency without using any later outcome."""
    assert all(y in TRAIN for y, _, __ in rows)
    assert all(0 < weights[m] <= 1 for m in MONTHS)
    total = pool(rows)
    base = total["positive"] / total["trips"]
    lo, hi = 0.0, 1 / min(weights.values())
    for _ in range(64):
        mid = (lo + hi) / 2
        mass = fsum(min(1, weights[m] * mid) * r["trips"] for _, m, r in rows)
        if mass < total["positive"]:
            lo = mid
        else:
            hi = mid
    rates = {}
    for m in MONTHS:
        past = pool([r for r in rows if r[1] == m])
        rates[m] = dict(trips=past["trips"], positive=past["positive"], weight=weights[m], flat=base,
                        season=min(1.0, weights[m] * hi),
                        monthly=(past["positive"] + 40 * base) / (past["trips"] + 40))
    return rates


def brier(n, positive, p):
    assert 0 <= positive <= n and n > 0 and 0 <= p <= 1
    return (positive * (1 - p) ** 2 + (n - positive) * p ** 2) / n


def score(rows, model):
    total = pool(rows)
    n, pos = total["trips"], total["positive"]
    result = dict(total=dict(total), months=len(rows))
    if n == 0:
        return result
    result.update(rate=pos / n, mean_hours=total["hours"] / n)
    for name in METHODS:
        loss, errors, count = [], [], []
        for _, m, r in rows:
            p = model[m][name]
            hits, trips = r["positive"], r["trips"]
            loss.append((trips, brier(trips, hits, p)))
            errors.append(p - hits / trips)
            count.append(p * trips)
        errors.sort()
        expected = fsum(count)
        result[name] = dict(brier=fsum(k * b for k, b in loss) / n,
                            equal_month=fmean(b for _, b in loss), expected=expected,
                            mean_error=(expected - pos) / n,
                            rate_p10=errors[ceil(0.10 * len(errors)) - 1],
                            rate_p90=errors[ceil(0.90 * len(errors)) - 1])
    return result


def decision(result, method, controls):
    failures = []
    g = result["score"]
    if abs(g[method]["mean_error"]) > 0.05:
        failures.append("calibration")
    for group in GROUPS:
        for part in ("early", "later"):
            counts = result["groups"][group][part]["total"]
            if counts.get("trips", 0) < 20 or counts.get("days", 0) < 10:
                failures.append(f"{group} {part} coverage")
    for other in controls:
        if g[method]["brier"] > 0.95 * g[other]["brier"] or g[other]["brier"] == 0:
            failures.append("pooled vs " + other)
        if g[method]["equal_month"] >= g[other]["equal_month"]:
            failures.append("equal month vs " + other)
        if sum(y[method]["brier"] < y[other]["brier"] for y in result["years"].values()) < 3:
            failures.append("replication vs " + other)
        for year, reduced in result["without"].items():
            if reduced[method]["brier"] >= reduced[other]["brier"]:
                failures.append(f"without {year} vs {other}")
        for label, group in result["groups"].items():
            t = group["later"]
            if t["months"] and t[method]["brier"] > 1.05 * t[other]["brier"]:
                failures.append(f"{label} vs {other}")
    return dict(passed=not failures, failures=failures)


def rounded(data):
    if isinstance(data, dict):
        return {str(k): rounded(v) for k, v in data.items()}
    if isinstance(data, float):
        return round(data, 9)
    return data


def calculate():
    years = json.loads((HERE / "boat-monthly.json").read_bytes())["years"]
    support = check(years, True)
    for key in ("development", "later"):
        assert support[key]["qualified"]
    assert PERIODS["development"] == (min(TRAIN), max(TRAIN))
    assert PERIODS["later"] == (min(EVAL), max(EVAL))
    train, later = grouped(years, TRAIN), grouped(years, EVAL)
    fitted = fit(train, calendar())
    result = dict(
        fit=fitted, score=score(later, fitted),
        groups={name: dict(early=score(grouped(years, TRAIN, months), fitted),
                           later=score(grouped(years, EVAL, months), fitted))
                for name, months in GROUPS.items()},
        years={year: score(grouped(years, [year]), fitted) for year in EVAL},
        without={year: score([row for row in later if row[0] != year], fitted) for year in EVAL},
        months={m: score(grouped(years, EVAL, [m]), fitted) for m in MONTHS},
    )
    result["decision"] = dict(season=decision(result, "season", ["flat"]),
                              monthly=decision(result, "monthly", ["flat", "season"]))
    return rounded(result)


if __name__ == "__main__":
    data = calculate()
    save("season.json", data)
    print(data["decision"])
    print(data["score"])
    for name, group in data["groups"].items():
        for label, result in group.items():
            print(name, label, [result["total"][k] for k in ("trips", "days", "positive", "hours")],
                  [round(result[m]["expected"], 2) for m in METHODS])
    print("Missing training", [k for k, v in data["fit"].items() if not v["trips"]])
    for year, y in data["years"].items():
        print(year, [round(y[m]["brier"], 4) for m in METHODS])
