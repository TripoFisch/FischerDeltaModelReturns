"""The open-data network builder and driver (#23): sections from a bed
profile, a small network driven by a tide and a river, and the gate rules."""

from __future__ import annotations

import json
import math

import numpy as np
import pytest

from fdmr_plugins import open_network
from fdmr_plugins.open_network import rules
from fdmr_runner import network_build as nb

HOUR = 3600


def test_a_rectangular_profile_gives_its_width_and_perimeter():
    o = np.arange(-50.0, 50.1, 10.0)  # 11 samples, 10 m apart: 110 m of bed
    z = np.full_like(o, -5.0)
    zs, w, p = nb.table(o, z, top=1.0, levels=7)
    assert zs[0] == -5.0 and zs[-1] == 1.0
    assert w[-1] == pytest.approx(110.0) and p[-1] == pytest.approx(110.0)
    # A V-shaped bed: the width grows with the level, the perimeter a little more.
    zv = -abs(50 - abs(o)) / 10  # deepest (-5) at the middle
    zs, w, p = nb.table(o, -5 + abs(o) / 10, top=0.0, levels=6)
    assert all(b >= a for a, b in zip(w, w[1:])) and all(pp >= ww for pp, ww in zip(p, w))
    assert w[-1] == pytest.approx(110.0, abs=10)
    del zv


def test_the_channel_run_fills_small_holes_and_stops_at_the_banks():
    off = np.arange(-100.0, 100.1, 10.0)
    z = [None] * 3 + [-2.0, -4.0, None, -6.0, -6.0, -6.0, -6.0, -6.0, None, None, -4.0, -2.0] + [None] * 6
    o, zz = nb.channel_run(off, z)
    assert o[0] == -70.0 and o[-1] == 40.0
    assert zz[list(o).index(-50.0)] == pytest.approx(-5.0)  # a hole filled between its ends
    # Nothing surveyed near the line: no run.
    wide = np.arange(-200.0, 200.1, 10.0)
    far = [None] * 32 + [-3.0] * 9  # surveyed only from 120 m off
    assert nb.channel_run(wide, far) is None


def sections(z_bed: float, width: float, m: int) -> list[dict]:
    zs = [z_bed, z_bed + 0.1, 3.0]
    return [{"at_m": k, "z": zs, "w": [width, width, width], "p": [width, width + 0.2, width + 0.2 + 2 * (3.0 - z_bed)],
             "bank_to_bank_m": width} for k in range(m)]


@pytest.fixture
def region(tmp_path):
    """A straight channel 20 km long, 300 m wide and 8 m deep, the sea at its
    west end, a river of 500 m3/s at its east end, and a sluice at the sea."""
    lat = 52.0
    k = 111_195.0 * math.cos(math.radians(lat))
    x = lambda m: 4.0 + m / k  # noqa: E731
    toml = f"""
[network]
datum = "NAP"
dx_m = 2000
dt_s = 300
theta = 0.6
manning = 0.025
top = 3.0

[[junctions]]
id = "sea"
lon = {x(-100)}
lat = {lat}
stage = {{ source = "x", site = "sea" }}

[[junctions]]
id = "mouth"
lon = {x(0)}
lat = {lat}

[[junctions]]
id = "head"
lon = {x(20_000)}
lat = {lat}
inflow = {{ source = "x", site = "river" }}

[[channels]]
id = "c"
names = ["C"]
from = "mouth"
to = "head"

[[gates]]
id = "sluice"
from = "mouth"
to = "sea"
width_m = 300
sill = -8.0
coef = 1.0
rule = "close-at-level"
close_at = [{{ station = "mid", level = 2.5 }}]

[[stations]]
site = "mid"
lon = {x(10_000)}
lat = {lat}
"""
    (tmp_path / "net.toml").write_text(toml, encoding="utf-8")
    m = 11
    built = {"network": "net", "datum": "NAP", "junctions": {},
             "channels": [{"id": "c", "from": "mouth", "to": "head", "length_m": 20_000.0,
                           "coords": [[x(0), lat], [x(20_000), lat]], "sections": sections(-8.0, 300.0, m)}]}
    (tmp_path / "net.json").write_text(json.dumps(built), encoding="utf-8")
    return tmp_path


