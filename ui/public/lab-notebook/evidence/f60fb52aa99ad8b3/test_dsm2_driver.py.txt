"""The DSM2 driver (#126): DWR's inputs read as HYDRO's input system reads
them (layers, removals, child tables, order), HYDRO's virtual
cross-sections built from DWR's layers, and the network, forcing and start
in SI and UTC (fdmr_plugins.dsm2.driver, fdmr_plugins.dsm2.sections).

Checked against a live run's HYDRO tidefile on 29 Nov 2026 (every table and
all 243,915 virtual cross-section rows; tools/validation/solver/driver_126.py);
these tests hold the rules on small cases worked by hand."""

import numpy as np
import pytest

pytest.importorskip("fdmr_py")  # fdmr_plugins.dsm2.fields needs the bindings

from fdmr_plugins.dsm2 import driver, sections  # noqa: E402
from fdmr_plugins.dsm2.dss import PST  # noqa: E402
from fdmr_plugins.dsm2.network import CFS, FT  # noqa: E402

T0 = 1_785_571_200  # 01AUG2026 0000 PST, UTC seconds


def write(folder, name, text):
    p = folder / name
    p.write_text(text.strip() + "\n", encoding="utf-8")
    return p


def rect(chan, dist, width, bottom=-10.0, top=10.0):
    """XSECT_LAYER rows of a rectangular section."""
    return [(chan, dist, bottom, 0.0, width, width), (chan, dist, top, width * (top - bottom), width, width + 2 * (top - bottom))]


def layer_lines(rows):
    return "\n".join(f"{c} {d} {e} {a} {w} {p}" for c, d, e, a, w, p in rows)


@pytest.fixture
def study(tmp_path):
    """Two channels in a line, 1 -> 2 -> 3, a gate at channel 2's lower end,
    a reservoir off node 2 with a gate of its own and an opening, the tide at
    node 3, a river at node 1, and a diversion a rule may set."""
    write(tmp_path, "config.inp", """
ENVVAR
NAME VALUE
VER  V1
TS   series.dss
END""")
    layers = rect(1, 0.0, 100.0) + rect(1, 1.0, 100.0) + rect(2, 0.5, 200.0)
    write(tmp_path, "grid.inp", f"""
CHANNEL
CHAN_NO LENGTH MANNING DISPERSION UPNODE DOWNNODE DX
1 10000 0.03 360 1 2 5000
2 4000  0.02 360 2 3 5000
END
XSECT_LAYER
CHAN_NO DIST ELEV AREA WIDTH WET_PERIM
{layer_lines(layers)}
END
RESERVOIR
NAME AREA BOT_ELEV
pond 1 -5
END
RESERVOIR_VOL
RES_NAME ELEV AREA
pond -5 0
pond 0 10
pond 5 12
END
RESERVOIR_CONNECTION
RES_NAME NODE COEF_IN COEF_OUT
pond 2 1000 900
END
GATE
NAME FROM_OBJ FROM_IDENTIFIER TO_NODE
g1 channel 2 3
pg reservoir pond 1
END
GATE_WEIR_DEVICE
GATE_NAME DEVICE NDUPLICATE WIDTH ELEV HEIGHT CF_FROM_NODE CF_TO_NODE DEFAULT_OP
g1 weir 1 50 -8 9999 0.8 0.7 gate_open
pg weir 2 20 -3 9999 1 1 unidir_from_node
END""")
    write(tmp_path, "ic.inp", """
CHANNEL_IC
CHAN_NO DISTANCE STAGE FLOW
1 0 2.0 100
1 length 1.0 50
2 0 1.0 50
2 length 0.5 40
END
RESERVOIR_IC
RES_NAME STAGE
pond 1.5
END""")
    write(tmp_path, "flows.inp", """
BOUNDARY_FLOW
NAME NODE SIGN FILLIN FILE PATH
river 1 1 last ${TS} /A/RIVER/FLOW//15MIN/${VER}/
END
SOURCE_FLOW
NAME NODE SIGN FILLIN FILE PATH
div 2 -1 last ${TS} /A/DIV/FLOW//1DAY/${VER}/
gone 2 1 last ${TS} /A/GONE/FLOW//15MIN/${VER}/
END
SOURCE_FLOW_RESERVOIR
NAME RES_NAME SIGN FILLIN FILE PATH
pump pond -1 last constant 10
END
BOUNDARY_STAGE
NAME NODE FILLIN FILE PATH
tide 3 linear ${TS} /A/TIDE/STAGE//15MIN/${VER}/
END""")
    write(tmp_path, "later.inp", """
SOURCE_FLOW
NAME NODE SIGN FILLIN FILE PATH
^gone 2 1 last ${TS} /A/GONE/FLOW//15MIN/${VER}/
END""")
    write(tmp_path, "rules.inp", """
OPERATING_RULE
NAME ACTION TRIGGER
shut "SET ext_flow(name=div) TO 0.0" FALSE
END
OPRULE_TIME_SERIES
NAME FILLIN FILE PATH
pos last constant 1
END""")
    return write(tmp_path, "hydro.inp", """
CONFIGURATION
config.inp
END
SCALAR
NAME VALUE
hydro_time_step 5min
theta 0.6
levee_slope 0.33
END
GRID
grid.inp
END
INITIAL_CONDITION
ic.inp
END
HYDRO_TIME_SERIES
flows.inp
later.inp
END
OPERATION
rules.inp
END""")


