"""Frozen 2023–24 transfer using archived operational GEFS fields at each pier."""

import sys
from datetime import datetime, timedelta
from unittest.mock import patch

import numpy as np

from june_water import thermometers
from pier_sources_fixed import (
    PIERS,
    ST,
    YEARS,
    check,
    digest,
    donor,
    energy,
    identity,
    label,
    save,
    start,
    target,
)

TESTS = (*donor.TESTS, "pchip", "harmonic", "solar_before", "solar_after", "delayed")
CLOCK = donor.prior.thermal_score
CONTROLS = donor.controls
ALL = (*CONTROLS, *energy.NEW)


def calendar(cases, key):
    variant = key if key in ("pchip", "harmonic") else "linear"
    first = 1 if key == "six_hours" else 0
    products = {}
    for date, values in cases.items():
        hours = values["lead_hours"][first:]
        assert hours[-1] == 336 and max(np.diff(hours)) == 3
        traces = {s: v[first:] for s, v in values["curves"][variant].items()}
        products[date] = {"supported": True, "lead_hours": hours, "series": traces}
    return products


def forecast(year, site, history, key, day, air):
    date = label(target(year))
    previous = label(start(year))
    assert {date, previous}.issubset(air)
    assert target(year) - start(year) == timedelta(days=14)

    def lookup(d):
        assert d == date
        return previous

    base = energy.heat.light
    delta = {"solar_before": -1, "solar_after": 1}.get(key, 0)

    def light(d, latitude):
        return base(
            label(datetime.strptime(d, "%Y%m%d%H") + timedelta(days=delta)), latitude
        )

    with (
        patch.object(energy, "CALENDAR", air),
        patch.object(energy, "previous", lookup),
        patch.object(energy.heat, "light", light),
    ):
        values, details = energy.forecast(date, site, history, key, day)
    assert set(values) == set(ALL) and details["prior"] == previous
    return values, details


def series(data, key, blind):
    data = data.copy()
    if key == "delayed":
        data[14 * 240 - 30 : 14 * 240, 0] = np.nan
    return CLOCK.clock(data, 1, True, key, blind)


def test(year, site, data, key, cases, store):
    info, history, y = series(data, key, False)
    row = {"support": info}
    if not info["eligible"]:
        return row
    q, hidden, no_target = series(data, key, True)
    assert q["eligible"] and not np.isfinite(no_target).any()
    air = calendar(cases, key)
    v, details = forecast(year, site, history, key, info["day"], air)
    u, second = forecast(year, site, hidden, key, info["day"], air)
    assert details == second
    assert all(np.array_equal(v[k], u[k]) for k in ALL)
    maximum = max(abs(z["max_error_C"]) for z in details["budget"].values())
    assert maximum < 1.0e-8
    row["checks"] = {"max_energy_C": maximum, "hidden_change_C": 0.0}
    if not info["score"]:
        return row
    primary = key == "primary"
    scores, exposure, bounds = CLOCK.stats(history[0], y, v, info["day"], primary)
    if primary:
        row.update(
            errors=scores, analysis=details, exposure=exposure, thresholds=bounds
        )
        store[site + "_temperatures"] = y
        store[site + "_hours"] = history[2]
        store[site + "_series"] = np.stack([v[k] for k in ALL])
    else:
        row.update(
            errors={
                k: {j: s[j] for j in ("sse", "n", "rmse")} for k, s in scores.items()
            }
        )
    return row


def run(synthetic):
    issued = check("issued")
    inputs = issued["cases"]
    assert len(inputs) == 4
    energy.checks()
    if synthetic:
        sources = [
            (
                year,
                site,
                np.column_stack(
                    [13.0 + np.sin(np.arange(28 * 240) / 35.0), np.ones(28 * 240)]
                ),
            )
            for year in YEARS
            for site in PIERS
        ]
    else:
        identity("transfer")
        sources = thermometers()
    results = {}
    bundles = {}
    for year, site, data in sources:
        group = str(year) + "_" + site
        assert group not in results
        arrays = {"labels": np.array(ALL)}
        reports = results[group] = {
            k: test(year, site, data, k, inputs, arrays) for k in TESTS
        }
        assert not reports["delayed"]["support"]["eligible"]
        available = [k for k, v in reports.items() if "errors" in v]
        print(
            group,
            len(available),
            "clocks",
            reports["primary"]["support"]["n_obs"],
            flush=True,
        )
        if synthetic:
            assert len(available) >= len(TESTS) - 2
            continue
        file = ST / "lab" / (group + ".npz")
        with file.open("xb") as f:
            np.savez_compressed(f, **arrays)
        bundles[group] = {
            "name": file.name,
            "sha256": digest(file),
            "bytes": file.stat().st_size,
        }
    if not synthetic:
        assert len(results) == 4
        save(
            "transfer",
            {
                "results": results,
                "private": bundles,
                "methods": ALL,
                "weather": issued["identity"],
            },
        )


if __name__ == "__main__":
    assert sys.argv[1:] in (["--test"], ["--measure"])
    run(sys.argv[1] == "--test")
