"""A tidefile's layout from the driver, with no HYDRO run (#144,
fdmr_plugins.dsm2.layout): HYDRO's node numbering, the external flows'
order and connections, the reservoirs' nodes, the computational points to
the last bit, the input tables as input_storage stores them, and a
tidefile written on it.

Checked against a live run's HYDRO tidefile on 1 Dec 2026 (run
20261129T1222Z: every attribute, input table and geometry table byte for
byte, but the virtual cross-sections' last bits; tools/validation/solver/
layout_144.py); these tests hold the rules on a small case worked by hand."""

from types import SimpleNamespace

import numpy as np
import pytest

pytest.importorskip("fdmr_py")  # fdmr_plugins.dsm2.fields needs the bindings
h5py = pytest.importorskip("h5py")

from fdmr_plugins.dsm2 import driver, layout, tidefile  # noqa: E402

T0 = 1_785_571_200  # 01AUG2026 0000 PST, UTC seconds
LONG = "a" * 70  # a folder whose path is past the 64 characters a layer's name keeps


def write(folder, name, text):
    p = folder / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text.strip() + "\n", encoding="utf-8")
    return p


def rect(chan, dist, width, bottom=-10.0, top=10.0):
    return [(chan, dist, bottom, 0.0, width, width), (chan, dist, top, width * (top - bottom), width, width + 2 * (top - bottom))]


@pytest.fixture
def study(tmp_path):
    """Three channels meeting at node 20 (5: 10 -> 20, 7: 20 -> 30, 9: 20 -> 4),
    two reservoirs (basin off node 4; pond off nodes 20 and 30, with a gate
    to node 10), a river at node 10, three sources and a pump."""
    write(tmp_path, "config.inp", """
ENVVAR
NAME VALUE
VER  V1
TS   series.dss
OUT  ./output
END""")
    layers = rect(5, 0.0, 100.0) + rect(5, 1.0, 120.0, -12.0) + rect(7, 0.5, 200.0) + rect(9, 0.0, 50.0) + rect(9, 1.0, 60.0, -8.0)
    rows = "\n".join(f"{c} {d} {e} {a} {w} {p}" for c, d, e, a, w, p in layers)
    write(tmp_path, "Grid.inp", f"""
CHANNEL
CHAN_NO LENGTH MANNING DISPERSION UPNODE DOWNNODE DX
9 7000  0.025 360 20 4 1000
5 10000 0.03 360 10 20 5000
7 4000  0.02 360 20 30 5000
END
XSECT_LAYER
CHAN_NO DIST ELEV AREA WIDTH WET_PERIM
{rows}
END
RESERVOIR
NAME AREA BOT_ELEV
pond 1 -5
basin 2 -6
END
RESERVOIR_VOL
RES_NAME ELEV AREA
pond -5 0
pond 5 12
basin -6 0
basin 4 20
END
RESERVOIR_CONNECTION
RES_NAME NODE COEF_IN COEF_OUT
pond 30 1000 900
pond 20 800 700
basin 4 500 500
END
GATE
NAME FROM_OBJ FROM_IDENTIFIER TO_NODE
pg reservoir pond 10
END
GATE_WEIR_DEVICE
GATE_NAME DEVICE NDUPLICATE WIDTH ELEV HEIGHT CF_FROM_NODE CF_TO_NODE DEFAULT_OP
pg weir 2 20 -3 9999 1 1 unidir_from_node
END""")
    write(tmp_path, f"{LONG}/flows.inp", """
BOUNDARY_FLOW
NAME NODE SIGN FILLIN FILE PATH
River 10 1 last ${TS} /A/RIVER/FLOW//15MIN/${VER}/
END
SOURCE_FLOW
NAME NODE SIGN FILLIN FILE PATH
zdiv 20 -1 last ${TS} /A/Z/FLOW//1DAY/${VER}/
adiv 20 -1 last ${TS} /A/A/FLOW//1DAY/${VER}/
seep 30 1 last ${TS} /A/S/FLOW//1DAY/${VER}/
END
SOURCE_FLOW_RESERVOIR
NAME RES_NAME SIGN FILLIN FILE PATH
pump pond -1 last constant 10
END
BOUNDARY_STAGE
NAME NODE FILLIN FILE PATH
tide 4 linear ${TS} /A/TIDE/STAGE//15MIN/${VER}/
END""")
    return write(tmp_path, "hydro.inp", f"""
CONFIGURATION
config.inp
END
SCALAR
NAME VALUE
hydro_time_step 5min
theta 0.6
levee_slope 0.33
END
IO_FILE
MODEL TYPE IO INTERVAL FILE
hydro hdf5 out 5min ${{OUT}}/x.h5
END
GRID
Grid.inp
END
HYDRO_TIME_SERIES
{LONG}/flows.inp
END""")


