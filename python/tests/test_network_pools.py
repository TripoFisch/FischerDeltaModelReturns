"""Pools beside an open-data network's channels (#153): the water measured
for each from the map's polygons, and the pool storing the tide and the salt
on its junction."""

from __future__ import annotations

import json
import math

import numpy as np
import pytest

from fdmr_adapters import top10nl
from fdmr_plugins import open_network
from fdmr_runner import network_build as nb

from test_open_network import make_series, region  # noqa: F401  (the fixture)

K = 111_195.0 * math.cos(math.radians(52.0))


def square(lon, lat, side_m):
    """A square ring, side_m on a side, its south-west corner at (lon, lat)."""
    dx, dy = side_m / K, side_m / 111_195.0
    return [[lon, lat], [lon + dx, lat], [lon + dx, lat + dy], [lon, lat + dy], [lon, lat]]


def feature(rings, functie="haven", tide="ja", name="H"):
    return {"type": "Feature", "geometry": {"type": "Polygon", "coordinates": rings},
            "properties": {"typewater": "waterloop", "functie": functie, "getijdeinvloed": tide, "naamnl": name}}


def test_basins_are_counted_by_their_centre_use_and_tide():
    hole = square(4.0005, 52.0005, 100.0)
    feats = [feature([square(4.0, 52.0, 1000.0), hole], name="with a hole"),
             feature([square(4.02, 52.0, 500.0)], tide="nee", name="untidal"),
             feature([square(4.03, 52.0, 500.0)], functie="overig", name="a creek"),
             feature([square(4.2, 52.0, 500.0)], name="outside")]
    page = {"features": feats, "links": []}
    got = top10nl.basins((3.99, 51.99, 4.1, 52.1), get=lambda url: page)
    assert [b["name"] for b in got] == ["with a hole"]
    assert got[0]["area_m2"] == pytest.approx(1000.0**2 - 100.0**2, rel=1e-3)
    both = top10nl.basins((3.99, 51.99, 4.1, 52.1), functions=("haven", "overig"), tidal=None, get=lambda url: page)
    assert sorted(b["name"] for b in both) == ["a creek", "untidal", "with a hole"]


def channel(cid, a, b, width):
    secs = [{"at_m": 0.0, "z": [-10.0, 3.0], "w": [width, width], "p": [width, width + 26.0], "bank_to_bank_m": width,
             "banks_m": [-width / 2, width / 2]}] * 3
    return {"id": cid, "from": a, "to": b, "length_m": 5000.0, "coords": [[4.0, 52.0], [4.0 + 5000.0 / K, 52.0]],
            "sections": secs}


def test_a_pool_leaves_out_the_channels_own_water_and_takes_its_bed_from_its_junction():
    cfg = {"network": {"basins": "top10nl"},
           "junctions": [{"id": "a"}, {"id": "b"}],
           "channels": [{"id": "c", "names": ["River"]}],
           "pools": [{"id": "port", "junction": "b", "bbox": [3.9, 51.9, 4.2, 52.1]}]}
    chans = [channel("c", "a", "b", 200.0)]
    found = [{"name": "Dock", "function": "haven", "lon": 4.03, "lat": 52.01, "area_m2": 3.0e5},
             {"name": "River", "function": "overig", "lon": 4.03, "lat": 52.02, "area_m2": 9.0e5},  # the channel's, by name
             {"name": None, "function": "haven", "lon": 4.03, "lat": 52.0, "area_m2": 5.0e4},  # inside its banks
             {"name": "River", "function": "haven", "lon": 4.03, "lat": 52.01, "area_m2": 1.0e5}]  # a basin of its name
    seen = {}

    def basins(bbox, functions, tidal, names):
        seen.update(functions=functions, tidal=tidal, names=names)
        return found
    (p,) = nb.pools(cfg, chans, basins)
    assert seen == {"functions": ("haven",), "tidal": True, "names": None}
    assert p["area_m2"] == 400_000 and p["left_in_channels"] == 2
    assert p["bed"] == pytest.approx(-10.0)  # the section's hydraulic depth at 0: a rectangle 10 m deep
    with pytest.raises(ValueError):
        nb.pools({**cfg, "pools": [{"id": "x", "junction": "nowhere", "bbox": [0, 0, 1, 1]}]}, chans, basins)