class Reader:
    """A DSS file of regular series made of functions of time (UTC s)."""

    def __init__(self, units="CFS"):
        self.series = {
            "/A/RIVER/FLOW//15MIN/V1/": (lambda t: 100.0 + (t - T0) / 900.0, "CFS", "INST-VAL", 900),
            "/A/DIV/FLOW//1DAY/V1/": (lambda t: 7.0, units, "PER-AVER", 86_400),
            "/A/TIDE/STAGE//15MIN/V1/": (lambda t: 3.0 * np.sin((t - T0) / 3600.0), "FEET", "INST-VAL", 900),
        }

    def read(self, file, path, start, n):
        f, u, kind, iv = self.series[path]
        return [f(start + iv * k) for k in range(n)], u, kind


def test_layers_removals_and_order(study):
    inputs = driver.read(study)
    names = [r["NAME"] for r in inputs.rows("SOURCE_FLOW")]
    assert names == ["div"]  # "gone" removed by the later file's ^ row
    assert [r["CHAN_NO"] for r in inputs.rows("CHANNEL")] == ["1", "2"]
    assert inputs.rows("BOUNDARY_FLOW")[0]["PATH"] == "/A/RIVER/FLOW//15MIN/V1/"  # settings filled in
    assert [p.name for p in inputs.files][:2] == ["hydro.inp", "config.inp"]


def test_a_later_file_outranks_an_earlier_and_the_main_file_all(tmp_path):
    write(tmp_path, "a.inp", "CHANNEL\nCHAN_NO LENGTH MANNING DISPERSION UPNODE DOWNNODE DX\n1 100 0.03 1 1 2 50\nEND\n"
          "XSECT_LAYER\nCHAN_NO DIST ELEV AREA WIDTH WET_PERIM\n1 0 -1 0 5 5\nEND")
    write(tmp_path, "b.inp", "CHANNEL\nCHAN_NO LENGTH MANNING DISPERSION UPNODE DOWNNODE DX\n1 200 0.02 1 1 2 50\nEND\n"
          "XSECT_LAYER\nCHAN_NO DIST ELEV AREA WIDTH WET_PERIM\n1 0.5 -2 0 9 9\nEND")
    main = write(tmp_path, "hydro.inp", "GRID\na.inp\nb.inp\nEND")
    inputs = driver.read(main)
    assert inputs.rows("CHANNEL")[0]["LENGTH"] == "200"
    # A child table's rows come from the kept parent's layer only.
    assert [r["DIST"] for r in inputs.rows("XSECT_LAYER")] == ["0.5"]
    write(tmp_path, "hydro.inp", "GRID\na.inp\nb.inp\nEND\nCHANNEL\nCHAN_NO LENGTH MANNING DISPERSION UPNODE DOWNNODE DX\n"
          "1 300 0.01 1 1 2 50\nEND")
    inputs = driver.read(main)
    assert inputs.rows("CHANNEL")[0]["LENGTH"] == "300"
    assert inputs.rows("XSECT_LAYER") == []