def strings(a: np.ndarray) -> list[bytes]:
    return [x.tobytes() for x in a]


def test_a_layers_name_is_its_path_as_written_in_lower_case(study):
    inputs = driver.read(study)
    assert inputs.layer_names == ["hydro.inp", "config.inp", "grid.inp", f"{LONG}/flows.inp"]


def test_nodes_are_numbered_joined_ones_first():
    # Node 20 joins three channel ends; the others one each.
    assert layout.order_nodes([(10, 20), (20, 30), (20, 4)]) == [20, 4, 10, 30]


def test_computational_points_are_hydros_to_the_last_bit():
    # HYDRO's own points in the live run 20261129T1222Z: channel 8 (11,620 ft,
    # three reaches) and channel 70 (3,965 ft, seven: the fifth and sixth past
    # the last whole four, worked as (i * length) * (1 / n)).
    assert layout.comp_points(11620, 3800.0) == [0.0, 3873.333333333333, 7746.666666666666, 11620.0]
    pts = layout.comp_points(3965, 566.0)
    assert len(pts) == 8 and pts[5] == 2832.142857142857
    assert layout.comp_points(4000, 5000.0) == [0.0, 4000.0]  # no longer than its DX: its ends


def test_the_layout_is_hydros(study, tmp_path):
    inputs = driver.read(study)
    lay = layout.Layout.from_inputs(inputs, T0)
    assert lay.start == 66_576_960  # 31JUL2026 2400, as HYDRO's live tidefile starts
    with h5py.File(tmp_path / "t.h5", "w") as f:
        lay.write(f.create_group("hydro"), lay.start, 10)
    with h5py.File(tmp_path / "t.h5") as f:
        h = f["hydro"]
        a = {k: (v[0] if isinstance(v, np.ndarray) else v) for k, v in h.attrs.items()}
        assert a["Number of channels"] == 3 and a["Number of reservoirs"] == 2 and a["Number of QExt"] == 5
        assert a["Number of comp pts"] == 3 + 2 + 8 and a["Number of intervals"] == 10
        assert a["Start time string"] == b"31JUL2026 2400" and a["Hydro Version"] == b"v8.5.1"
        assert a["Number of node flow connects"] == 4 and a["Number of reservoir node connects"] == 4
        g = h["geometry"]
        assert list(g["channel_number"][:]) == [5, 7, 9]  # HYDRO's order: by number
        # Flows: boundary flows, then sources at nodes, then into reservoirs; names in lower case, blank-padded.
        q = g["qext"][:]
        assert strings(q["name"]) == [layout.fortran(n, 32) for n in ("river", "adiv", "seep", "zdiv", "pump")]
        assert q["attach_obj_name"][0].tobytes() == layout.fortran("          10", 32)
        assert list(q["attached_obj_type"]) == [2, 2, 2, 2, 3]
        assert list(q["attached_obj_no"]) == [3, 1, 4, 1, 2]  # node 10 is HYDRO's third; pond the second reservoir
        nf = g["node_flow_connections"][:]
        assert [(r["int_node_no"], r["ext_node_no"], r["node_flow_index"], r["flow_index"]) for r in nf] == \
            [(1, 20, 1, 2), (1, 20, 2, 4), (3, 10, 1, 1), (4, 30, 1, 3)]
        rf = g["reservoir_flow_connections"][:]
        assert len(rf) == 1 and (rf[0]["res_index"], rf[0]["flow_index"]) == (2, 5)
        rn = g["reservoir_node_connect"][:]
        assert [(r["res_index"], r["connect_index"], r["node_no"], r["ext_node_no"], r["connection_type"].tobytes())
                for r in rn] == [(1, 1, 2, 4, b"node    "), (2, 1, 1, 20, b"node    "), (2, 2, 4, 30, b"node    "),
                                 (2, 3, 3, 10, b"gate    ")]
        sb = g["stage_boundaries"][:]
        assert (sb[0]["int_node_no"], sb[0]["ext_node_no"]) == (2, 4)
        cp = g["hydro_comp_point"][:]
        assert list(cp["comp_index"]) == list(range(1, 14)) and list(cp["channel"][:3]) == [1, 1, 1]
        assert list(cp["distance"][:3]) == [0.0, 5000.0, 10000.0]
        vx = g["virtual_xsect"][:]
        assert len(vx) == a["Number of virt xsects"] and set(vx["num_virt_sec"]) == {5, 3, 15}
        assert np.allclose(g["channel_bottom"][:, 0], [-10.0, -12.0])  # channel 5's ends: its own beds
        assert list(g["channel_dx"][:]) == [5000.0, 5000.0, 1000.0]
        # Text as HYDRO stores it: Fortran's arrays blank-padded, the tables' C text null-terminated.
        assert g["external_flow_names"].id.get_type().get_strpad() == h5py.h5t.STR_SPACEPAD
        t = g["qext"].id.get_type()
        assert t.get_member_type(0).get_strpad() == h5py.h5t.STR_NULLTERM
        # The input tables: kept rows, sorted, typed; settings filled in.
        i = h["input"]
        ch = i["channel"][:]
        assert list(ch["chan_no"]) == [5, 7, 9] and list(ch["manning"]) == [0.03, 0.02, 0.025]
        assert ch.dtype.itemsize == 48 and i["channel"].chunks == (10,) and i["channel"].compression == "gzip"
        assert [r["name"] for r in i["reservoir"][:]] == [b"basin", b"pond"]
        assert i["boundary_flow"][0]["path"] == b"/A/RIVER/FLOW//15MIN/V1/"
        assert i["io_file"][0]["file"] == b"./output/x.h5"
        assert len(i["xsect"]) == 0 and len(i["transfer"]) == 0  # empty tables are written too
        lay_rows = i["layers"][:]
        assert lay_rows["name"][-1] == f"{LONG}/flows.inp".encode()[:64] and i["layers"].compression is None


