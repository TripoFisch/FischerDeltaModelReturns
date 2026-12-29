"""Robust site and clock comparisons, with an explicitly frozen July transfer."""

import sys
from contextlib import chdir
from unittest.mock import patch

import numpy as np

from moorings import (
    CREEK,
    DATES,
    PIERS,
    SOURCE,
    ST,
    digest,
    known,
    lock,
    read,
    save,
    stations,
    thermal_score,
)
from reservoir import ALL, NEW, check, estimates, network, trial
from summer_air import water

TESTS = (*thermal_score.TESTS, "actual")


def shore_window(data, case, stress, pier, hidden):
    return thermal_score.clock(
        data, case, pier, "primary" if stress == "actual" else stress, hidden
    )


def slough_window(series, case, stress, hidden):
    clock = "exact" if stress == "actual" else stress
    data = series.copy()
    if hidden:
        data[case * trial.N :, 2] = np.nan
    window = trial.window(data, case, clock)
    info = window.support
    support = {
        "train": info["train_n"],
        "recent": info["last_day_n"],
        "last_hours": None
        if info["age_seconds"] is None
        else info["age_seconds"] / 3600.0,
        "eligible": info["train_ok"],
        "n_obs": info["test_n"],
        "score": info["test_ok"],
        "day": 96,
    }
    return support, (window.train, window.history, window.query), window.obs


def history(site, data, case, stress, july, hidden):
    if july and site in CREEK:
        return slough_window(data, case, stress, hidden)
    return shore_window(data, case, stress, site in PIERS, hidden)


def audit_summer(train, hist, query, site, source, out):
    # Use the exact prior temperature formulas, including the air interpolation
    # and day-one reference of the older July donor.
    air = trial.air(source, site, "primary")
    mixed = trial.harmonic(train, hist, query)
    extra, _ = stations.donor.alternatives.atmospheric(train, hist, query, air, mixed)
    for key in ("last", "mean", "day", "mixed", "mixed_relax"):
        assert abs(mixed[key] - out[key]).max() < 1.0e-9
    assert abs(extra["fortnight24"] - out["fortnight24"]).max() < 1.0e-9


def one(date, site, case, series, july, stress, air, link, storage):
    support, train, target = history(site, series, case, stress, july, False)
    row = {"support": support}
    if not support["eligible"]:
        return row
    unseen, second, test = history(site, series, case, stress, july, True)
    assert unseen["eligible"] and not np.isfinite(test).any()
    prediction, info = estimates(date, site, train, air, stress, support["day"], link)
    blind, dup = estimates(date, site, second, air, stress, support["day"], link)
    assert info == dup
    maximum = max(abs(uv - blind[key]).max() for key, uv in prediction.items())
    assert maximum == 0
    row["checks"] = {
        "traces": len(prediction),
        "max_change_C": float(maximum),
        "max_imbalance_C": info["max_heat_error_C"],
    }
    if not support["score"]:
        return row
    primary = stress == "primary"
    report, observed, bounds = thermal_score.stats(
        train[0], target, prediction, support["day"], primary
    )
    # Keep complete candidate errors. Repeated controls can be verified against
    # the preceding public reports in the earlier two seasons.
    row["errors"] = report
    if primary:
        if july and site in CREEK:
            audit_summer(*train, site, air, prediction)
        row.update(diagnostics=info, exposure=observed, limits=bounds)
        storage[site + "_thermometer"] = target
        storage[site + "_prediction"] = np.stack([prediction[m] for m in ALL])
        storage[site + "_hours"] = train[2]
    return row


