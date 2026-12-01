"""Hindcasts of past breaches (#158, fdmr_runner.hindcast): the 2004 Jones
Tract hindcast's data cover its run, its inputs are made as the docstring
says, and its scores read the island and the tides as intended."""

import math
from pathlib import Path

import numpy as np
import pytest

from fdmr_plugins.dsm2 import study
from fdmr_plugins.dsm2.network import ACRE, CFS, FT
from fdmr_runner import hindcast as hc

REGION = Path(__file__).resolve().parents[2] / "regions" / "sf-bay-delta"


def jones():
    (h,) = [x for x in hc.load(REGION) if x["name"] == "jones-tract-2004"]
    return h


def test_the_jones_hindcast_is_set_out_and_its_records_cover_its_run():
    h = jones()
    names = [s["name"] for s in h["scenario"]]
    assert {"dwr-flows", "no-breach"} <= set(names) and sum(s.get("coef") is not None for s in h["scenario"]) >= 4
    assert hc.stamp(h["breach_at"]) < hc.stamp(h["closed_at"])
    rec = hc.boundary(REGION / h["boundary"])
    # Every flow DWR's input set lacks before October 2006 that the live run reads from a gauge.
    for p in ("/FILL+CHAN/RSAC155/FLOW//15MIN/", "/FILL+CHAN/RSAN112/FLOW//15MIN/", "/FILL+CHAN/CHSWP003/FLOW-EXPORT//15MIN/",
              "/FILL+CHAN/CHDMC004/FLOW-EXPORT//15MIN/", "/FILL+CHAN/RMKL070/FLOW//15MIN/"):
        days = rec[p]
        assert min(days) <= "2003-12-31" and max(days) >= h["run_to"]
    # Freeport's flow on the day of the breach (USGS 11447650): 13,100 cfs.
    assert rec["/FILL+CHAN/RSAC155/FLOW//15MIN/"]["2004-06-03"] == 13100.0
    obs = hc.observed(REGION / h["observed"])
    for key in (("VIC", "ec"), ("CLC", "ec"), ("ANH", "stage"), ("BAC", "stage"), ("RRI", "stage")):
        assert len(obs[key]) > 24 * 40, key
    for s in h["station"]:
        assert s["name"] in {k[0] for k in obs}


def test_a_daily_record_on_a_grid_holds_over_a_gap():
    days = {"2004-06-01": 10.0, "2004-06-03": 30.0}
    t0 = hc.midnight("2004-06-01")
    v = hc.daily_on_grid(days, t0 + 900, 900, 96 * 3)
    assert v[0] == 10.0 and v[95] == 10.0  # the first day's quarter hours
    assert v[96] == 10.0 and v[191] == 10.0  # 2 June missing: the day before held
    assert v[192] == 30.0


def test_inputs_take_records_then_dwrs_own_then_a_stand_in_then_nought():
    start, end = hc.midnight("2004-06-01"), hc.midnight("2004-06-03")

    def ref(path):
        return study.SeriesRef("BNDRYINPUT", path + "V1/", path + "RUN/")

    refs = [ref("/A/HAVE/FLOW//1DAY/"), ref("/A/DWR/FLOW//1DAY/"), ref("/A/OLD/FLOW//1DAY/"), ref("/A/NONE/EC//1DAY/"),
            ref("/A/OFF/FLOW//1DAY/")]
    n = (end + hc.DAY - (start - hc.DAY)) // hc.DAY + 1

    def read(src, path, t0, n_, step, own):
        if "/DWR/" in path and own:
            return [1.0] * n_, "CFS"
        if "/OLD/" in path and not own:
            return [2.0] * n_, "CFS"
        return None

    live, how = hc.inputs(refs, {"BNDRYINPUT": "x.dss"}, {"/A/HAVE/FLOW//1DAY/": {"2004-06-01": 5.0}}, start, end, read,
                          {"/A/OFF/FLOW//1DAY/"})
    by = {x.path: x for x in live}
    assert by["/A/HAVE/FLOW//1DAY/"].values == [5.0] * n
    assert "/A/DWR/FLOW//1DAY/" not in by  # left to study.build: DWR's own for the run's days
    assert by["/A/OLD/FLOW//1DAY/"].values == [2.0] * n
    assert by["/A/NONE/EC//1DAY/"].values == [0.0] * n and by["/A/NONE/EC//1DAY/"].units == "UMHOS/CM"
    assert by["/A/OFF/FLOW//1DAY/"].values == [0.0] * n
    assert {x["path"]: x["from"] for x in how}["/A/OFF/FLOW//1DAY/"] == "nought"


