"""Channel and land must use the same signed constituent transfers."""

import numpy as np
import pytest

from fdmr_plugins.dsm2 import qual_driver as qd
from fdmr_plugins.transport import Network, Transport, Water
from fdmr_plugins.transport.assimilate import snapshot
from fdmr_plugins.transport.state import State


def closed_ports(volume=10., *, external=False):
    """One store joins two different nodes, through three reversible ports.

    Positive drain/seepage and negative diversion coexist, then all reverse.
    The full land return volume exceeds its store; it must share one limit.
    Optional non-land inflow/outflow belongs to the exterior control volume.
    """
    dt = 60
    q = np.array([1., 1., -1., 2.5, -.75, 0., 1.])
    net = Network(2, [0], [1], [100.], [0.], cell_length=50.)
    names = ["dicu_drain_77", "dicu_div_77", "dicu_seep_77"]
    at = [0, 1, 0]
    flows = np.column_stack((.8*q, -q, .2*q))
    through = q.copy()
    if external:
        names += ["outside_source", "outside_sink"]
        at += [0, 1]
        flows = np.column_stack((flows, np.full(len(q), .1), np.full(len(q), -.1)))
        through += .1
    water = State(1000, dt, np.repeat(through[:, None, None], 2, axis=2),
                  np.full((len(q), 1), volume), np.zeros((len(q), 0)),
                  np.zeros((len(q), 0)), flows)
    grid = qd.Grid(net, [101, 202], [10], [], names, np.array(at), np.zeros(len(at), bool), [],
                   np.array([100.])/.3048, water.t0, dt)
    source = qd.Sources({"dicu_drain_77": np.full(len(q), 10.),
                         "dicu_div_77": np.full(len(q), 7.),
                         "dicu_seep_77": np.full(len(q), 30.),
                         "outside_source": np.arange(len(q))*5.}, {}, [])
    return water, source, grid


def test_node_integral_matches_removed_inventory_and_uses_all_substeps():
    net = Network(2, [0], [1], [100.], [0.], cell_length=50.)
    tr = Transport(net, np.array([10.]), conc=100., scheme="upwind")
    before = tr.mass()
    w = Water(60., np.array([10.]), np.array([[1., 1.]]), node_inflow=np.array([1., 0.]),
              node_load=np.zeros(2), node_outflow=np.array([0., 1.]))
    assert tr.step(w) > 1
    integral = tr.node_concentration_time[1]
    assert integral == pytest.approx(before - tr.mass(), abs=1e-10)
    assert integral == pytest.approx(tr.out, abs=1e-10)
    assert integral != pytest.approx(100.*60.)
    assert integral != pytest.approx(tr.cn[1]*60.)
    saved = snapshot(tr)
    tr.step(w)
    assert saved.node_concentration_time[1] == integral


@pytest.mark.parametrize("volume", [10., 10000.])
@pytest.mark.parametrize("external", [False, True])
def test_signed_actual_port_transfers_close_combined_inventory(volume, external):
    water, src, grid = closed_ports(volume, external=external)
    kept = []
    def record(r, tr, *_):
        model = tr._land_restart.model
        kept.append((r, tr.mass(), model.s.copy(), model.taken.copy(), model.returned.copy()))
    _, _, tr, check = qd.run(water, src, grid, 0, 6, [], 100., land="soil-store", stores={77: 20.},
                             every=1, tally=record)
    assert abs(check["land_exchange_mismatch"]) < 1e-8
    assert abs(check["land_salt_unaccounted"]) < 1e-8
    assert abs(check["combined_unaccounted"]) < 1e-7
    assert check["land_salt_taken"] == pytest.approx(check["land_network_taken"])
    assert check["land_salt_returned"] == pytest.approx(check["land_network_returned"])
    # The combined returning ports empty only the store's original inventory.
    assert kept[0][4][0] == pytest.approx(20.*10., abs=1e-10)
    assert all((row[2] >= 0).all() for row in kept)
    if not external:
        assert check["external_in_excluding_land"] == pytest.approx(0., abs=1e-8)
        assert check["external_out_excluding_land"] == pytest.approx(0., abs=1e-8)
        for _, channel_mass, soil_mass, _, _ in kept:
            assert channel_mass + soil_mass.sum() == pytest.approx(volume*100.+20.*10., abs=1e-7)
    else:
        assert check["external_in_excluding_land"] == pytest.approx(.1*60.*sum(src.conc["outside_source"][1:]))
        assert check["external_out_excluding_land"] > 0
    assert tr.substeps > 1 if volume == 10. else tr.substeps == 1


def test_legacy_separate_budgets_can_close_while_combined_budget_fails():
    water, src, grid = closed_ports()
    _, _, _, old = qd.run(water, src, grid, 0, 6, [], 100., land="soil-store", stores={77: 20.},
                          land_exchange="legacy-lagged")
    assert abs(old["unaccounted"]) < 1e-8
    assert abs(old["land_salt_unaccounted"]) < 1e-8
    assert abs(old["combined_unaccounted"]) > 1
    assert old["combined_unaccounted"] == pytest.approx(old["land_exchange_mismatch"], abs=1e-8)


def test_analysis_and_land_sources_are_separate_combined_budget_terms():
    water, src, grid = closed_ports(external=True)
    added = []
    def analysis(r, tr):
        if r == 3:
            before = tr.mass()
            tr.c += 10.
            increment = tr.mass() - before
            tr.added += increment
            added.append(increment)
    _, _, _, check = qd.run(water, src, grid, 0, 6, [], 100., land="soil-store+test", stores={77: 20.},
                            sources={77: .25}, assimilate=analysis, concentration_unit="uS/cm")
    assert check["assimilated"] == pytest.approx(sum(added))
    assert check["land_salt_added"] == pytest.approx(6*60*.25)
    assert abs(check["combined_unaccounted"]) < 1e-7


def test_combined_ledger_and_port_state_survive_split_but_modes_cannot_swap():
    water, src, grid = closed_ports(external=True)
    kwargs = dict(land="soil-store", stores={77: 20.}, every=1)
    _, _, whole, check = qd.run(water, src, grid, 0, 6, [], 100., **kwargs)
    _, _, part, head = qd.run(water, src, grid, 0, 3, [], 100., **kwargs)
    with pytest.raises(ValueError, match="exchange"):
        qd.run(water, src, grid, 3, 6, [], start=snapshot(part), land_exchange="legacy-lagged", **kwargs)
    _, _, resumed, tail = qd.run(water, src, grid, 3, 6, [], start=snapshot(part), **kwargs)
    np.testing.assert_array_equal(resumed.c, whole.c)
    np.testing.assert_array_equal(resumed._land_restart.model.s, whole._land_restart.model.s)
    for key in ("land_network_taken", "land_network_returned", "external_in_excluding_land",
                "external_out_excluding_land", "land_salt_taken", "land_salt_returned"):
        assert head[key]+tail[key] == pytest.approx(check[key], abs=1e-8)
    assert abs(tail["combined_unaccounted"]) < 1e-7


def test_prescribed_drains_are_independent_of_the_exchange_comparator():
    water, src, grid = closed_ports(external=True)
    a = qd.run(water, src, grid, 0, 6, [("point", 0, 50.)], 100., every=1)
    b = qd.run(water, src, grid, 0, 6, [("point", 0, 50.)], 100., every=1, land_exchange="legacy-lagged")
    np.testing.assert_array_equal(a[1], b[1])
    np.testing.assert_array_equal(a[2].c, b[2].c)
    assert a[3] == b[3]
