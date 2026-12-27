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
    # Full and nightly cycles replace the hourly run in their own slots (#86).
    assert s["sf-bay-delta"]["full"]["hours"] == [0, 6, 12, 18]
    assert s["sf-bay-delta"]["nightly"]["hours"] == [8]
    for region, cycles in s.items():
        hours = [hour for cycle in cycles.values() for hour in cycle["hours"]]
        assert sorted(hours) == list(range(24)), region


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


def test_delta_is_now_full_and_its_old_runs_are_recorded_as_fulls(tmp_path):
    """The `full` cycle was `delta` before #180: a [schedule] naming `delta`
    is refused with its new name, and a run under either name is recorded as
    `full`'s, the old entry going."""
    _region(tmp_path, "a", "[schedule]\ndelta = { minute = 20, hours = [0] }\n")
    with pytest.raises(ValueError, match="now named `full`"):
        schedule.region_schedule(tmp_path / "a" / "region.toml")
    f = tmp_path / "cycle-runs.json"
    cycle_runs.record(f, "delta:sf-bay-delta", 1000, "0", now=1200)
    assert list(cycle_runs.record(f, "hourly:sf-bay-delta", 1300, "0", now=1400)) == ["full:sf-bay-delta", "hourly:sf-bay-delta"]
    f.write_text('{"delta:x": {"started": 1, "finished": 2, "status": "ok"}}', encoding="utf-8")
    runs = cycle_runs.record(f, "full:x", 1000, "1", now=1200)
    assert list(runs) == ["full:x"] and runs["full:x"]["status"] == "a step failed"


def test_a_schedule_in_the_regions_own_hours_follows_its_summer_time(tmp_path):
    """With `local = true` the hours are the region's own: the timer says its
    zone, and the stagger is checked at both its offsets from UTC."""
    from datetime import datetime, timezone

    d = tmp_path / "a"
    d.mkdir()
    (d / "region.toml").write_text('id = "a"\nname = "x"\ntimezone = "America/Los_Angeles"\n'
                                   "[schedule]\nlocal = true\nnightly = { minute = 5, hours = [0] }\n", encoding="utf-8")
    s = schedule.region_schedule(d / "region.toml")
    assert s["nightly"]["zone"] == "America/Los_Angeles"
    assert "OnCalendar=*-*-* 00:05:00 America/Los_Angeles" in schedule.units(tmp_path)["fdmr-cycle-a-nightly.timer"]
    jan = datetime(2027, 1, 1, tzinfo=timezone.utc)
    assert schedule.offsets("America/Los_Angeles", jan) == [-480, -420]
    _region(tmp_path, "b", "[schedule]\nnightly = { minute = 7, hours = [7] }\n")  # 07:07 UTC: 00:07 in summer, 2 min apart
    bad = schedule.clashes(schedule.schedules(tmp_path), start=jan)
    assert len(bad) == 1 and "07:05" in bad[0] and "07:07" in bad[0]
    (tmp_path / "b" / "region.toml").write_text('id = "b"\nname = "x"\ntimezone = "UTC"\n'
                                                "[schedule]\nnightly = { minute = 7, hours = [9] }\n", encoding="utf-8")
    assert schedule.clashes(schedule.schedules(tmp_path), start=jan) == []
    (d / "region.toml").write_text('id = "a"\nname = "x"\ntimezone = "Nowhere/Atlantis"\n'
                                   "[schedule]\nlocal = true\nnightly = { minute = 5, hours = [0] }\n", encoding="utf-8")
    with pytest.raises(Exception):
        schedule.region_schedule(d / "region.toml")
