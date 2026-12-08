import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

import fdmr_py
from fdmr_plugins.biology import fishing

REGION = Path(__file__).resolve().parents[2] / "regions" / "sf-bay-delta"


def test_salinity_bands_follow_the_rules():
    bands = fishing.load(REGION)["white_sturgeon"]["salinity_bands"]
    s = np.array([0.3, 5.0, 12.0, 20.0, 30.0, np.nan])
    got = fishing.salinity_score(s, bands, migrating=False)
    assert got[:5].tolist() == [0.4, 1.0, 0.7, 0.4, 0.2] and np.isnan(got[5])
    assert fishing.salinity_score(s, bands, migrating=True)[0] == 0.7  # fresh water in the spawning run


def _cycle(tmp: Path, day: str, sal: list[float], temp: list[float], flows: list[float] | None = None) -> dict:
    t0 = int(datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())
    (tmp / "delta").mkdir(parents=True, exist_ok=True)
    (tmp / "geometry").mkdir(exist_ok=True)
    steps, n = 4, len(sal)
    fdmr_py.write_field_file(str(tmp / "delta" / f"{day}.quality.fdf"), "delta:quality", 1, n, 1, steps, t0, 900,
                             [("salinity", "psu", True, [v for _ in range(steps) for v in sal]),
                              ("temperature", "degC", True, [v for _ in range(steps) for v in temp])])
    (tmp / "geometry" / "delta.json").write_text(json.dumps({"network": True, "lines": [[[-122.0 + i, 38.0], [-121.9 + i, 38.1]] for i in range(n)]}))
    return {"cycle": "c1", "now": f"{day}T00:00Z", "reaches": [{"id": "delta", "time": {"days": [day]}}]}


def test_white_sturgeon_scores_season_times_salinity(tmp_path):
    index = _cycle(tmp_path, "2026-03-10", [0.2, 6.0, 14.0], [12.0, 12.0, 25.0])
    fx = fishing.forecast(REGION, tmp_path, index)
    d = fx["species"]["white_sturgeon"]["days"][0]
    assert d["season"] == 1.0  # March: the Report Card's largest monthly share
    assert d["reaches"]["delta"] == [70, 100, 70]  # fresh water in the run scores 0.7
    assert d["outside_caught_temperature"]["delta"] == 1  # 25 degC: flagged, not scored down
    assert d["best_score"] == 100 and d["places_at_best"] == {"delta": 1}
    assert d["best"][0]["element"] == 1 and d["best"][0]["lon"] == -120.9  # the line's middle vertex


def test_closed_month_scores_zero(tmp_path):
    index = _cycle(tmp_path, "2026-08-10", [6.0], [15.0])
    d = fishing.forecast(REGION, tmp_path, index)["species"]["white_sturgeon"]["days"][0]
    assert d["closed"] and d["reaches"]["delta"] == [0]


def test_green_sturgeon_flags_its_observed_ranges(tmp_path):
    index = _cycle(tmp_path, "2026-06-10", [0.2, 5.0, 12.0, 33.0, 12.0], [15.0, 15.0, 15.0, 15.0, 23.0])
    d = fishing.forecast(REGION, tmp_path, index)["species"]["green_sturgeon"]["days"][0]
    # Since #190 the Delta's fresh water too, where the surveys meet them: 0-32.1 psu and 11.9-21.9 degC.
    assert d["in_season"] and d["reaches"]["delta"] == [0, 1, 2]


def test_a_rise_on_the_first_forecast_day_is_flagged(tmp_path):
    index = _cycle(tmp_path, "2026-03-10", [6.0], [12.0])
    (tmp_path / "river").mkdir()
    days = {"2026-03-09": 100.0, "2026-03-10": 150.0}  # the day before is the cycle's hindcast
    for day, q in days.items():
        t0 = int(datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())
        fdmr_py.write_field_file(str(tmp_path / "river" / f"{day}.fdf"), "river", 1, 2, 1, 4, t0, 900,
                                 [("flow", "m3/s", True, [q] * 8)])
    index["reaches"].append({"id": "river", "time": {"days": list(days)}})
    d = fishing.forecast(REGION, tmp_path, index)["species"]["white_sturgeon"]["days"]
    assert [x["date"] for x in d] == ["2026-03-10"]
    assert d[0]["migration"] == [{"reach": "river", "flow_m3s": 150.0, "rise_m3s": 50.0}]