def test_a_tidefile_is_written_on_the_drivers_layout(study, tmp_path):
    inputs = driver.read(study)
    lay = layout.Layout.from_inputs(inputs, T0)
    n = 4
    rng = np.random.default_rng(2)
    shapes = {"level": (3, 2), "flow": (3, 2), "area": (3, 2), "mean_area": (3,), "pool_level": (2,), "pool_flow": (4,),
              "qext": (5,), "transfer": (1,), "point_level": (13,), "point_flow": (13,), "pool_flow_now": (4,),
              "qext_now": (5,), "transfer_now": (1,)}
    rec = tidefile.Records(**{k: rng.normal(1.0, 0.3, (n, *s)) for k, s in shapes.items()})
    tidefile.write(lay, tmp_path / "ours.h5", 0, rec, "a test")
    back = tidefile.from_tidefile(tmp_path / "ours.h5", 0, n)
    for k in shapes:
        assert np.allclose(getattr(back, k), getattr(rec, k), rtol=1e-6, atol=1e-5), k
    with h5py.File(tmp_path / "ours.h5") as f:
        h = f["hydro"]
        assert h.attrs["Data source"] == b"a test" and int(h.attrs["Number of intervals"][0]) == n
        ds = f["hydro/data/channel stage"]
        assert ds.attrs["start_time"][0] == b"2026-08-01 00:00:00" and ds.attrs["interval"][0] == b"5min"
        assert ds.attrs["CLASS"][0] == b"TIMESERIES" and ds.chunks == (n, 3, 2)
        assert int(f["hydro/data"].attrs["Start Time"][0]) == 66_576_960
    # Records past the window's start: the start moves with them.
    tidefile.write(lay, tmp_path / "later.h5", 2, rec, "a test")
    with h5py.File(tmp_path / "later.h5") as f:
        assert f["hydro"].attrs["Start time string"] == b"01AUG2026 0010"
    with pytest.raises(ValueError, match="keep_before"):
        tidefile.write(lay, tmp_path / "x.h5", 2, rec, "a test", keep_before=True)


def test_our_solvers_records_take_the_drivers_layout(study):
    # from_solver reads the channels' order, points and connections from the layout itself.
    inputs = driver.read(study)
    lay = layout.Layout.from_inputs(inputs, T0)
    steps, m = 1, 3
    n = steps + 1
    from fdmr_plugins.dsm2.network import Points

    pts = Points([np.zeros((n, m))] * 3, [np.ones((n, m))] * 3, np.ones((n, 3, 2)), np.ones((n, 3)))
    net = SimpleNamespace(flooded=[], channel_ids=[5, 7, 9],
                          channels=[(0, 1, 3048.0, 0.03, []), (1, 2, 1219.2, 0.02, []), (1, 3, 2133.6, 0.025, [])],
                          pools=[((None, None), [(0, 0, 0, -1, [])], -1), ((None, None), [(0, 0, 0, -1, [])] * 3, -1)],
                          pool_columns=[[0], [1, 2, 3]])
    run = SimpleNamespace(qext=np.zeros((n, 5)), steps=steps, dt=300.0, theta=0.6,
                          initial=([], [], [[0.5, 1.0], [0.2, 1.0, 2.0, 3.0]]))
    e = np.array([[0.6, 2.0, 9.0, 0.3, 4.0, 5.0, 6.0, 9.0]])
    rec = tidefile.from_solver(lay, net, run, e, pts)
    assert rec.point_flow.shape == (n, 13) and np.allclose(rec.point_flow, 1.0)
    assert np.allclose(rec.pool_flow_now[1], [-2.0, -4.0, -5.0, -6.0])
    run.dt = 900.0
    with pytest.raises(ValueError, match="interval"):
        tidefile.from_solver(lay, net, run, e, pts)
