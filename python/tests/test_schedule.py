"""Each region's own cycle times (fdmr_runner.schedule): checked, staggered,
and turned into systemd timers."""

from __future__ import annotations

from pathlib import Path

import pytest

from fdmr_runner import cycle_runs, schedule

REGIONS = Path(__file__).resolve().parents[2] / "regions"


def _region(tmp: Path, rid: str, body: str) -> None:
    d = tmp / rid
    d.mkdir()
    (d / "region.toml").write_text(f'id = "{rid}"\nname = "x"\ntimezone = "UTC"\n{body}', encoding="utf-8")


def test_the_live_regions_are_staggered_and_each_has_a_schedule():
    s = schedule.schedules(REGIONS)
    assert {"sf-bay-delta", "rhine-meuse"} <= set(s)
    assert schedule.clashes(s) == []
    # The Bay-Delta's hourly cycle skips the hours its 6-hourly one does the same work in (#86).
    bay = s["sf-bay-delta"]
    assert set(bay["hourly"]["hours"]) & set(bay["delta"]["hours"]) == set()
    assert len(bay["hourly"]["hours"]) + len(bay["delta"]["hours"]) == 24


def test_hours_skips_and_minutes_are_checked(tmp_path):
    _region(tmp_path, "a", "[schedule]\nhourly = { minute = 20, skip_hours = [0, 6] }\n")
    s = schedule.region_schedule(tmp_path / "a" / "region.toml")
    assert s["hourly"] == {"minute": 20, "hours": [h for h in range(24) if h not in (0, 6)]}
    for bad in ("[schedule]\nweekly = { minute = 1 }\n", "[schedule]\nhourly = { minute = 61 }\n",
                "[schedule]\nhourly = { minute = 1, hours = [24] }\n", "[schedule]\nhourly = { minute = 1, at = 3 }\n",
                "[schedule]\nhourly = { minute = 1, hours = [3], skip_hours = [3] }\n",
                "[schedule]\nhourly = { minute = 5 }\nnightly = { minute = 5, hours = [8] }\n"):
        _region(tmp_path, "b", bad)
        with pytest.raises(ValueError):
            schedule.region_schedule(tmp_path / "b" / "region.toml")
        (tmp_path / "b" / "region.toml").unlink()
        (tmp_path / "b").rmdir()


def test_two_regions_starting_too_close_are_refused_and_wrap_past_midnight(tmp_path):
    _region(tmp_path, "a", "[schedule]\nnightly = { minute = 58, hours = [23] }\n")
    _region(tmp_path, "b", "[schedule]\nnightly = { minute = 1, hours = [0] }\n")
    bad = schedule.clashes(schedule.schedules(tmp_path))
    assert len(bad) == 1 and "3 min apart" in bad[0]
    with pytest.raises(ValueError, match="not staggered"):
        schedule.units(tmp_path)


def test_each_region_and_kind_gets_a_timer_starting_its_own_cycle(tmp_path):
    _region(tmp_path, "a", "[schedule]\nhourly = { minute = 20, skip_hours = [0, 12] }\nnightly = { minute = 5, hours = [8] }\n")
    _region(tmp_path, "b", "[schedule]\nhourly = { minute = 50 }\n")
    _region(tmp_path, "c", "")  # no schedule: no cycles of its own
    u = schedule.units(tmp_path)
    assert sorted(u) == ["fdmr-cycle-a-hourly.timer", "fdmr-cycle-a-nightly.timer", "fdmr-cycle-b-hourly.timer"]
    a = u["fdmr-cycle-a-hourly.timer"]
    assert "OnCalendar=*-*-* 01,02,03,04,05,06,07,08,09,10,11,13,14,15,16,17,18,19,20,21,22,23:20:00 UTC" in a
    assert "Unit=fdmr-cycle@hourly:a.service" in a and "RandomizedDelaySec=60" in a
    assert "OnCalendar=*-*-* *:50:00 UTC" in u["fdmr-cycle-b-hourly.timer"]
    assert "RandomizedDelaySec" not in u["fdmr-cycle-a-nightly.timer"]


def test_a_regions_own_run_is_recorded_apart_from_the_others(tmp_path):
    f = tmp_path / "cycle-runs.json"
    cycle_runs.record(f, "hourly:sf-bay-delta", 1000, "0", now=1200)
    runs = cycle_runs.record(f, "hourly:rhine-meuse", 1100, "1", now=1300)
    assert runs["hourly:sf-bay-delta"]["status"] == "ok" and runs["hourly:rhine-meuse"]["status"] == "a step failed"