def test_the_breach_is_the_islands_with_the_scenarios_coefficient_and_closing():
    h = jones()
    sc = next(s for s in h["scenario"] if s.get("start_width_m"))
    b = hc.breach_of(REGION, h, sc)
    assert b["node"] == 118 and b["coef"] == sc["coef"] and b["closes"] == hc.stamp(h["closed_at"])
    assert b["start_width_m"] == sc["start_width_m"] and b["widen_min"] == sc["widen_min"]


def test_volume_from_an_area_against_level():
    assert hc.volume(-3.0, [-4.0], [1e6]) == pytest.approx(1e6)
    assert hc.volume(-5.0, [-4.0], [1e6]) == 0.0
    assert hc.volume(0.0, [-2.0, 0.0], [0.0, 2.0]) == pytest.approx(2.0)  # a wedge: half of 2 x 2


def _island_series(at: int, area: float, floor: float):
    """An island filling at a steady 30,000 cfs from the breach to full at -0.5 m, then a tide of 0.3 m."""
    first = at - 2 * hc.DAY
    out = []
    for i in range(int(30 * hc.DAY / hc.STEP)):
        t = first + i * hc.STEP
        if t <= at:
            z = floor + 0.15
        else:
            z = min(floor + 0.15 + 30_000 * CFS * (t - at) / area, -0.5)
            if z >= -0.5:
                z = -0.5 + 0.15 * math.sin(2 * math.pi * (t - at) / 44_712)
        out.append(z)
    return {"first": first, "step": hc.STEP, "island": out, "island_table": {"levels": [floor], "areas": [area]}}


def test_the_island_scores_read_its_fill_and_its_tide():
    at = hc.stamp("2004-06-03T14:51Z")
    area, floor = 12_000 * ACRE, -3.6
    s = _island_series(at, area, floor)
    r = hc.island_scores(s, at, at + 27 * hc.DAY)
    day1 = 30_000 * CFS * hc.DAY / hc.TAF
    assert r["volume_taf_1d"] == pytest.approx(day1, rel=0.01)
    assert r["daily_inflow_cfs"][1] == pytest.approx(30_000, rel=0.01)  # the first whole day
    assert r["tide_inside_m"] == pytest.approx(0.30, abs=0.02)


def test_the_misfit_is_nought_inside_what_was_reported():
    rep = {"volume_taf": [150.0, 200.0], "volume_days": 3, "tide_inside_m": 0.3, "dsm2_daily_inflow_cfs": [10_000.0]}
    m = hc.misfit({"island": {"volume_taf_3d": 180.0, "tide_inside_m": 0.3, "daily_inflow_cfs": [10_000]}}, rep)
    assert m["score"] == 0.0
    m = hc.misfit({"island": {"volume_taf_3d": 225.0, "tide_inside_m": 0.45, "daily_inflow_cfs": [20_000]}}, rep)
    assert m["terms"] == {"volume_taf": 1.0, "inflow_cfs": 1.0, "tide_inside_m": 1.0}


def test_the_tides_drop_is_read_against_the_no_breach_run():
    pytest.importorskip("fdmr_py")
    at = hc.stamp("2004-06-03T14:51Z")
    first = at - at % hc.HOUR - 12 * hc.DAY  # on whole hours, as a run from midnight is
    n = int(20 * hc.DAY / hc.STEP)
    t = first + hc.STEP * np.arange(n)
    tide = 0.8 * np.sin(2 * np.pi * (t - first) / 44_712)
    # The breach lowers the level by up to 0.3 m over two days after it; the gauge reads 1 m above the model's datum.
    drop = np.where(t > at, -0.3 * np.exp(-((t - at - 1.0 * hc.DAY) / (0.6 * hc.DAY)) ** 2), 0.0)
    nob = {"first": first, "stage": {"RRI": list(tide)}}
    run = {"first": first, "stage": {"RRI": list(tide + drop)}}
    obs = {"RRI": [(int(x), float(v)) for x, v in zip(t, tide + drop + 1.0) if int(x) % hc.HOUR == 0]}
    r = hc.stage_drops(run, nob, obs, at)["RRI"]
    # The tidal mean spreads a day's dip over its three-day window: smaller than the dip, the same for both.
    assert -0.25 < r["model_tidal_drop_m"] < -0.12
    assert r["measured_tidal_drop_m"] == pytest.approx(r["model_tidal_drop_m"], abs=0.02)  # its datum taken out
    assert r["model_hourly_drop_m"] == pytest.approx(-0.3, abs=0.01)
    assert r["measured_hourly_drop_m"] == pytest.approx(-0.3, abs=0.02)