def compare(table, name, base):
    def diff(test):
        if not test:
            return None
        assert test[name]["n"] == test[base]["n"]
        return round(test[name]["rmse"] - test[base]["rmse"], 9)

    scores = table["totals"]
    detail = {}
    for date, issue in table["records"].items():
        for site, tests in issue.items():
            row = tests["primary"]
            if "errors" not in row:
                continue
            errors = row["errors"]
            detail[date + "_" + site] = {
                "delta": diff(errors),
                "week2": diff({m: errors[m]["week2"] for m in (name, base)}),
            }
    sites = next(iter(table["records"].values()))
    by_site = {s: diff(scores[s]) for s in sites}
    season = {year: diff(scores[year]) for year in ("2016", "2017")}
    late = {year: diff(scores[year + "_week2"]) for year in ("2016", "2017")}
    omit = {date: diff(q) for date, q in scores["leave_out"].items()}
    clocks = {k: diff(scores[k]) for k in TESTS}
    tail = {
        k: round(
            scores["primary"][name]["degree"][k] - scores["primary"][base]["degree"][k],
            6,
        )
        for k in ("hot", "cold", "above24")
    }

    def all_negative(x):
        return all(v is not None and v < 0 for v in x.values())

    guards = {
        "primary": clocks["primary"] < 0,
        "per_site": all_negative(by_site),
        "per_year": all_negative(season),
        "week2": all_negative(late),
        "leave_out": all_negative(omit),
        "robust": all_negative(clocks),
        "per_issue": all(r["delta"] <= 0.1 for r in detail.values()),
        "late_guard": all(r["week2"] <= 0.1 for r in detail.values()),
        "exposure": max(tail.values()) <= 0,
    }
    return {
        "name": name,
        "base": base,
        "issues": detail,
        "wins": sum(v["delta"] < 0 for v in detail.values()),
        "site": by_site,
        "season": season,
        "week2": late,
        "omit": omit,
        "stress": clocks,
        "exposure": tail,
        "checks": guards,
        "passed": all(guards.values()),
    }


def overview(records, sites):
    with patch.multiple(thermal_score, ALL=ALL, TESTS=TESTS):
        return thermal_score.overview(records, sites)


def area(group, july, net):
    sites = CREEK if group == "creek" else PIERS
    if july:
        source = read("weather")["cases"]
    else:
        source = known("forcing")["cases"]
        previous = known("development" if group == "creek" else "transfer")["results"]
    records = {}
    packed = {}
    for year in (2016, 2017):
        if not july:
            with chdir(SOURCE):
                fields = stations.temperatures(year, group)
            dates = stations.DATES_BY_YEAR[year]
        else:
            if group == "creek":
                fields = water(year)
            else:
                from july_piers import frame

                fields = frame(year, True)[0]
            dates = [d for d in DATES if d.startswith(str(year))]
        for j, date in enumerate(dates, 1):
            storage = {"labels": np.array(ALL)}
            run = records[date] = {}
            for site in sites:
                run[site] = {
                    key: one(
                        date,
                        site,
                        j,
                        fields[site],
                        july,
                        key,
                        source[date],
                        net[site],
                        storage,
                    )
                    for key in TESTS
                }
                if not july:
                    control = previous[date][site]["primary"]["errors"]
                    assert all(
                        report == run[site]["primary"]["errors"][k]
                        for k, report in control.items()
                    )
            path = ST / "lab" / (group + "-" + date + ".npz")
            with path.open("xb") as out:
                np.savez_compressed(out, **storage)
            packed[date] = {
                "file": path.name,
                "sha256": digest(path),
                "bytes": path.stat().st_size,
            }
            print(
                group,
                date,
                [r["primary"]["support"]["n_obs"] for r in run.values()],
                flush=True,
            )
    result = {"records": records, "totals": overview(records, sites), "archive": packed}
    primary = result["totals"]["primary"]
    if not primary:
        return result
    pairs = [("slow", "short"), ("slow", "fortnight24"), *[(k, "slow") for k in NEW]]
    result["comparisons"] = {a + "-" + b: compare(result, a, b) for a, b in pairs}
    print(
        group,
        {
            k: (v["n"], v["rmse"])
            for k, v in primary.items()
            if k in ("last", "short", "mixed_relax", "fortnight24", "slow", *NEW)
        },
        flush=True,
    )
    return result


def main(stage):
    assert stage in ("baseline", "warm", "independent")
    if stage != "baseline":
        assert read("baseline")["freeze"] == lock("core")
    if stage == "independent":
        assert read("warm")["freeze"] == lock("core")
    net = network()
    payload = {
        "identity": lock(stage),
        "freeze": lock("core"),
        "response": check(),
        "network": net,
        "families": {},
    }
    groups = {
        "baseline": ["creek", "piers"],
        "warm": ["creek"],
        "independent": ["piers"],
    }[stage]
    for group in groups:
        payload["families"][group] = area(group, stage != "baseline", net)
    save(stage, payload)


if __name__ == "__main__":
    main(sys.argv[1])
