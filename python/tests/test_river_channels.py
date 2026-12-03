"""Rivers carried into the network as channels of our solver (#175), and
3DEP's ground asked for on cells square in degrees (#164)."""

import io
import json
import urllib.parse
from pathlib import Path

import numpy as np
import pytest

from fdmr_adapters import usgs3dep
from fdmr_plugins import tidal_network
from fdmr_runner import river_channels


def test_3dep_is_asked_on_square_cells_and_comes_back_in_place():
    """The service keeps its pixels square in degrees (it widens a box asked
    for on other cells): every image asked for has square cells, and the grid
    handed back has each cell's own latitude."""
    import tifffile

    asked = []

    def get(url, timeout=None):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
        w, s, e, n = (float(v) for v in q["bbox"][0].split(","))
        nx, ny = (int(v) for v in q["size"][0].split(","))
        asked.append(((e - w) / nx, (n - s) / ny))
        lat = n - (np.arange(ny) + 0.5) * (n - s) / ny
        lon = w + (np.arange(nx) + 0.5) * (e - w) / nx
        img = (lat[:, None] * 100.0 + 0.0 * lon[None, :]).astype(np.float32)  # each cell: its latitude, x100
        buf = io.BytesIO()
        tifffile.imwrite(buf, img)
        return buf.getvalue()

    dlat = 0.0001
    dlon = dlat / np.cos(np.radians(38.2))
    north, west = 38.3, -121.5
    nx, ny = 40, 1700  # taller than a tile: asked for in pieces
    z = usgs3dep.grid((west, north - ny * dlat, west + nx * dlon, north), (dlon, dlat), get=get)
    assert z.shape == (ny, nx)
    assert all(abs(a - b) < 1e-12 for a, b in asked) and len(asked) > 1
    lat = north - (np.arange(ny) + 0.5) * dlat
    assert np.allclose(z[:, 7], lat * 100.0, atol=1e-3)


def test_a_section_takes_ground_behind_a_bank_only_once_over_it():
    """A channel 20 m wide and 3 m deep in a floodplain 3 m over its bed,
    a levee 5 m over the bed 100 m off on one side and low ground beyond it."""
    off = np.arange(-400.0, 400.1, 5.0)
    z = np.full(off.shape, 3.0)
    z[np.abs(off) <= 10] = 0.0
    z[(off >= 100) & (off < 110)] = 5.0  # the levee
    z[off >= 110] = 1.0  # ground behind it, lower than the floodplain
    sec = river_channels.section(off, z, np.ones(off.shape, bool), depth=6.0, levels=25)
    zs, ws = np.array(sec["z"]), np.array(sec["w"])
    assert sec["bed"] == 0.0 and ws[0] == 0.0
    w = lambda lv: float(np.interp(lv, zs, ws))  # noqa: E731
    assert 15 <= w(2.0) <= 25, w(2.0)  # the channel
    assert 450 <= w(4.0) <= 520, w(4.0)  # its floodplain, out to the levee and to the far side
    assert w(5.75) > 700, w(5.75)  # over the levee, the ground behind it
    # Ground that is not this point's is not taken.
    own = off <= 50
    sec2 = river_channels.section(off, z, own, depth=6.0, levels=25)
    assert np.interp(4.0, sec2["z"], sec2["w"]) < 460


def _prism(bed, width=40.0, depth=8.0):
    return {"bed": bed, "z": [bed, bed + depth], "w": [width, width], "p": [width, width + 2 * depth]}


def test_cosumnes_low_flow_starts_in_balance_and_keeps_its_water():
    """The #227 replay's upstream river dried at its first 300-second step.
    Hold the real built river's inflow and mouth stage for a day: a steady
    start must stay steady, without borrowing water or changing the flow."""
    river = json.loads((Path(__file__).resolve().parents[2] /
                        "regions/sf-bay-delta/river_channels/cosumnes.json").read_text())
    q, stage, steps = 2.288001291049758, 1.458747151565552, 288
    sec = ([-6., 6.], [60., 60.], [60., 72.])
    net = tidal_network.Network(2, [(0, 1, 2000., .03, [sec] * 3)], [], [], [446, 999], [1], [], [])
    run = tidal_network.Run(0, 300., steps, .6, [(1, [stage] * steps)], [(0, [q] * steps)], [],
                            ([stage, stage], [([stage] * 3, [q] * 3)], []))
    tidal_network.add_river(net, run, river)
    # Isolate the added river; the original channel only supplied its surveyed mouth section.
    ids = list(dict.fromkeys(n for c in net.channels[1:] for n in c[:2]))
    channels = [(ids.index(c[0]), ids.index(c[1]), *c[2:]) for c in net.channels[1:]]
    isolated = tidal_network.Network(len(ids), channels, [], [], ids, net.channel_ids[1:], [], [])
    init = ([run.initial[0][n] for n in ids], run.initial[1][1:], [])
    trial = tidal_network.Run(0, 300., steps, .6, [(ids.index(0), [stage] * steps)], [(0, [q] * steps)], [], init)
    _, flow, _, points = tidal_network.simulate(isolated, trial, points=True)
    np.testing.assert_allclose(flow, q, atol=1e-7, rtol=0)
    np.testing.assert_allclose(points.volume, np.broadcast_to(points.volume[0], points.volume.shape), atol=1e-5, rtol=0)
    assert run.initial[0][0] == stage and run.initial[1][-1][0][-1] == stage