def with_pool(where, junction: str, area: float):
    cfg = (where / "net.toml").read_text(encoding="utf-8")
    cfg += f'\n[[pools]]\nid = "dock"\njunction = "{junction}"\nbbox = [0, 0, 1, 1]\nopening_m2 = 5000\n'
    (where / "net.toml").write_text(cfg, encoding="utf-8")
    built = json.loads((where / "net.json").read_text(encoding="utf-8"))
    built["pools"] = [{"id": "dock", "junction": junction, "area_m2": area, "bed": -8.0}]
    (where / "net.json").write_text(json.dumps(built), encoding="utf-8")


def test_a_pool_at_the_head_stores_the_tide_as_its_area_says(region):  # noqa: F811
    t0 = 1_800_000_000
    plain = open_network.simulate(open_network.drive(region, "net", make_series(0.8), t0, int(2 * 86_400 / 300)), every=1)
    with_pool(region, "head", 5.0e6)
    d = open_network.drive(region, "net", make_series(0.8), t0, int(2 * 86_400 / 300))
    assert d.first_gate == 1 and d.net.pool_names == ["dock"]
    out = open_network.simulate(d, every=1)
    z, q = out["pool_z"][:, 0], out["pool_q"][:, 0]
    k = slice(int(86_400 / 300), None)  # the second day, settled
    # Its level follows its junction's; its water changes by what its opening passes.
    head = d.net.node_ids.index("head")
    assert np.max(np.abs(z[k] - out["node_z"][k, head])) < 0.01
    dz = np.diff(z[k]) / 300.0
    q_mean = 0.6 * q[k][1:] + 0.4 * q[k][:-1]
    assert np.allclose(q_mean, 5.0e6 * dz, atol=1.0)
    # The tide fills it through the channel: the flow at the mouth swings more than without it.
    assert np.ptp(out["end_q"][k, 0, 0]) > np.ptp(plain["end_q"][k, 0, 0]) + 0.5 * np.ptp(q[k])


def test_salt_reaches_a_pool_at_the_sea_and_stays_between_the_rivers_and_the_seas(region):  # noqa: F811
    with_pool(region, "mouth", 2.0e6)
    t0 = 1_800_000_000
    d = open_network.drive(region, "net", make_series(0.8), t0, int(2 * 86_400 / 300))
    salt = {"cell_m": 1000.0, "dispersion_m": 3000.0, "boundary": {"sea": {"source": "x", "site": "sea"}},
            "rivers": {"head": {"value": 100.0}}}
    out = open_network.simulate(d, every=12, salt=salt, series=make_series(0.8))
    c = out["pool_c"][:, 0]
    assert c[-1] > 1000.0 and np.all((c >= 100.0 * (1 - 1e-4)) & (c <= 10_000.0 * (1 + 1e-4)))


def test_an_intakes_chloride_is_published_as_the_days_mean_and_the_forecasts_highest():
    from fdmr_runner import network_run

    now = 1_800_000_000
    t = np.arange(now - 2 * 86_400, now + 86_400 + 1, 900)
    c = np.where(t <= now, 100.0, 100.0 + (t - now) / 864.0)  # flat to now, then rising to 200
    cfg = {"intakes": [{"id": "a", "name": "A", "lon": 4.0, "lat": 52.0}]}
    (got,) = network_run.intakes(cfg, {"times": t, "intakes_c": {"a": c}}, now)
    assert got["chloride_day_mg_l"] == 100 and got["chloride_ahead_max_mg_l"] == 200


def test_the_kier_shuts_its_flood_opening_while_the_salt_limit_is_reached():
    """#195: the flood table's areas are maxima; the opening shuts while the
    salt at the limit's line is at or above its chloride."""
    from fdmr_plugins.open_network import rules

    cfg = {"id": "s", "rule": "lph84-kier", "width_m": 960.5, "sill": -5.5, "coef": 0.6,
           "discharge": {"source": "x", "site": "lobith"}, "ebb_area": [[1100, 25], [9500, 4500]],
           "flood_area": [[1500, 123], [1800, 302]], "salt_limit": {"chloride": 150, "at": [{"lon": 4.0, "lat": 52.0}]}}
    times = 1_800_000_000 + 300 * np.arange(4)
    r = rules.make(cfg, lambda *a: [(t, 1600.0) for t in range(a[3] - 86_400, a[4] + 600, 600)], times)
    t = float(times[1])
    assert r.settings(t, None, {}, None)[16] == 1.0  # no salt known (levels alone): the table's area
    r.observed = 120.0
    s = r.settings(t, None, {}, None)
    assert s[16] == 1.0 and s[11] == pytest.approx(123.0 / 960.5)
    r.observed = 150.0
    s = r.settings(t, None, {}, None)
    assert s[16] == 0.0 and s[7] == 1.0  # shut on the flood, still open on the ebb
    assert r.held_steps == 1


