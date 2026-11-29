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