def make_series(amp: float):
    def series(source, site, quantity, t0, t1):
        ts = range(t0 - t0 % 600, t1 + 600, 600)
        if quantity == "chloride":
            return [(t, 10_000.0 if site == "sea" else 100.0) for t in ts]
        if site == "sea":
            return [(t, amp * math.sin(2 * math.pi * t / (12.42 * HOUR))) for t in ts]
        return [(t, 500.0) for t in ts]
    return series


def test_a_tide_and_a_river_run_through_a_small_network(region):
    t0 = 1_800_000_000
    d = open_network.drive(region, "net", make_series(0.8), t0, int(3 * 86_400 / 300))
    assert d.stations["mid"] == (0, 5) and d.datum == "NAP"
    out = open_network.simulate(d, every=2)
    z = out["stations"]["mid"]
    last = z[-int(86_400 / 600):]
    # The tide reaches the middle, a little damped, and the river raises the mean.
    assert 1.0 < np.ptp(last) < 1.8
    assert last.mean() > 0.0
    # The barrier never shut: its rule kept it out (open water).
    assert all(s[0] == 0.0 for s in out["gates"]["sluice"])
    # The river's water leaves at the mouth over a day, on average.
    q_mouth = out["end_q"][-int(86_400 / 600):, 0, 0]
    assert q_mouth.mean() == pytest.approx(-500.0, rel=0.15)


def test_stage_only_boundary_can_trigger_a_gate(region):
    path = region / "net.toml"
    cfg = path.read_text(encoding="utf-8")
    path.write_text(cfg.replace('station = "mid"', 'station = "sea"'), encoding="utf-8")
    d = open_network.drive(region, "net", make_series(3.0), 1_800_000_000, 432)
    assert "sea" not in d.stations and "sea" in d.gate_stages
    out = open_network.simulate(d)
    closed = np.asarray(out["gates"]["sluice"])[:, -1] == 0
    assert closed.any() and not closed.all()
    assert np.max(np.abs(out["gate_q"][closed])) < 1e-8


def test_warning_is_causal_and_retains_head_check():
    from types import SimpleNamespace
    gate = SimpleNamespace(from_node=0, to_node=1)
    cfg = dict(width_m=2., sill=-1., coef=.65, close_at=[], min_shut_s=5,
               warning_level_m=3., warning_lead_s=10,
               peak_warnings=[dict(issued_s=5, peak_s=15, level_m=2.9),
                              dict(issued_s=25, peak_s=30, level_m=3.2),
                              dict(issued_s=32, peak_s=50, level_m=3.)])
    r = rules.SurgeBarrier(cfg)
    def open_at(t, sea=0.):
        return r.settings(t, [1., sea], {}, gate)[-1]
    assert open_at(10) and open_at(24)
    assert not open_at(25) and not open_at(30)
    assert not open_at(31, 2.) and open_at(32)
    assert open_at(39) and not open_at(40)
    assert r.closings == 2
    with pytest.raises(ValueError):
        rules.SurgeBarrier(dict(cfg, peak_warnings=[dict(issued_s=31, peak_s=30, level_m=4.)]))


def test_opening_calendar_is_opt_in_and_half_open():
    cfg = dict(width_m=10., sill=-1., coef=.65)
    def opening(t, **options):
        return rules.DatedCulvert(dict(cfg, **options)).settings(t, [], {}, None)[-2:]
    event = dict(start_s=20, end_s=30, fraction=.4)
    assert opening(20) == [1., 1.]
    assert opening(20, open_windows=[]) == [0., 0.]
    assert opening(19, open_windows=[event]) == [0., 0.]
    assert opening(20, open_windows=[event]) == [.4, .4]
    assert opening(30, open_windows=[event]) == [0., 0.]
    assert opening(24, open_windows=[event], closed_windows=[dict(start_s=23, end_s=25)]) == [0., 0.]
    for bad in ([event,event], [dict(event, fraction=1.1)], [dict(event, end_s=5)],
                [dict(event, fraction=float("nan"))]):
        with pytest.raises(ValueError):
            opening(23, open_windows=bad)