def test_unread_tables_are_refused(tmp_path):
    main = write(tmp_path, "hydro.inp", "TRANSFER\nNAME FROM_OBJ FROM_IDENTIFIER TO_OBJ TO_IDENTIFIER\nt node 1 node 2\nEND")
    with pytest.raises(ValueError, match="TRANSFER"):
        driver.read(main)


def _virtual(channels, ends, rows, slope=0.33):
    secs = sections.read_sections([(c, ln) for c, ln, _ in channels], rows)
    asg = sections.assign([(c, ln) for c, ln, _ in channels], ends, secs)
    return asg, sections.virtual(channels, asg, secs, slope)


def test_virtual_sections_count_from_dx_and_copies_at_free_ends():
    # One channel, its only section in the middle: copied to both ends.
    asg, virt = _virtual([(1, 10000, 5000.0)], [(1, 2)], rect(1, 0.5, 80.0))
    assert len(virt[0].width) == 5  # 2 int(10000 / 5000) + 1
    assert asg[0].dist == [0.0, 5000.0, 10000.0] and asg[0].original == [False, True, False]
    assert all(w == virt[0].width[0] for w in virt[0].width)
    _, virt = _virtual([(1, 4000, 5000.0)], [(1, 2)], rect(1, 0.5, 80.0))
    assert len(virt[0].width) == 3  # shorter than DX


def test_a_section_near_an_end_moves_to_it():
    secs = sections.read_sections([(1, 1000)], rect(1, 0.02, 10.0) + rect(1, 0.98, 10.0))
    assert [s.ratio for s in secs] == [0.0, 1.0]


def test_a_neighbours_nearest_section_beyond_a_shared_end():
    # Channel 1 has a section at its top only; channel 2, below it at node 2
    # (two channels meet there), one in its middle. Channel 1's lower end
    # takes channel 2's section at its distance beyond the end.
    chans = [(1, 10000, 5000.0), (2, 4000, 5000.0)]
    asg, virt = _virtual(chans, [(1, 2), (2, 3)], rect(1, 0.0, 100.0) + rect(2, 0.5, 200.0))
    assert asg[0].dist == [0.0, 12000.0] and asg[0].sec[1] == 1
    assert asg[1].dist[0] == -10000.0  # channel 1's section, upstream of channel 2's top
    v = virt[0]
    j = v.levels.index(10.0)
    f = 10000.0 / 12000.0
    assert v.width[-1][j] == pytest.approx(100.0 + (200.0 - 100.0) * f)


def test_widths_widen_by_the_levee_slope_above_a_sections_top():
    rows = rect(1, 0.0, 10.0, -5.0, 10.0) + rect(1, 1.0, 10.0, -5.0, 20.0)
    _, virt = _virtual([(1, 1000, 5000.0)], [(1, 2)], rows)
    v = virt[0]
    i20 = v.levels.index(20.0)
    assert v.levels[-1] == sections.MAX_LAYER_HEIGHT
    assert v.width[0][i20] == pytest.approx(10.0 + 2.0 / 0.33 * 10.0)  # above its 10 ft top
    assert v.width[-1][i20] == pytest.approx(10.0)


def test_a_level_of_zero_is_hydros_single_precision_thousandth():
    rows = [(1, 0.0, -2.0, 0.0, 4.0, 4.0), (1, 0.0, 0.0, 8.0, 4.0, 8.0), (1, 0.0, 3.0, 20.0, 4.0, 14.0)]
    _, virt = _virtual([(1, 1000, 5000.0)], [(1, 2)], rows)
    assert 0.0 not in virt[0].levels and float(np.float32(0.001)) in virt[0].levels


