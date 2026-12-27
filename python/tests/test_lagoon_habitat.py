"""Protect Venice observations, separation of samples and archived weather timing."""

from datetime import date
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "tools/validation/lagoon_habitat_20261227"


@pytest.fixture
def modules(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    import veneto_sources
    import lagoon_pairs
    import lagoon_samples
    import forecast_air
    import lagoon_heating

    return veneto_sources, lagoon_pairs, lagoon_samples, forecast_air, lagoon_heating


def test_water_depth_and_duplicate_handling(modules):
    _, water, *_ = modules

    def row(time, depth, temperature, x="1", station="A"):
        return 2025, [station, "Venezia", x, "1", "06/03/2025", time, depth, temperature,
                      "2", "20", "", "", "", ""]

    rows = [row("10:00", "-0.30", "10"), row("10:00", "-0.30", "10"),
            row("10:01", "-0.2", "9"), row("10:03", "-0.25", "9"),
            row("10:03", "-0.25", "10"), row("10:04", "-0.51", "10"),
            row("10:05", "0", "n.r."), row("10:02", "-0.3", "5", "10", "B"),
            row("10:03", "-0.3", "5", "111", "B")]
    found, counts, moved = water.select(rows)
    assert moved == ["B"]
    assert list(found) == [("A", date(2025, 3, 6))]
    assert next(iter(found.values()))[4] == 10
    assert (counts["duplicate"], counts["conflict"], counts["invalid"], counts["deep"]) == (1, 2, 1, 1)


def test_limits_for_time_and_depth(modules):
    _, water, *_ = modules
    day = date(2024, 4, 1)
    points = {("A", day): (0, 36000, -.2, (1, 1), 10, 4),
              ("B", day): (0, 39600, -.3, (2, 2), 24, 10)}
    rows = list(water.pairs(points, [2024]))
    # In April the salt and heat penalties are both 0.70 and cancel in the product.
    assert rows[0][2] == (14, 6, True, True, False)
    may = {(s, date(2024, 5, 1)): v for (s, _), v in points.items()}
    assert next(water.pairs(may, [2024]))[2][-1]
    assert not water.summary(rows)["coverage"]
    for t, z in [(39601, -.30), (39600, -.31)]:
        points["B", day] = (0, t, z, (2, 2), 24, 10)
        assert not list(water.pairs(points, [2024]))


def test_fish_absence_is_not_a_zero(modules):
    src, _, samples, *_ = modules
    assert [samples.status(x) for x in ([], ["0"], ["1"], ["2", "1"], [""], ["2.3"])] == [
        "missing", "zero", "positive", "repeated", "invalid", "invalid"]
    row = ["S", "Venezia", "100", "200", "02/06/2024", "150", "", "1", "Sparus aurata", "1"]
    water = {("S", date(2024, 6, 2)): (0, 0, 0, (200, 200), 10, 30)}
    group, audit = samples.extract([((2024,), row)], water)
    assert audit["rows"] == 1 and group[0][-1]
    assert group[0][3][src.SPECIES[0]] == "missing"
    assert group[0][3][src.SPECIES[1]] == "positive"


def test_frozen_veneto_reports(modules):
    src, _, fish, air, _ = modules
    src.check(src.read(HERE / "inventory.json"))
    assert not any(fish.check(src.read(HERE / "occurrence.json")).values())
    survey = src.read(HERE / "pairs.json")
    assert survey["coverage"]["qualified"] and all(not g["shared"] for g in survey["periods"].values())
    weather = src.read(HERE / "weather.json")
    plan = src.read(HERE / "windows.json")
    assert air.assess(weather["records"], plan) == weather["audit"]
    assert weather["audit"]["counts"] == {"on_time": 888, "late": 8}
    assert "2024-04-29" not in weather["audit"]["eligible"]
    assert "2024-04-30" not in weather["audit"]["eligible"]
    fields = weather["records"]["2024-03-05"]["1"]["fields"]
    fields[0]["receipt"]["field"]["modified"] = weather["records"]["2024-03-05"]["1"]["cutoff"] + 1
    with pytest.raises(AssertionError):
        air.assess(weather["records"], plan)


def test_temperature_fit_and_held_version(modules):
    src, _, _, _, model = modules
    assert model.last({"2022-12-01": 4, "2023-12-01": 6}, {"2022": 1, "2023": 9999999999},
                      1704067200) == ("2022-12-01", 4)
    plan = src.read(HERE / "windows.json")
    first = next(iter(plan["water_c"].values()))
    assert model.fit(first) == model.fit(first | {"2024-08-26": 100})
    outcome = model.round_all(model.run())
    assert src.read(HERE / "heating.json") == outcome
    assert not outcome["decision"]["passed"]
    assert all(outcome["scores"][str(day)]["pairs"] == 125 for day in range(1, 15))