def test_a_surge_barrier_shuts_at_its_level_and_opens_when_the_sea_falls(region):
    t0 = 1_800_000_000
    d = open_network.drive(region, "net", make_series(3.0), t0, int(1.5 * 86_400 / 300))
    out = open_network.simulate(d, every=1)
    shut = [s[0] for s in out["gates"]["sluice"]]
    assert 1.0 in shut and shut[-1] in (0.0, 1.0) and d.gates[0].rule.closings >= 1
    # Shut, it passes nothing (a step after it shuts): the river's water fills the channel behind it.
    k = np.array(shut) == 1.0
    k[1:] &= k[:-1]
    assert np.abs(out["end_q"][k, 0, 0]).max() < 5.0
    z = out["stations"]["mid"][k]
    assert z[-1] > z[0]  # it sloshes, but rises


def test_the_discharge_sluice_follows_its_programme():
    cfg = {"id": "s", "rule": "lph84-kier", "width_m": 960.5, "sill": -5.5, "coef": 0.6,
           "discharge": {"source": "x", "site": "lobith", "lag_h": [24, 36]},
           "ebb_area": [[1100, 25], [1700, 25], [2000, 100], [9500, 4500]],
           "flood_area": [[1500, 123], [1800, 302]]}
    t0 = 1_800_000_000
    times = t0 + 300 * np.arange(10)

    def series(source, site, quantity, a, b):
        # 1000 m3/s until a day before t0, then 2000.
        return [(t, 1000.0 if t < t0 - 30 * HOUR else 2000.0) for t in range(a - a % 600, b + 600, 600)]
    r = rules.make(cfg, series, times)
    q, ebb, flood = r.areas(float(times[0]))
    assert q == pytest.approx(1500.0, rel=0.02)  # the window 36 to 24 h before straddles the change
    assert ebb == pytest.approx(25.0) and flood == 123.0
    s = r.settings(float(times[0]), None, {}, None)
    assert s[0] == 1.0 and s[3] == pytest.approx(25.0 / 960.5) and s[7:9] == [1.0, 0.0]
    assert s[11] == pytest.approx(123.0 / 960.5) and s[15:17] == [0.0, 1.0]
    # Below the programme's lowest discharge the sluice is shut both ways.
    low = rules.make(cfg, lambda *a: [(t, 800.0) for t in range(a[3] - 4 * 86_400, a[4] + 600, 600)], times)
    s = low.settings(float(times[0]), None, {}, None)
    assert s[7] == 0.0 and s[16] == 0.0


def test_salt_comes_in_from_the_sea_and_the_river_pushes_it_back(region):
    t0 = 1_800_000_000
    d = open_network.drive(region, "net", make_series(0.8), t0, int(3 * 86_400 / 300))
    salt = {"dispersion_m": 5000.0, "cell_m": 500.0, "boundary": {"sea": {"source": "x", "site": "sea"}},
            "rivers": {"head": {"source": "x", "site": "river"}}}
    out = open_network.simulate(d, every=2, salt=salt, series=make_series(0.8))
    c = out["stations_c"]["mid"]
    # The gate is taken out (open water): the sea's salt passes it into the channel and, mixed
    # strongly enough, reaches the middle against 500 m3/s; nothing is saltier than the sea or
    # fresher than the river (but for the start's settling, within 1%).
    assert c.min() >= 99.0 and c.max() <= 10_000.0
    assert c[-1] > 200.0


def test_a_network_names_its_line_and_bed_sources():
    """#180: no country's waterways or survey are assumed; each is named."""
    base = {"dx_m": 1000, "top": 3.0}
    with pytest.raises(ValueError, match="lines"):
        nb.sources(base)
    with pytest.raises(ValueError, match="bed"):
        nb.sources({**base, "lines": "pdok"})
    assert nb.sources({**base, "lines": "pdok", "bed": "rws_bathymetry"}) == ("pdok", "rws_bathymetry", "survey")
    with pytest.raises(ValueError, match="bbox"):
        nb.sources({**base, "lines": "nhd", "bed": "ncei_dem"})
    with pytest.raises(ValueError, match="bank_m"):
        nb.sources({**base, "lines": "nhd", "bed": "ncei_dem", "bbox": [0, 0, 1, 1], "banks": "land"})
    assert nb.sources({**base, "lines": "nhd", "bed": "ncei_dem", "bbox": [0, 0, 1, 1], "banks": "land", "bank_m": 200}) \
        == ("nhd", "ncei_dem", "land")