def test_steady_start_respects_backwater_and_rejects_a_dry_mouth():
    sections = [([bed, bed + 10.], [20., 20.], [20., 40.]) for bed in [1., .5, 0.]]
    low = tidal_network.steady_levels(sections, [1000., 1000.], 3., .035, 1.5)
    high = tidal_network.steady_levels(sections, [1000., 1000.], 3., .035, 3.)
    assert low[-1] == 1.5 and high[-1] == 3.
    assert all(a > b for a, b in zip(high, low))
    assert all(z > sec[0][0] for z, sec in zip(low, sections))
    with pytest.raises(ValueError, match="downstream stage"):
        tidal_network.steady_levels(sections, [1000., 1000.], 3., .035, 0.)


def test_a_river_carries_its_inflow_into_the_network_later_and_whole():
    """A channel with a level held at its far end and an inflow at its near
    node; a river of 20 km is added at that node. The inflow, stepped up,
    reaches the network through the river: later, and in full once the river is full."""
    sec = ([-6.0, 6.0], [60.0, 60.0], [60.0, 72.0])
    net = tidal_network.Network(2, [(0, 1, 2000.0, 0.03, [sec] * 5)], [], [], [10, 20], [1], [], [])
    steps, dt = 288, 300.0
    q = [5.0] * 24 + [50.0] * (steps - 24)
    run = tidal_network.Run(0, dt, steps, 0.6, [(1, [0.0] * steps)], [(0, q)], [],
                            ([0.0, 0.0], [([0.0] * 5, [5.0] * 5)], []))
    beds = np.linspace(7.0, -3.0, 21)
    pts = [_prism(float(b)) for b in beds]
    river = {"reach": "test", "node": 10, "manning": 0.035, "assumptions": ["test river"],
             "reaches": [{"to": "gauge", "length_m": 12000.0, "points": pts[:13]},
                         {"to": None, "length_m": 8000.0, "points": pts[12:]}]}
    notes = tidal_network.add_river(net, run, river)
    assert net.nodes == 4 and run.inflow[0][0] == 2 and "test river" in notes
    assert net.node_ids[3] == ("river", "test", "gauge") and len(net.channels) == 3
    z, qq, _ = tidal_network.simulate(net, run)
    into = qq[:, 2, 1]  # the river's flow at the network's node
    assert z[-1, 3] > z[-1, 0], "the gauge's level stands above the node's"
    assert into[30] < 0.5 * 50.0, "the step has not yet come down the river"
    assert abs(into[-1] - 50.0) < 2.0, into[-1]
    # Its water: over the run, what came in less what reached the node is what the river came to hold more.
    held = np.sum(np.array(q[1:]) - into[1:]) * dt
    assert held > 0 and np.all(np.isfinite(z))


def test_tidal_points_take_the_networks_section_below_their_ground():
    """3DEP reads tidal water as its surface: those points, and the first
    above them, take the network's own section at the node below it."""
    sec = ([-6.0, 6.0], [60.0, 60.0], [60.0, 72.0])
    net = tidal_network.Network(2, [(0, 1, 2000.0, 0.03, [sec] * 5)], [], [], [10, 20], [1], [], [])
    run = tidal_network.Run(0, 300.0, 4, 0.6, [(1, [0.0] * 4)], [(0, [5.0] * 4)], [],
                            ([0.0, 0.0], [([0.0] * 5, [5.0] * 5)], []))
    beds = [6.0, 5.0, 4.0, 3.0, 1.2, 1.2]
    river = {"reach": "test", "node": 10, "manning": 0.035, "assumptions": [], "tide_m": 1.5,
             "reaches": [{"to": None, "length_m": 5000.0, "points": [_prism(b) for b in beds]}]}
    notes = tidal_network.add_river(net, run, river)
    secs = net.channels[-1][4]
    assert [s[0][0] for s in secs] == [6.0, 5.0, 4.0, -6.0, -6.0, -6.0]
    assert any("3 points" in n for n in notes)
