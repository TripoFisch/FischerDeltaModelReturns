"""A network built from open data, run from the store and published as a
network reach (fdmr_runner.network_run, #152)."""

from __future__ import annotations

import json
import math

import numpy as np
import pytest

import fdmr_py
from fdmr_runner import network_run
from fdmr_store import Store, Value

HOUR = 3600
DAY = 86_400


def test_salinity_from_chloride_is_knudsens():
    # Standard sea water: chlorinity 19.374 g/kg is salinity 35.0 (Knudsen's relation, ref:wooster1969).
    assert network_run.salinity_from_chloride(19_374.0) == pytest.approx(35.0, abs=0.001)
    assert network_run.salinity_from_chloride([0.0, 1000.0]).tolist() == pytest.approx([0.0, 1.80655])


@pytest.fixture
def region(tmp_path):
    """A channel 20 km long from the sea to a river, and a barrier in two
    halves of it, open but in storms, as a region with a network reach."""
    lat = 52.0
    k = 111_195.0 * math.cos(math.radians(lat))
    x = lambda m: 4.0 + m / k  # noqa: E731
    (tmp_path / "region.toml").write_text('''
id = "test"
name = "Test"
timezone = "Europe/Amsterdam"

[[reaches]]
id = "net"
name = "A tidal channel"
kind = "1d-tidal-network"
network = "net"
certainty = { solid_days = 2, floor = 0.2 }
''', encoding="utf-8")
    (tmp_path / "net.toml").write_text(f'''
[network]
datum = "NAP"
dx_m = 2000
dt_s = 300
theta = 0.6
manning = 0.025
top = 3.0

[salt]
cell_m = 500
dispersion_m = 3000
boundary = {{ sea = {{ source = "x", site = "sea" }} }}
rivers = {{ head = {{ value = 100 }} }}

[[junctions]]
id = "sea"
lon = {x(0)}
lat = {lat}
stage = {{ source = "x", site = "sea", forecast = true }}

[[junctions]]
id = "barrier"
lon = {x(5000)}
lat = {lat}

[[junctions]]
id = "barrier-inner"
lon = {x(5000)}
lat = {lat}

[[junctions]]
id = "head"
lon = {x(20_000)}
lat = {lat}
inflow = {{ source = "x", site = "river" }}

[[channels]]
id = "mouth"
names = ["C"]
from = "sea"
to = "barrier"

[[channels]]
id = "river"
names = ["C"]
from = "barrier-inner"
to = "head"

[[gates]]
id = "barrier"
from = "barrier-inner"
to = "barrier"
width_m = 300
sill = -8.0
coef = 1.0
rule = "close-at-level"
close_at = [{{ station = "mid", level = 2.5 }}]

[[stations]]
site = "mid"
lon = {x(12_000)}
lat = {lat}
''', encoding="utf-8")
    zs = [-8.0, -7.9, 3.0]
    sec = lambda m, length: [{"at_m": length * i / (m - 1), "z": zs, "w": [300.0] * 3, "p": [300.0, 300.2, 322.2],  # noqa: E731
                              "bank_to_bank_m": 300.0} for i in range(m)]
    built = {"network": "net", "datum": "NAP", "junctions": {}, "channels": [
        {"id": "mouth", "from": "sea", "to": "barrier", "length_m": 5000.0, "coords": [[x(0), lat], [x(5000), lat]], "sections": sec(4, 5000.0)},
        {"id": "river", "from": "barrier-inner", "to": "head", "length_m": 15000.0, "coords": [[x(5000), lat], [x(20_000), lat]],
         "sections": sec(9, 15000.0)}]}
    (tmp_path / "net.json").write_text(json.dumps(built), encoding="utf-8")
    return tmp_path


def fill(store: Store, t0: int, now: int, ahead: int) -> None:
    ts = range(t0, now + 1, 600)
    tide = lambda t: 0.8 * math.sin(2 * math.pi * t / (12.42 * HOUR))  # noqa: E731
    store.put_values("x", "sea", "water_level", "m", [Value(t=t, value=tide(t), qualifier="") for t in ts])
    store.put_values("x", "sea", "water_level_forecast", "m",
                     [Value(t=t, value=tide(t), qualifier="") for t in range(now, now + ahead + 1, 600)])
    store.put_values("x", "river", "discharge", "m3/s", [Value(t=t, value=500.0, qualifier="") for t in ts])
    store.put_values("x", "sea", "chloride", "mg/L", [Value(t=t, value=15_000.0, qualifier="") for t in ts])