def test_areas_are_the_trapezoids_where_dwrs_disagree():
    secs = sections.read_sections([(1, 100)], [(1, 0.0, 0.0, 0.0, 10.0, 10.0), (1, 0.0, 2.0, 99.0, 20.0, 24.0)])
    assert secs[0].area == [0.0, 30.0]


def test_drive_forcing_units_signs_weighting_and_gates(study):
    inputs = driver.read(study)
    steps = 6
    d = driver.drive(inputs, T0, steps, Reader())
    net, run = d.net, d.run
    ids = net.node_ids
    assert ("gate", "g1") in ids and len(net.links) == 1 and net.gate_names == ["g1"]
    assert net.channels[1][1] == ids.index(("gate", "g1"))  # channel 2's lower end on the gate's own node
    (z, a), openings, inflow = net.pools[0]
    assert z == pytest.approx([-5 * FT, 0.0, 5 * FT]) and a[1] == pytest.approx(10 * driver.ACRE)
    assert [ids[o[0]] for o in openings] == [2, 1] and openings[1][3] == 0  # the connection, then the gate
    assert openings[0][1] == pytest.approx(1000 * FT * FT) and openings[0][2] == pytest.approx(900 * FT * FT)
    # The river ("last": each 15-minute value held) at each step's end, as
    # HYDRO adds a flow at a node; kept at every step's time, the start
    # first, for the tidefile to weight (#138).
    river = dict((ids[n], s) for n, s in run.inflow)[1]
    q = 100.0 + np.arange(steps + 1) // 3
    assert river == pytest.approx(q[1:] * CFS)
    assert run.qext[:, 0] == pytest.approx(q * CFS)
    # The diversion: signed, a daily period average held through its day.
    assert dict((ids[n], s) for n, s in run.inflow)[2] == pytest.approx([-7.0 * CFS] * steps)
    # The pump straight out of the pond, as the pool's parameter after its gated opening.
    assert run.params == [(0, 1, pytest.approx([-10.0 * CFS] * steps))] and inflow == 1
    # The tide ("linear": drawn between its 15-minute values) at each step's end, in metres.
    tide = dict((ids[n], s) for n, s in run.stage)[3]
    stamps = 900.0 * np.arange(4)
    want = np.interp(300.0 * np.arange(1, steps + 1), stamps, 3.0 * np.sin(stamps / 3600.0))
    assert tide == pytest.approx(want * FT)
    # HYDRO's grid (#143): its computational points, and the virtual
    # section between two of them at their reach's middle.
    assert all(len(m) == len(c[4]) - 1 for c, m in zip(net.channels, net.midpoints))
    # The start: DWR's levels, linear along each channel.
    zs, qs = run.initial[1][0]
    assert zs == pytest.approx(np.linspace(2.0, 1.0, len(zs)) * FT) and qs[0] == pytest.approx(100 * CFS)
    assert run.initial[2][0][0] == pytest.approx(1.5 * FT)
    # The operated network: gates as structures, the rule's flow taken out of the forcing.
    assert len(d.specs["gates"]) == 1 and len(d.specs["pool_gates"]) == 1 and d.net_op.links == []
    assert d.op.controlled == {"div": d.net_op.node_ids.index(2)}
    assert dict((d.net_op.node_ids[n], s) for n, s in d.run_op.inflow)[2] == pytest.approx([0.0] * steps)
    assert d.op.qext["div"] == pytest.approx([-7.0] * (steps + 1))  # in DSM2's units, for the rules
    assert d.flow_names == ["river", "div", "pump"] and run.qext.shape == (steps + 1, 3)
    assert any("NAVD88" in n for n in d.notes)


def test_series_in_other_units_are_refused(study):
    with pytest.raises(ValueError, match="not CFS"):
        driver.drive(driver.read(study), T0, 2, Reader(units="FEET"))


def test_dss_times_are_pacific_standard():
    assert (T0 - PST) % 86_400 == 0  # the fixture's start is a midnight on DSS's clock


