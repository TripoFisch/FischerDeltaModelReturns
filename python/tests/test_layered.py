"""The layered block carved out of a network and coupled to it
(fdmr_plugins.layered, #179), on a made-up network."""

import numpy as np
import pytest

from fdmr_plugins import layered

fdmr_py = pytest.importorskip("fdmr_py")
if not hasattr(fdmr_py, "Layered"):
    pytest.skip("fdmr_py built without the layered feature", allow_module_level=True)


def section(bed: float, width: float) -> dict:
    return {"z": [bed, bed + 30.0], "w": [width, width], "p": [width, width + 60.0]}


def chan(cid: str, a: str, b: str, length: float, lon0: float, lon1: float, bed: float = -15.0) -> dict:
    n = 5
    return {"id": cid, "from": a, "to": b, "length_m": length,
            "coords": [[lon0, 52.0], [lon1, 52.0]],
            "sections": [dict(section(bed, 300.0), at_m=length * i / (n - 1)) for i in range(n)]}


BUILT = {"channels": [
    chan("mouth", "sea", "gate", 2000.0, 4.00, 4.03),
    chan("lower", "gate-inner", "split", 4000.0, 4.03, 4.09),
    chan("east", "split", "town", 4000.0, 4.09, 4.15, bed=-10.0),
    chan("south", "split", "river", 3000.0, 4.09, 4.13, bed=-8.0),
]}


def test_carving_joins_channels_and_makes_a_junction_and_ports():
    c = layered.carve(BUILT, ["mouth", "lower", "east", "south"], {"sea", "town", "river"}, dx=500.0,
                      same={"gate-inner": "gate"})
    channel_cells = sum(len(v) for v in c.channel_cells.values())
    assert channel_cells == 4 + 8 + 8 + 6
    assert len(c.cells) == channel_cells + 1  # the junction where three channels meet
    assert sorted(c.ports) == ["river", "sea", "town"]
    ports_on_faces = sorted(-f[i] - 1 for f in c.faces for i in (0, 1) if f[i] < 0)
    assert ports_on_faces == [0, 1, 2]
    # The open gate joins the mouth to the lower channel by one face, momentum carried across.
    last_mouth, first_lower = c.channel_cells["mouth"][-1][0], c.channel_cells["lower"][0][0]
    across = [k for k, f in enumerate(c.faces) if f[0] == last_mouth and f[1] == first_lower]
    assert len(across) == 1 and c.faces[across[0]][4] >= 0 and c.faces[across[0]][5] >= 0
    # Every face runs east here.
    assert all(abs(f[3] - 90.0) < 1.0 for f in c.faces)
    with pytest.raises(ValueError):
        layered.carve(BUILT, ["mouth"], {"sea"}, dx=500.0)  # the gate's side neither outside nor joined


def test_a_level_below_an_interface_lies_in_the_layer_under_it():
    levels = [0.5, -3.0, -7.0, -7.0]  # the lowest layer empty
    assert layered.layer_at(levels, -1.0) == 0
    assert layered.layer_at(levels, -5.0) == 1
    assert layered.layer_at(levels, -9.0) == 1  # below the bed: the lowest layer holding water
    assert layered.layer_at(levels, 2.0) == 0


def block(layers: int = 2, mixing: bool = True):
    c = layered.carve(BUILT, ["mouth", "lower", "east", "south"], {"sea", "town", "river"}, dx=500.0,
                      same={"gate-inner": "gate"})
    mix = {"entrainment": 1e-4, "exchange": 1e-5} if mixing else {}
    return c, fdmr_py.Layered(c.cells, c.faces, len(c.ports), layers=layers, **mix)


def test_the_carved_block_holds_still_water_still():
    # No mixing: exchange alone would change a thin lower layer's salt faster
    # than a thick one's, and the water would rightly move.
    c, b = block(3, mixing=False)
    b.set_still(0.0, [-3.0, -8.0], [1.0, 10.0, 30.0])
    v0, s0 = b.totals()
    still = [("level", 0.0, [-3.0, -8.0], [1.0, 10.0, 30.0])] * 3
    b.advance(3600.0, still, still, (0.0, 0.0), (0.0, 0.0))
    assert max(abs(q) for f in b.flows() for q in f) < 1e-6
    v1, s1 = b.totals()
    assert abs(v1 - v0) < 1e-6 * v0 and abs(s1 - s0) < 1e-6 * s0


class Pond:
    """A network reduced to two nodes, each a pond of a set area: its level
    rises with what flows in. With save and restore, as the solver's."""

    def __init__(self, area: float):
        self.area, self.z, self.saved = area, [0.0, 0.0], None
        self.taken = 0.0

    def save(self):
        self.saved = (list(self.z), self.taken)

    def restore(self):
        self.z, self.taken = list(self.saved[0]), self.saved[1]

    def step(self, params, inflow):
        for nd, q in inflow:
            self.z[nd] += q * 300.0 / self.area
            self.taken += q * 300.0

    def node_levels(self):
        return list(self.z)


def test_coupled_ports_pass_the_water_the_network_takes():
    # The sea rises and falls; two landward ports open onto ponds the block
    # fills and drains. What the block passed and what the ponds took agree
    # over the run, the last step's difference carried.
    c, b = block(2)
    b.set_still(0.0, [-6.0], [0.5, 25.0])
    pond = Pond(2e6)
    nodes = {p: k for k, p in enumerate(i for i, n in enumerate(c.ports) if n != "sea")}
    sea_port = c.ports.index("sea")
    cp = layered.Coupled(pond, b, nodes, 300.0, 2)
    passed = 0.0
    z = pond.node_levels()
    for i in range(48):
        ta, tb = 0.6 * np.sin(i / 24 * np.pi), 0.6 * np.sin((i + 1) / 24 * np.pi)
        sea = (("level", ta, [-6.0], [0.5, 25.0]), ("level", tb, [-6.0], [0.5, 25.0]))
        totals, z, _ = cp.step([], z, [sea], (3.0, 0.0), (3.0, 0.0), {p: 0.3 for p in nodes})
        passed += sum(totals[p][1] - totals[p][0] for p in nodes)
        assert sea_port not in nodes
    carried = sum(cp.carry.values())
    assert abs(passed - (pond.taken + carried)) < 1e-6 * max(abs(passed), 1.0)
    assert abs(carried) < 0.05 * max(abs(pond.taken), 1.0)
    assert np.mean(cp.iterations) <= cp.max_iter