def test_a_network_runs_from_the_store_and_publishes_a_reach(region, tmp_path):
    store = Store(str(tmp_path / "s.sqlite"))
    now = 1_800_000_000 // 900 * 900
    fill(store, now - 10 * DAY, now, DAY)  # a young store: ten days of readings, a day of forecast
    pub = network_run.run(region, store, tmp_path / "out")
    assert (tmp_path / "out" / "latest").resolve() == pub.resolve()
    e = json.loads((pub / "reach.json").read_text(encoding="utf-8"))
    assert e["kind"] == "1d-tidal-network" and e["network"] and e["elements"] == 2
    assert e["quality_fields"] == ["salinity", "ri_e", "depth"] and e["bed_fields"] == ["depth"]
    # Where the well-mixed assumption breaks (#181): checked, though this region's network declares no profile.
    assert e["vertical_checks"]["law"] == "estuarine-richardson" and e["vertical_checks"]["assumed"] == "none declared"
    # The store's ten days: the run starts at its first whole day, settles a week, and publishes the rest,
    # to the end of the sea's forecast.
    first = -(-(now - 10 * DAY) // DAY) * DAY  # the first whole day of readings
    assert e["time"]["step_s"] == 900 and e["time"]["start"].startswith("2027-01-13")
    assert len(e["certainty"]) == (now + DAY - (first + 7 * DAY)) // 900
    assert e["now"].startswith("2027-01-15") and min(e["certainty"]) >= 0.2  # inside the forecast: solid
    assert any(a["how"].startswith("river discharge: held at its last value (500 m3/s)") for a in e["assumptions"])
    g = json.loads((pub / "geometry" / "net.json").read_text(encoding="utf-8"))
    # The open barrier's two sides are one junction on the map; the sea's is where water leaves.
    ids = {n["name"]: n["id"] for n in g["nodes"]}
    assert set(ids) == {"sea", "barrier", "head"} and g["elements"][1]["up"] == ids["barrier"]
    assert {n["name"]: n.get("kind") for n in g["nodes"]} == {"sea": "stage_boundary", "barrier": None, "head": "flow_boundary"}
    assert g["elements"][0]["width_m"] == pytest.approx(300.0)
    # The barrier is listed at its junction, for the model editor (#177).
    assert g["gates"] == [{"name": "barrier", "node": ids["barrier"]}]
    day = e["time"]["days"][-2]
    _, _, n, _, steps, _, step, fields = fdmr_py.read_field_file(str(pub / "net" / f"{day}.fdf"))
    f = {name: np.array(v).reshape(steps, n) for name, _, v in fields}
    assert n == 2 and steps == 96 and step == 900
    assert f["flow_down"][:, 1].mean() == pytest.approx(-500.0, rel=0.1)  # the river's water, against the channel's sense (barrier to head)
    assert np.ptp(f["level"][:, 0]) > 1.0
    _, _, _, _, _, _, _, q = fdmr_py.read_field_file(str(pub / "net" / f"{day}.quality.fdf"))
    sal = np.array(dict((a, c) for a, _, c in q)["salinity"]).reshape(steps, n)
    assert sal[:, 0].max() > sal[:, 1].max() > 0.1  # salt in from the sea, less up the river
    ri = np.array(dict((a, c) for a, _, c in q)["ri_e"]).reshape(steps, n)
    assert np.isfinite(ri).all() and (ri >= 0).all()
    _, _, m, _, _, _, _, nf = fdmr_py.read_field_file(str(pub / "net" / f"{day}.nodes.fdf"))
    inflow = np.array(dict((a, c) for a, _, c in nf)["inflow"]).reshape(steps, m)
    assert m == 3 and inflow[:, [i for i, nd in enumerate(g["nodes"]) if nd["name"] == "head"][0]].mean() == pytest.approx(500.0)


def test_a_store_too_young_is_refused(region, tmp_path):
    store = Store(str(tmp_path / "s.sqlite"))
    now = 1_800_000_000 // 900 * 900
    fill(store, now - 5 * DAY, now, DAY)
    with pytest.raises(ValueError, match="too few"):
        network_run.run(region, store, tmp_path / "out")


def test_a_channels_own_values_reach_the_solver_and_the_salt(region):
    """#178: a channel's own Manning's n and dispersion factor (the region's parts.toml) in the solver's network."""
    from fdmr_plugins import open_network

    (region / "blocks").mkdir()
    (region / "blocks" / "net.toml").write_text('[block]\nid = "net"\ntype = "tidal-network"\ncontract = "0.1"\ndims = 1\n'
                                                'reach = "net"\n[block.laws]\nflow = "saint-venant-preissmann"\n', encoding="utf-8")
    (region / "parts.toml").write_text('[[part]]\nblock = "net"\nchannels = ["river"]\nmanning = { value = 0.04, source = "x" }\n'
                                       'dispersion_factor = { value = 2.5, source = "x" }\n', encoding="utf-8")
    now = 1_800_000_000 // 900 * 900

    def series(source, site, quantity, t0, t1):
        return [(t, 0.0 if quantity.startswith("water_level") else 500.0) for t in range(int(t0) - 3600, int(t1) + 7200, 600)]

    d = open_network.drive(region, "net", series, now - 86_400, 12, now=now)
    assert [c[3] for c in d.net.channels] == [0.025, 0.04] and d.dispersion_factor == [1.0, 2.5]
    assert any(n.startswith("channel river: its own dispersion_factor 2.5, manning 0.04") for n in d.notes)


def test_publication_clock_brackets_odd_quarters():
    times = np.arange(120, 1900 + 120, 120)
    x = np.column_stack([times, 2 * times])
    out = {"times": times, "ch_level": x, "end_q": x[:, :, None], "stations": {"a": times}}
    target = np.array([900, 1800])
    network_run._publish_grid(out, target)
    np.testing.assert_array_equal(out["times"], target)
    np.testing.assert_array_equal(out["ch_level"][:, 1], target * 2)
    np.testing.assert_array_equal(out["stations"]["a"], target)
    np.testing.assert_array_equal(out["end_q"][:, 0, 0], target)
    with pytest.raises(ValueError, match="bracket"):
        network_run._on_grid(times, np.array([900, 2700]), x)
