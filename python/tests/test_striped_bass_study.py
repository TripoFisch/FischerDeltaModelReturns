"""Survey measurements, location limits and seasonal prediction checks. No raw files required."""

from collections import Counter
from datetime import date
from math import log
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "tools/validation/striped_bass_20261227"


@pytest.fixture
def work(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    import bass_samples
    import bass_locations
    import bass_calendar_inputs
    import bass_calendar
    import bass_renewal
    import bass_lengths
    import bass_salt

    return (
        bass_samples,
        bass_locations,
        bass_calendar_inputs,
        bass_calendar,
        bass_renewal,
        bass_lengths,
        bass_salt,
    )


def test_keep_empty_uncertain_and_contradictory_tows_distinct(work):
    f = work[0]
    assert f.choose("", False, False, True) == "empty"
    assert f.choose("", False, True, False) == "uncertain"
    assert f.choose("", True, True, False) == "detected"
    assert f.choose("catch_conflict", True, False, True) == "catch_conflict"
    assert f.choose("outside", False, False, False) == "outside"
    assert f.support([dict(n=200, positive=20)] * 3)
    assert not f.support([dict(n=199, positive=20)] * 3)
    assert not f.support([dict(n=200, positive=19)] * 3)


def test_checked_classification_and_site_influence(work):
    f, locations, *_ = work
    support = f.read(HERE / "inventory.json")["surveys"]
    places = f.read(HERE / "footprint.json")
    assert not locations.near_edge(-121.905, 37.92)
    assert locations.near_edge(-121.90, 38.0)
    assert not locations.near_edge(-121.93, 38.0)
    for survey, item in support.items():
        assert item["samples"] == sum(item["counts"].values())
        for reach, region in item["reaches"].items():
            assert f.support(region["periods"]) == region["eligible"] == (reach == "bay")
            for r, a in zip(region["periods"], places[survey][reach], strict=True):
                assert a["samples"] == r["n"]
                assert a["positive"] == r["positive"]
                assert sum(v["samples"] for v in a["areas"].values()) == a["samples"]
                assert a["positive"] - a["largest_positive_count"] == a["without_leading_station"]["positive"]
                assert a["without_boundary"]["positive"] <= a["positive"]
    assert all(v["broad"] for v in places["Baystudy"]["bay"])
    assert not any(v["broad"] for v in places["DJFMP"]["bay"])
    assert places["DJFMP"]["bay"][2]["without_boundary"]["positive"] == 2


def test_same_station_gear_and_date_only(work):
    _, loc, observations, *_ = work
    t = loc.Tow(date(2004, 1, 1), "station1", "gear", "bay", "area", False, True, False)
    rows = [
        t,
        t._replace(hit=False),
        t._replace(gear="other"),
        t._replace(station="station2"),
        t._replace(day=date(2004, 1, 2)),
    ]
    by_place = observations.sample_days(rows)
    d = t.day.toordinal()
    assert observations.last_at(d + 179, by_place["gear", "station1"]) is None
    assert observations.last_at(d + 180, by_place["gear", "station1"]) == (0.5, 180)
    assert observations.last_at(d + 181, by_place["gear", "station1"]) == (1.0, 180)
    assert observations.last_at(d + 731, by_place["gear", "station1"]) == (1.0, 730)
    assert observations.last_at(d + 732, by_place["gear", "station1"]) is None
    assert observations.last_at(d + 180, by_place["gear", "station2"]) == (1.0, 180)


def test_probability_and_rank_accounting(work):
    cal = work[3]
    assert cal.auc([(0.9, 1, 1), (0.4, 2, 0)]) == 1.0
    assert cal.auc([(0.1, 1, 1), (0.4, 2, 0)]) == 0.0
    assert cal.auc([(0.5, 5, 2)]) == 0.5
    assert cal.auc([(0.6, 5, 0)]) is None
    r = cal.metrics([(2008, "gear", 1, 10, 2, dict(test=0.2))], ["test"])["test"]
    assert r["expected"] == 2
    assert r["brier"] == pytest.approx(0.16)
    assert r["loss"] == pytest.approx(-0.2 * log(0.2) - 0.8 * log(0.8))
    mean, curve, count = cal.rates([(1988, "gear", 1, 100, 2), (1988, "gear", 7, 5, 3)])
    estimate = cal.calibrate(mean, curve, count)
    assert (estimate[0] * 100 + estimate[6] * 5) / 105 == pytest.approx(mean)
    assert all(0 < x < 1 for x in estimate)


def test_future_and_buffer_excluded(work):
    f, _, _, cal, update, *_ = work
    data = f.read(HERE / "calendar-inputs.json")
    frozen = cal.train(data)
    past = data["Baystudy"]["all"]["tows"]
    base = update.renew(past, frozen["Baystudy"], 2006, 1)
    older = update.renew(past, frozen["Baystudy"], 2006, 2)
    gear = next(iter(base))
    past.extend([[2005, gear, 1, 999, 900], [2006, gear, 2, 999, 900], [2024, gear, 3, 999, 900]])
    assert cal.train(data) == frozen
    assert update.renew(past, frozen["Baystudy"], 2006, 1) == base
    past.append([2004, gear, 1, 500, 10])
    assert update.renew(past, frozen["Baystudy"], 2006, 1) != base
    assert update.renew(past, frozen["Baystudy"], 2006, 2) == older


def test_repeat_probabilities_from_aggregate_tables(work):
    f, _, _, cal, update, *_ = work
    data = f.read(HERE / "calendar-inputs.json")
    out = cal.experiment(data)
    cal.verify(out, f.read(HERE / "calendar-results.json"))
    assert not out["advance"]
    revised = update.run(data)
    cal.verify(revised, f.read(HERE / "renewal-results.json"))
    assert not revised["rate_improved"] and not revised["recommend"]
    sources = f.read(HERE / "inventory.json")["surveys"]
    for name, report in sources.items():
        for counts in report["reaches"]["bay"]["periods"][1:]:
            key = f"{name}-{counts['years'][0]}"
            values = out["periods"][key]["all"]
            assert values["n"] == values["total"] == counts["n"]
            assert values["hits"] == counts["positive"]
            assert all(m["n"] <= values["n"] and m["held_brier"] >= 0 for m in values["holding"].values())
            assert sum(m["hits"] for m in values["months"].values()) == values["hits"]
            assert sum(m["n"] for m in values["years"].values()) == values["n"]
            for lag in (1, 2):
                row = revised["cases"][f"{key}-{lag}"]
                assert row["all"]["omitted"] == 0
                assert row["all"]["updated"]["expected"] < values["shared"]["expected"]
                assert bool(row["rate_failed"]) == (name == "Baystudy")


def test_measurement_reconciliation_checks_the_same_ids(work):
    source, *_ = work
    files = work[5]
    wrong = files.agreement({1, 2}, {1}, set(), Counter({2: 2}), Counter({2: 1}))
    assert wrong["integrated"] == wrong["direct"] == 1 and not wrong["same"]
    assert wrong["integrated_only"] == wrong["direct_only"] == 1
    assert not files.agreement({1}, set(), {1}, Counter({1: 2}), Counter())["same"]
    check = source.read(HERE / "length-check.json")
    assert check["passed"] and check["large_samples"] == 261 and check["large"] == 285
    assert sum(r["measured"] for r in check["cells"]) == check["measured"] == 69932
    assert all(r["same"] for r in check["cells"])


def test_salt_checks_separate_unknown_from_fresh(work):
    src = work[0]
    salt = work[6]
    assert salt.salinity([float("nan")]) == "missing"
    assert salt.salinity([0.0, 0.0]) == "fresh"
    assert salt.salinity([0.5]) == "saltier"
    assert salt.salinity([0.1, 0.2]) == "conflicting"
    assert salt.salinity([200]) == "invalid"
    assert salt.overlap([[[50, 1], [50, 1]]] * 10)["supported"]
    assert not salt.overlap([[[50, 2], [50, 0]]] * 10)["supported"]
    inventory = src.read(HERE / "inventory.json")["surveys"]
    for name, items in src.read(HERE / "salt-support.json").items():
        assert not all(item["methods"]["all"]["paired"]["supported"] for item in items[1:])
        for period, row in zip(inventory[name]["reaches"]["bay"]["periods"], items, strict=True):
            s = row["methods"]["all"]
            assert s["n"] == sum(s["counts"].values()) == period["n"]
            assert sum(s["hits"].values()) == period["positive"]
