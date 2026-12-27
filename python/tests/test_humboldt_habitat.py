"""Run the nine-region habitat reporting controls without downloads."""

from pathlib import Path
from math import exp

import pytest

HERE = Path(__file__).resolve().parents[2] / "tools/validation/humboldt_habitat_20261227"


@pytest.fixture
def study(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    import humboldt_water
    import humboldt_heat
    import humboldt_compare

    return humboldt_water, humboldt_heat, humboldt_compare


def test_field_coverage_and_forecast_limits(study):
    water, _, _ = study
    inventory = water.read(HERE / "inventory.json")
    assert inventory["mad"]["paired"]["adequate"] == 35
    assert inventory["hookton"]["paired"]["adequate"] == 31
    assert inventory["hookton"]["00010"]["excluded"]["off_clock"] == 7655
    assert [k for k, p in inventory["locations"].items() if p["allowed"]] == ["north", "mad"]
    assert not inventory["north"]["202508"]["adequate"]
    assert all(not row["within_1500m"] for run in inventory["wcofs"] for row in run["nearest"].values())
    url = next(v["url"] for k, v in inventory["receipts"].items() if k.startswith("mad-00010-"))
    with pytest.raises(AssertionError):
        water.window(url, "hookton", "00010")


def test_air_requires_clear_exact_utc_and_unique_times(study):
    _, heat, _ = study
    url = "https://example.org/?station=9418767&product=air_temperature&units=metric&time_zone=gmt&interval=h"
    page = dict(
        metadata=dict(id="9418767"),
        data=[
            {"t": "2016-04-01 00:00", "v": "12.2", "f": "0,0,0"},
            {"t": "2016-04-01 01:00", "v": "9.0", "f": "0,1,0"},
            {"t": "2016-04-01 01:06", "v": "10.0", "f": "0,0,0"},
        ],
    )
    assert heat.coops_air(page, url, True) == (
        {heat.instant("2016-04-01T00:00Z"): 12.2},
        {"flagged_or_empty": 1},
    )
    page["data"].append(page["data"][0])
    with pytest.raises(AssertionError):
        heat.coops_air(page, url, True)


def test_heat_budget_has_no_future_input_and_restarts_after_gap(study):
    _, heat, _ = study
    h = heat.H
    times = range(0, 180 * h, h)
    water = dict.fromkeys(times, 12.0)
    air = dict.fromkeys(times, 18.0)
    result = heat.exchange(times, water, air)
    assert min(result) == 72 * h
    assert result[72 * h] == pytest.approx(14 - 2 * exp(-72 / 16))
    for i in range(73, 80):
        del air[i * h]
    air[80 * h] = 21.0
    revised = heat.exchange(times, water, air)
    assert revised[72 * h] == result[72 * h] and min(t for t in revised if t > 72 * h) == 152 * h


def test_category_edges_and_incomplete_records(study):
    src, heat, _ = study
    r = heat.scores(range(4), [9, 17, 17, 17], [10, 18, 22, 23])
    assert (r["wrong"], r["hot"], r["missed"], r["above22"]) == (4, 3, 3, 1)
    assert heat.compare(range(2), {}, {}, {})["exchange_pass"] is False
    result = src.read(HERE / "heat.json")
    assert not result["advance"]
    for group in result["groups"].values():
        assert group["entrance"]["hours"] == group["exchange"]["hours"]
        assert group["exchange"]["missed"] == group["entrance"]["hot"]


def test_unknown_is_neither_zero_nor_closure(study):
    src, _, report = study
    control = src.read(HERE / "control.json")
    candidate = src.read(HERE / "candidate.json")
    assert control["synthetic"] == report.paired(True) == candidate["synthetic"]
    assert report.cases() == candidate["fixtures"]
    assert candidate["fixtures"]["no_temperature"]["halibut_advisory"] is None
    assert candidate["fixtures"]["no_temperature"]["green_in_range"] is None
    assert candidate["fixtures"]["high_temperature"]["green_in_range"] == []
    state, warnings = report.fishing.evaluate_spawning_and_bite(
        {},
        day="2026-07-01",
        closed=False,
        migrating=False,
        habitat_top_score=None,
        cues={},
        env_context={"do_mg_l": 1, "tissue_hangover_warnings": ["retained"]},
        legal_by_reach={},
    )
    assert warnings["bite_score"] is None and warnings["prey_tissue_warnings"] == ["retained"]
    assert "Dissolved oxygen" in warnings["active_cues"][1]


def test_source_selection_and_browser_coverage(study):
    src, _, report = study
    receipts = src.read(HERE / "browsers.json")
    assert receipts["chrome"] == receipts["msedge"]
    for region in report.REGIONS:
        record = receipts["chrome"][region]
        assert (record["rows"] == 0) == (region == "rhine-meuse")
        assert all(("/versions/ours/" in uri) == (region == report.BAY) for uri in record["requests"])
    assert all(receipts["chrome"][k]["rows"] == 0 for k in ("mismatch", "unavailable"))
    site = (HERE.parents[2] / "ui/public/fishing.html").read_text(encoding="utf8")
    assert "current/versions/ours" in site and "fx.now === index.now" in site
    assert "Number.isFinite(day.best_score)" in site