def test_a_run_folder_says_whose_flows_it_holds(tmp_path):
    from fdmr_plugins.dsm2 import ours

    assert ours.made_by(tmp_path) == "hydro"
    (tmp_path / ours.MARK).write_text("{}")
    assert ours.made_by(tmp_path) == "ours"
    assert ours._when("01AUG2026", "0000") == T0


def test_our_transport_block_runs_on_the_drivers_own_water(study):
    # DWR's inputs to our solver to our transport block, with no tidefile (#156): the gate's
    # own node is one with its junction, and water of one concentration stays so through the
    # channels, the operated gates, the pond and its pump, every step of a day.
    from fdmr_plugins.dsm2 import operate, qual_driver
    from fdmr_plugins.transport import state

    inputs = driver.read(study)
    steps = 288
    d = driver.drive(inputs, T0, steps, Reader())
    _, _, e, pts = driver.run(d, points=True)
    flows = qual_driver.flows_of(inputs)
    assert [f[0] for f in flows] == d.flow_names and flows[2] == ("pump", "pond", True)
    assert qual_driver.dispersion_of(inputs) == {1: 360.0, 2: 360.0}
    water = state.from_solver(d.net_op, d.run_op, e, pts, operate.pool_sizes(d.net_op, d.specs), [-1, -1, 0],
                              dtype=np.float64)
    g = qual_driver.solver_grid(d.net_op, d.run_op, qual_driver.dispersion_of(inputs), flows, 500.0,
                                gates=d.specs["gates"])
    assert sorted(g.node_ids) == [1, 2, 3] and g.net.cells == 6 + 2
    n = steps + 1
    src = qual_driver.Sources({f[0]: np.full(n, 300.0) for f in flows}, {g.net.boundary_nodes[0]: np.full(n, 300.0)}, [])
    sts = [("c1", 0, 5000.0), ("pond", "pool", 0)]
    _, out, tr, check = qual_driver.run(water, src, g, 0, steps, sts, 300.0, every=1)
    assert np.abs(out - 300.0).max() < 1e-6 * 300.0
    # DWR's starting flows do not balance at the junction (0.08 m3/s here), and the first step's
    # mean leans on them; from the first step's end every node balances, to the 32-bit points.
    assert abs(check["unaccounted"]) < 1e-4 * check["in"]
    _, _, _, check = qual_driver.run(water, src, g, 1, steps, sts, 300.0, every=1)
    assert abs(check["unaccounted"]) < 1e-7 * check["in"]


@pytest.mark.parametrize("theta", [0.6, 0.75, 1.0])
def test_varying_pump_matches_gated_storage_and_preserves_instantaneous_records(study, theta):
    from fdmr_plugins.dsm2 import operate
    from fdmr_plugins.transport import state

    flows = study.parent / "flows.inp"
    flows.write_text(flows.read_text().replace(
        "pump pond -1 last constant 10", "pump pond -1 linear series.dss /A/PUMP/FLOW//15MIN/V1/"))
    study.write_text(study.read_text().replace("theta 0.6", f"theta {theta}"))
    reader = Reader()
    reader.series["/A/PUMP/FLOW//15MIN/V1/"] = (
        lambda t: 30.0 if (t - T0) // 900 % 2 else 0.0, "CFS", "INST-VAL", 900)
    d = driver.drive(driver.read(study), T0, 24, reader)
    _, _, elements, points = driver.run(d, points=True)
    raw = d.run_op.qext.copy()
    assert not points.flow_parts
    water = state.from_solver(d.net_op, d.run_op, elements, points, operate.pool_sizes(d.net_op, d.specs),
                              [-1, -1, 0], dtype=np.float64)
    expected = theta * raw[1:, 2] + (1.0 - theta) * raw[:-1, 2]
    np.testing.assert_allclose(water.qext[1:, 2], expected, atol=1e-12)
    np.testing.assert_allclose(np.diff(water.pool_volume[:, 0]),
                               300.0 * (water.opening_flow[1:].sum(axis=1) + expected), atol=1e-5)
    np.testing.assert_array_equal(d.run_op.qext, raw)