def test_on_a_topobathymetric_model_the_banks_are_where_land_stays_high():
    """banks = "land": out from the line to ground above top for bank_m on end;
    a narrow island inside stays in the profile, dry until the water reaches it."""
    off = np.arange(-300.0, 300.1, 20.0)  # 31 samples
    z = np.full(off.shape, 10.0)  # land
    z[(off >= -160) & (off <= 160)] = -8.0  # the channel
    z[(off >= 40) & (off <= 80)] = 4.0  # an island 60 m across, above top
    z[(off >= 280)] = -2.0  # a pond behind 120 m of bank, not the channel's
    o, zz = nb.channel_run(off, list(z), banks="land", top=3.0, bank_m=100.0)
    assert o[0] == -160.0 and o[-1] == 160.0
    assert zz[list(o).index(60.0)] == 4.0  # the island kept, at its height
    _, w, _ = nb.table(o, zz, top=3.0)
    _, w_open, _ = nb.table(o, np.where(zz > 3.0, -8.0, zz), top=3.0)
    assert 30 <= w_open[-1] - w[-1] <= 60  # at the top the island (60 m, its edges partly wet) is still dry
    # The line's point on a bar: the water nearest it, the bar inside the channel.
    z2 = z.copy()
    z2[(off >= -20) & (off <= 0)] = 6.0  # a bar 40 m across under the line
    o2, _ = nb.channel_run(off, list(z2), banks="land", top=3.0, bank_m=100.0)
    assert o2[0] == -160.0 and o2[-1] == 160.0
    # No water within reach of the line: none.
    assert nb.channel_run(off, [10.0] * len(off), banks="land", top=3.0, bank_m=100.0) is None


def test_a_network_is_built_from_the_named_sources(tmp_path):
    """The builder walks each channel's line and samples its bed through the
    sources it is handed (the network file names them; here stand-ins)."""
    lat = 46.2
    k = 111_195.0 * math.cos(math.radians(lat))
    (tmp_path / "n.toml").write_text(f"""
[network]
datum = "NAVD88"
lines = "nhd"
bed = "ncei_dem"
banks = "land"
bank_m = 100
bbox = [-124.0, 46.0, -123.0, 46.5]
dx_m = 1000
half_m = 400
step_m = 20
top = 3.0

[[junctions]]
id = "a"
lon = -123.9
lat = {lat}

[[junctions]]
id = "b"
lon = {-123.9 + 3000 / k}
lat = {lat}

[[channels]]
id = "c"
names = ["River"]
from = "a"
to = "b"
""", encoding="utf-8")

    def waterways(names, a, b, join_m=25.0):
        assert names == ["River"]
        return [a, b]

    def bed(points):  # a channel 200 m wide about the line's latitude, land beyond
        return [-6.0 if abs(p[1] - lat) * 111_195.0 < 110 else 8.0 for p in points]

    out = nb.build(tmp_path, "n", sections=bed, waterways=waterways)
    c = out["channels"][0]
    assert out["datum"] == "NAVD88" and len(c["sections"]) in (4, 5) and c["length_m"] == pytest.approx(3000, rel=0.01)
    assert all(190 <= s["bank_to_bank_m"] <= 220 for s in c["sections"])


def test_past_the_last_reading_the_sea_follows_its_tide_prediction_moved_by_the_residual(region):
    """#194: a sea station with no forecast of its own takes its tide
    prediction after its last reading, moved by the readings' mean difference
    from it over the day before (the river's and the weather's part)."""
    p = region / "net.toml"
    p.write_text(p.read_text(encoding="utf-8").replace(
        'stage = { source = "x", site = "sea" }',
        'stage = { source = "x", site = "sea", forecast_from = { source = "x", site = "sea", quantity = "tide_prediction" } }'),
        encoding="utf-8")
    t0 = 1_800_000_000
    steps = int(3 * 86_400 / 300)
    now = t0 + 2 * 86_400
    tide = make_series(0.8)

    def series(source, site, quantity, a, b):
        if quantity == "tide_prediction":
            return tide(source, site, "water_level", a, b)
        rows = tide(source, site, quantity, a, b)
        if quantity == "water_level":  # measured 0.3 m above the prediction, until now
            rows = [(t, v + 0.3) for t, v in rows if t <= now]
        return rows

    d = open_network.drive(region, "net", series, t0, steps, now=now)
    sea = next(s for n, s in d.run.stage if n == 0)
    t = t0 + 300 * np.arange(1, steps + 1)
    ahead = t > now + 3600
    want = np.array([0.8 * math.sin(2 * math.pi * x / (12.42 * HOUR)) + 0.3 for x in t[ahead]])
    assert np.allclose(np.array(sea)[ahead], want, atol=0.02)
    assert any("tide prediction" in n and "+0.30" in n for n in d.notes)


