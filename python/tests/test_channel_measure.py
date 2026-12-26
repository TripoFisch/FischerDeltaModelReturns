"""A channel's width across mapped water and its slope between level stations
(fdmr_runner.channel_measure, #23), and a divided river's measured share
(fdmr_runner.publish.split_share)."""

from __future__ import annotations

import json
import math
import tomllib
from pathlib import Path

import pytest

import fdmr_geo
from fdmr_runner import channel_measure as cm

REGIONS = Path(__file__).resolve().parents[2] / "regions"
LAT0 = 52.0
K = math.cos(math.radians(LAT0))


def lonlat(x: float, y: float) -> tuple[float, float]:
    """Metres east and north of (5, 52) as lon/lat."""
    return 5.0 + x / (fdmr_geo.M_PER_DEG * K), LAT0 + y / fdmr_geo.M_PER_DEG


def rect(x0, y0, x1, y1, holes=()) -> dict:
    ring = [lonlat(x0, y0), lonlat(x1, y0), lonlat(x1, y1), lonlat(x0, y1), lonlat(x0, y0)]
    return {"rings": [ring, *[[lonlat(*p) for p in h] for h in holes]], "name": None, "date": None}


LINE = [lonlat(0, 0), lonlat(5000, 0)]  # a straight river running east


def test_a_river_of_two_touching_pieces_is_one_width():
    # 200 m wide, mapped as two pieces meeting along the line, with a lake beside it
    # (not touching) that must not count.
    polys = [rect(-100, -80, 5100, 0), rect(-100, 0, 5100, 120), rect(1000, 200, 2000, 400)]
    ws = cm.widths(LINE, polys, every_m=500, half_m=600)
    got = [w for _, w in ws]
    assert all(w is not None and abs(w - 200) < 0.5 for w in got), got
    r = cm.width_near(ws, 2500, 1000)
    assert r["width_m"] == 200 and r["transects"] == 5


def test_an_island_splits_the_water_and_a_lake_is_dropped():
    # An island 40 m wide north of the line: the run holding the line's point is
    # the 60 m south of it plus up to the island.
    island = [(1000, 20), (3000, 20), (3000, 60), (1000, 60), (1000, 20)]
    polys = [rect(-100, -40, 5100, 100, holes=[island])]
    ws = dict(cm.widths(LINE, polys, every_m=500, half_m=600))
    assert abs(ws[2000.0] - 60) < 0.5 and abs(ws[500.0] - 140) < 0.5
    # Water filling the whole transect is a lake, not a river: no width.
    assert cm.widths(LINE, [rect(-100, -900, 5100, 900)], every_m=1000)[1][1] is None


def test_the_line_off_the_water_takes_the_nearest_run_within_reach():
    near = [rect(-100, 10, 5100, 110)]  # 10 m off the line: taken
    far = [rect(-100, 100, 5100, 200)]  # 100 m off: no width
    assert abs(cm.widths(LINE, near, every_m=2500)[0][1] - 100) < 0.5
    assert cm.widths(LINE, far, every_m=2500)[0][1] is None


def test_level_slope_is_the_median_fall_over_the_distance():
    up = [(t, 10.0 + 0.001 * t) for t in range(0, 100)]
    down = [(t, 9.0 + 0.001 * t) for t in range(0, 100, 2)]  # half the readings
    r = cm.level_slope(up, down, 10_000.0)
    assert r["slope"] == pytest.approx(1e-4) and r["pairs"] == 50 and r["fall_m"] == pytest.approx(1.0)
    with pytest.raises(ValueError):
        cm.level_slope([(1, 1.0)], [(2, 1.0)], 100.0)
    # Only the readings taken while the flow was in range: the steeper half.
    up = [(t, 10.0 + (0.5 if t < 50 else 2.0)) for t in range(100)]
    down = [(t, 10.0) for t in range(100)]
    flow = [(t, 100.0 if t < 50 else 800.0) for t in range(100)]
    r = cm.level_slope(up, down, 10_000.0, flow, (250, 1500))
    assert r["slope"] == pytest.approx(2e-4) and r["pairs"] == 50


def test_region_quotes_measured():
    """Every gauge of a reach with `channel_measure` quotes the width and slope
    its geometry file records as measured."""
    for region in REGIONS.iterdir():
        f = region / "region.toml"
        if not f.exists():
            continue
        cfg = tomllib.loads(f.read_text(encoding="utf-8"))
        for r in cfg.get("reaches", []):
            if "channel_measure" not in r:
                continue
            got = json.loads((region / f"{r['id']}.json").read_text(encoding="utf-8"))["channel_measured"]["gauges"]
            for g in cfg["gauges"]:
                if g["reach"] != r["id"] or g["site"] not in got:
                    continue
                m = got[g["site"]]
                assert g["channel"]["width_m"] == m["width_m"], g["site"]
                assert g["channel"]["slope"] == pytest.approx(m["slope"], rel=0.005), g["site"]


class FakeStore:
    def __init__(self, series):
        self.series = series

    def values(self, source, site, parameter, t0, t1):
        from fdmr_store import Value

        return [Value(t=t, value=v, qualifier="") for t, v in self.series.get(site, []) if t0 <= t < t1]


def test_split_share_is_the_days_mean_at_each_branch():
    from fdmr_runner.publish import DAY, split_share

    now = 100 * DAY
    hours = range(now - 2 * DAY, now + 1, 3600)
    s = FakeStore({"a": [(t, 1500.0 if t > now - DAY else 3000.0) for t in hours], "b": [(t, 500.0) for t in hours]})
    cfg = {"source": "x", "site": "a", "of": ["a", "b"]}
    assert split_share(s, cfg, now) == pytest.approx(0.75)
    uneven = FakeStore({"a": [(now, 1.)], "b": [(now, 2.)]})
    assert split_share(uneven, cfg, now) == pytest.approx(1 / 3)
    assert split_share(s, {"source": "x", "site": "b", "of": ["a", "b"]}, now) == pytest.approx(0.25)
    with pytest.raises(ValueError):
        split_share(FakeStore({"a": [(now, 1.0)]}), cfg, now)