def test_species_come_from_their_kind_and_bands_must_rise(tmp_path, monkeypatch):
    import pytest

    rules = fishing.load(REGION)
    monkeypatch.setattr(fishing, "load", lambda _: {"another": rules["white_sturgeon"], "note": "not a species"})
    index = _cycle(tmp_path, "2026-03-10", [6.0], [12.0])
    fx = fishing.forecast(REGION, tmp_path, index)
    assert list(fx["species"]) == ["another"] and fx["species"]["another"]["days"][0]["reaches"]["delta"] == [100]
    with pytest.raises(ValueError, match="rising order"):
        fishing.salinity_score(np.array([1.0]), [{"below": 10.0, "score": 1.0}, {"below": 0.5, "score": 0.4}], migrating=False)


def _river(tmp: Path, reach: str, day: str, temp: list[float]) -> dict:
    """A river reach's day: temperature only, as a river publishes it (no salinity)."""
    t0 = int(datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())
    (tmp / reach).mkdir(parents=True, exist_ok=True)
    fdmr_py.write_field_file(str(tmp / reach / f"{day}.quality.fdf"), f"{reach}:quality", 1, len(temp), 1, 4, t0, 900,
                             [("temperature", "degC", True, [v for _ in range(4) for v in temp])])
    return {"id": reach, "kind": "river-routing", "time": {"days": [day]}}


def test_new_species_score_temperature_bands_and_rivers_as_fresh_water(tmp_path):
    index = _cycle(tmp_path, "2026-06-10", [0.2, 6.0], [18.0, 18.0])
    index["reaches"].append(_river(tmp_path, "american", "2026-06-10", [15.0, 18.0, 22.0, 25.0]))
    sp = fishing.forecast(REGION, tmp_path, index)["species"]
    shad = sp["american_shad"]["days"][0]
    assert shad["season"] == 1.0  # June: the surveys' largest month for adult-size shad
    assert shad["reaches"]["american"] == [50, 100, 70, 30]  # fresh water, by temperature band
    assert shad["reaches"]["delta"] == [100, 20]  # brackish water scores low
    bass = sp["striped_bass"]["days"][0]
    assert bass["season"] == 1.0 and bass["reaches"]["delta"] == [100, 50]  # the spawning run: fresh water
    assert "american" not in bass["reaches"]  # not one of its reaches


def test_season_month_by_month_from_the_surveys(tmp_path):
    """#190: striped bass and shad by month; shad later than the trap catch."""
    sp = fishing.load(REGION)
    assert fishing.season_of(sp["striped_bass"], 9) == 0.09 and fishing.season_of(sp["striped_bass"], 6) == 1.0
    assert fishing.season_of(sp["american_shad"], 4) == 0.02 and fishing.season_of(sp["american_shad"], 8) == 0.58


def test_fall_run_chinook_is_graded_by_temperature_and_closed_before_july(tmp_path):
    index = _cycle(tmp_path, "2026-10-10", [0.2, 0.2, 0.2], [17.0, 20.0, 22.0])
    d = fishing.forecast(REGION, tmp_path, index)["species"]["fall_run_chinook"]["days"][0]
    assert d["reaches"]["delta"] == [100, 50, 10]
    index = _cycle(tmp_path, "2026-08-10", [0.2], [17.0])
    d = fishing.forecast(REGION, tmp_path, index)["species"]["fall_run_chinook"]["days"][0]
    assert d["season"] == 0.1 and d["reaches"]["delta"] == [10]  # the surveys' weights (#190)
    index = _cycle(tmp_path, "2026-12-16", [0.2], [10.0])
    d = fishing.forecast(REGION, tmp_path, index)["species"]["fall_run_chinook"]["days"][0]
    assert d["season"] == 0.3 and not d["closed"]  # the season's last day
    index = _cycle(tmp_path, "2026-12-17", [0.2], [10.0])
    d = fishing.forecast(REGION, tmp_path, index)["species"]["fall_run_chinook"]["days"][0]
    assert d["closed"] and d["reaches"]["delta"] == [0]
    index = _cycle(tmp_path, "2026-05-10", [0.2], [17.0])
    d = fishing.forecast(REGION, tmp_path, index)["species"]["fall_run_chinook"]["days"][0]
    assert d["closed"] and d["reaches"]["delta"] == [0]


def test_protected_runs_need_no_salinity_range(tmp_path):
    index = _cycle(tmp_path, "2026-02-10", [0.2, 0.2], [15.0, 21.0])
    index["reaches"].append(_river(tmp_path, "river", "2026-02-10", [14.0, 20.0]))
    d = fishing.forecast(REGION, tmp_path, index)["species"]["winter_run_chinook"]["days"][0]
    assert d["in_season"] and d["reaches"] == {"delta": [0], "river": [0]}  # 13.9-19.4 degC