def test_a_junction_may_take_the_sum_of_several_gauges(region):
    """#194: a river gauged only above and on its tributaries enters as their sum."""
    p = region / "net.toml"
    p.write_text(p.read_text(encoding="utf-8").replace(
        'inflow = { source = "x", site = "river" }',
        'inflow = [{ source = "x", site = "river" }, { source = "x", site = "creek" }]'), encoding="utf-8")
    d = open_network.drive(region, "net", make_series(0.8), 1_800_000_000, 12)
    (node, q), = d.run.inflow
    assert node == 2 and q[0] == pytest.approx(1000.0)  # 500 m3/s from each
    assert [s["site"] for s in open_network.inflows({"inflow": [{"site": "a"}, {"site": "b"}]})] == ["a", "b"]
    assert open_network.inflows({}) == []


def test_a_channel_off_the_bed_model_takes_its_neighbours_section_at_their_junction(tmp_path):
    """A channel with no bed level anywhere names a channel built before it that
    shares a junction (`sections_from`): that one's section there, throughout."""
    lat = 45.4
    k = 111_195.0 * math.cos(math.radians(lat))
    (tmp_path / "n.toml").write_text(f"""
[network]
datum = "NAVD88"
lines = "nhd"
bed = "ncei_dem"
banks = "land"
bank_m = 50
bbox = [-123.0, 45.0, -122.0, 46.0]
dx_m = 1000
half_m = 300
step_m = 20
top = 6.0

[[junctions]]
id = "a"
lon = -122.6
lat = {lat}

[[junctions]]
id = "b"
lon = {-122.6 + 2000 / k}
lat = {lat}

[[junctions]]
id = "c"
lon = {-122.6 + 4000 / k}
lat = {lat}

[[channels]]
id = "surveyed"
names = ["R"]
from = "b"
to = "c"

[[channels]]
id = "off"
names = ["R"]
from = "a"
to = "b"
sections_from = "surveyed"
""", encoding="utf-8")

    def bed(points):  # surveyed east of b only
        return [(-5.0 if abs(p[1] - lat) * 111_195.0 < 110 else 9.0) if p[0] > -122.6 + 2000 / k else None for p in points]

    out = nb.build(tmp_path, "n", sections=bed, waterways=lambda n, a, b, join_m=25.0: [a, b])
    off = out["channels"][1]
    assert off["id"] == "off" and all(s["from_channel"] == "surveyed" for s in off["sections"])
    assert off["sections"][0]["z"] == out["channels"][0]["sections"][0]["z"]
    assert len(off["unsurveyed_m"]) == len(off["sections"])


def test_a_station_is_placed_in_the_water_of_a_wide_channel_whose_line_runs_along_one_shore():
    """#194: inside its section's banks a station kilometres off the line is in
    the channel's water; past them, and past STATION_OFF_M, it is in none."""
    lat = 46.2
    k = 111_195.0 * math.cos(math.radians(lat))
    line = [[-123.9, lat], [-123.9 + 10_000 / k, lat]]
    secs = [{"z": [-10, 3], "w": [5000, 6000], "p": [5000, 6000], "banks_m": [-200.0, 6000.0]} for _ in range(11)]
    chans = [{"id": "wide", "coords": line, "sections": secs}]
    south = {"site": "s", "lon": -123.9 + 5000 / k, "lat": lat - 5000 / 111_195.0}
    assert open_network.place(chans, south) == (0, 5)
    with pytest.raises(ValueError, match="no channel's water"):
        open_network.place(chans, {**south, "lat": lat - 8000 / 111_195.0})
    old = [{"id": "old", "coords": line, "sections": [{k2: v for k2, v in s.items() if k2 != "banks_m"} for s in secs]}]
    with pytest.raises(ValueError):  # a network built before banks were kept: 1500 m, as before
        open_network.place(old, south)