def test_a_gauged_withdrawal_takes_water_and_the_junctions_own_salt(region):  # noqa: F811
    cfg = (region / "net.toml").read_text(encoding="utf-8")
    old = 'inflow = { source = "x", site = "river" }'
    assert old in cfg
    cfg = cfg.replace(old, 'inflow = [{ source = "x", site = "river" }, { source = "x", site = "lock", scale = -1 }]')
    (region / "net.toml").write_text(cfg, encoding="utf-8")

    def series(source, site, quantity, t0, t1):
        if site == "lock":
            return [(t, 200.0) for t in range(t0 - t0 % 600, t1 + 600, 600)]
        return make_series(0.8)(source, site, quantity, t0, t1)
    d = open_network.drive(region, "net", series, 1_800_000_000, int(3 * 86_400 / 300))
    salt = {"cell_m": 1000.0, "dispersion_m": 3000.0, "boundary": {"sea": {"source": "x", "site": "sea"}},
            "rivers": {"head": {"value": 100.0}}}
    out = open_network.simulate(d, every=2, salt=salt, series=series)
    q_mouth = out["end_q"][-int(86_400 / 600):, 0, 0]
    assert q_mouth.mean() == pytest.approx(-300.0, rel=0.15)  # 500 in at the head, 200 of it taken out there
    c = out["stations_c"]["mid"]
    assert c.min() >= 99.0 and c.max() <= 10_000.0


def test_an_estuary_no_river_enters_starts_between_its_two_seas(tmp_path):
    """#195: a water between two set levels starts its salt between theirs,
    by distance, not at a river's that never reaches it."""
    lat = 52.0
    x = lambda m: 4.0 + m / K  # noqa: E731
    (tmp_path / "net.toml").write_text(f"""
[network]
datum = "NAP"
dx_m = 2000
dt_s = 300
theta = 0.6
manning = 0.025
top = 3.0

[[junctions]]
id = "a"
lon = {x(0)}
lat = {lat}
stage = {{ source = "x", site = "a" }}

[[junctions]]
id = "b"
lon = {x(20_000)}
lat = {lat}
stage = {{ source = "x", site = "b" }}

[[channels]]
id = "c"
names = ["C"]
from = "a"
to = "b"

[[stations]]
site = "quarter"
lon = {x(5_000)}
lat = {lat}
""", encoding="utf-8")
    from test_open_network import sections
    built = {"network": "net", "datum": "NAP", "junctions": {},
             "channels": [{"id": "c", "from": "a", "to": "b", "length_m": 20_000.0,
                           "coords": [[x(0), lat], [x(20_000), lat]], "sections": sections(-8.0, 300.0, 11)}]}
    (tmp_path / "net.json").write_text(json.dumps(built), encoding="utf-8")

    def series(source, site, quantity, t0, t1):
        ts = range(t0 - t0 % 600, t1 + 600, 600)
        if quantity == "chloride":
            return [(t, 16_000.0 if site == "a" else 8_000.0) for t in ts]
        return [(t, 0.0) for t in ts]
    d = open_network.drive(tmp_path, "net", series, 1_800_000_000, 2)
    salt = {"cell_m": 1000.0, "dispersion_m": 2000.0, "boundary": {"a": {"source": "x", "site": "a"},
                                                                    "b": {"source": "x", "site": "b"}}, "rivers": {}}
    out = open_network.simulate(d, every=1, salt=salt, series=series)
    # A quarter of the way from a: weights 1/5 km and 1/15 km, three quarters a's.
    assert out["stations_c"]["quarter"][0] == pytest.approx(0.75 * 16_000 + 0.25 * 8_000, rel=0.02)
