"""A tidefile in DSM2's format from our solver (fdmr_plugins.dsm2.tidefile,
#120): HYDRO's own records come back unchanged, the times and counts follow
the window, and our solver's values are averaged and signed as HYDRO's are."""

from types import SimpleNamespace

import numpy as np
import pytest

h5py = pytest.importorskip("h5py")

from fdmr_plugins.dsm2 import inp, study, tidefile  # noqa: E402
from fdmr_plugins.dsm2.network import Points  # noqa: E402

N, NCH, NCP, NQ = 8, 2, 5, 2
START = 64_648_800  # 1 Dec 2022 00:00 PST, in DSM2's julian minutes


def template(path):
    """A small HYDRO tidefile: two channels, one reservoir with one connection,
    an external flow at a node and one into the reservoir."""
    rng = np.random.default_rng(1)
    with h5py.File(path, "w") as f:
        h = f.create_group("hydro")
        h.attrs.create("Start time", np.array([START], dtype=np.int32))
        h.attrs.create("Start time string", np.bytes_(b"30NOV2022 2400"))
        h.attrs.create("Time interval", np.array([5], dtype=np.int32))
        h.attrs.create("Number of intervals", np.array([N], dtype=np.int32))
        h.attrs.create("Number of flow transfers", np.array([0], dtype=np.int32))
        h.attrs.create("Hydro Version", np.bytes_(b"v8.5.1"))
        g = h.create_group("geometry")
        g["channel_bottom"] = np.array([[-10.0, -12.0], [-8.0, -8.0]], dtype=np.float32).T.copy()  # (2, channels) ft
        g["channel_number"] = np.array([7, 9], dtype=np.int32)
        g["hydro_comp_point"] = np.array([(1, 1, 0.0), (2, 1, 500.0), (3, 1, 1000.0), (4, 2, 0.0), (5, 2, 2000.0)],
                                         dtype=[("comp_index", "<i4"), ("channel", "<i4"), ("distance", "<f8")])
        g["qext"] = np.array([(b"river", b"1", 2, 1), (b"pump", b"pool", 3, 1)],
                             dtype=[("name", "S32"), ("attach_obj_name", "S32"), ("attached_obj_type", "<i4"), ("attached_obj_no", "<i4")])
        g["reservoir_node_connect"] = np.zeros(1, dtype=[("res_name", "S32")])
        h.create_group("input")["channel"] = np.array([(7, 1000), (9, 2000)], dtype=[("chan_no", "<i4"), ("length", "<i4")])
        d = h.create_group("data")
        shapes = {"channel stage": (NCH, 2), "channel flow": (NCH, 2), "channel area": (NCH, 2), "channel avg area": (NCH,),
                  "reservoir height": (1,), "reservoir flow": (1,), "qext flow": (NQ,), "transfer flow": (1,),
                  "inst water surface": (NCP,), "inst flow": (NCP,), "inst reservoir flow": (1,),
                  "inst qext flow": (NQ,), "inst transfer flow": (1,), "inst device flow": (3, 2)}
        for name, shape in shapes.items():
            ds = d.create_dataset(name, data=rng.normal(5.0, 3.0, (N, *shape)).astype(np.float32), chunks=(4, *shape))
            ds.attrs["start_time"] = np.array([b"2022-12-01 00:00:00"])
            ds.attrs["interval"] = np.array([b"5min"])


def test_julian_minutes_are_labelled_as_dsm2_writes_them():
    assert tidefile.julmin_label(START) == ("30NOV2022 2400", "2022-12-01 00:00:00")
    assert tidefile.julmin_label(START + 5) == ("01DEC2022 0005", "2022-12-01 00:05:00")


def test_hydros_own_records_come_back_unchanged_over_the_window(tmp_path):
    template(tmp_path / "hydro.h5")
    rec = tidefile.from_tidefile(tmp_path / "hydro.h5", 2, 4)
    tidefile.write(tmp_path / "hydro.h5", tmp_path / "again.h5", 2, rec, "a test")
    with h5py.File(tmp_path / "hydro.h5") as a, h5py.File(tmp_path / "again.h5") as b:
        for name in tidefile.DATASETS:
            assert np.array_equal(a["hydro/data"][name][2:6], b["hydro/data"][name][:]), name
            assert b["hydro/data"][name].attrs["start_time"][0] == b"2022-12-01 00:10:00"
        assert "inst device flow" not in b["hydro/data"]
        h = b["hydro"].attrs
        assert int(h["Start time"][0]) == START + 10 and int(h["Number of intervals"][0]) == 4
        assert h["Start time string"] == b"01DEC2022 0010" and h["Hydro Version"] == b"v8.5.1"
        assert h["Data source"] == b"a test"
        assert np.array_equal(a["hydro/geometry/hydro_comp_point"][:], b["hydro/geometry/hydro_comp_point"][:])
        assert np.array_equal(a["hydro/input/channel"][:], b["hydro/input/channel"][:])


def test_hydros_records_before_the_window_can_be_kept_ahead_of_ours(tmp_path):
    template(tmp_path / "hydro.h5")
    rec = tidefile.from_tidefile(tmp_path / "hydro.h5", 3, 5)
    rec.flow[:] = 1.0 * 0.3048**3  # 1 cfs
    tidefile.write(tmp_path / "hydro.h5", tmp_path / "both.h5", 3, rec, "a test", keep_before=True)
    with h5py.File(tmp_path / "hydro.h5") as a, h5py.File(tmp_path / "both.h5") as b:
        assert np.array_equal(a["hydro/data/channel flow"][:3], b["hydro/data/channel flow"][:3])
        assert np.allclose(b["hydro/data/channel flow"][3:], 1.0)
        assert np.array_equal(a["hydro/data/inst flow"][:], b["hydro/data/inst flow"][:])
        h = b["hydro"].attrs
        assert int(h["Start time"][0]) == START and int(h["Number of intervals"][0]) == N
        assert b["hydro/data/qext flow"].attrs["start_time"][0] == b"2022-12-01 00:00:00"


def test_our_solvers_values_are_averaged_and_signed_as_hydros(tmp_path):
    template(tmp_path / "hydro.h5")
    steps, theta, m = 3, 0.6, 3
    n = steps + 1
    t = np.arange(n, dtype=float)[:, None]
    # Channel 0 (1000 ft, 3 points), channel 1 (2000 ft, 3 points): levels and flows rising each step.
    zs = [1.0 + 0.1 * t + np.array([[0.0, 0.01, 0.02]]), 2.0 + 0.1 * t + np.zeros((1, m))]
    qs = [10.0 * t + np.array([[0.0, 1.0, 2.0]]), -5.0 * t + np.zeros((1, m))]
    pts = Points(zs, qs, np.full((n, NCH, 2), 30.0), np.array([[3e4 * 304.8, 6e4 * 609.6]] * n))
    net = SimpleNamespace(flooded=[], channel_ids=[7, 9], channels=[(0, 1, 304.8, 0.03, []), (1, 2, 609.6, 0.03, [])],
                          pools=[((None, None), [(0, 0.0, 0.0, -1, [])], -1)], pool_columns=[[0]])
    qext = np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0], [7.0, 8.0]])
    run = SimpleNamespace(qext=qext, steps=steps, dt=300.0, theta=theta, initial=([], [], [[0.5, 4.0]]))
    e = np.array([[0.6, 8.0, 99.0], [0.7, 12.0, 99.0], [0.8, 16.0, 99.0]])  # level, opening flow into the pool, water held
    rec = tidefile.from_solver(tmp_path / "hydro.h5", net, run, e, pts)
    # End flows: theta at the record, 1 - theta at the one before; the start as it is.
    assert np.allclose(rec.flow[:, 0, 1], [2.0, theta * 12 + (1 - theta) * 2, theta * 22 + (1 - theta) * 12, theta * 32 + (1 - theta) * 22])
    assert np.allclose(rec.level[:, 1, 0], 2.0 + 0.1 * t[:, 0])
    assert np.allclose(rec.mean_area, [[3e4, 6e4]] * n)
    # The pool: out of the reservoir is positive, weighted the same way.
    assert np.allclose(rec.pool_level[:, 0], [0.5, 0.6, 0.7, 0.8])
    assert np.allclose(rec.pool_flow_now[:, 0], [-4.0, -8.0, -12.0, -16.0])
    assert np.allclose(rec.pool_flow[1:, 0], -(theta * np.array([8.0, 12.0, 16.0]) + (1 - theta) * np.array([4.0, 8.0, 12.0])))
    # External flows (#138): `run.qext` holds them at each record's time. Each,
    # at a node or into a pool, is weighted once for the interval's mean, and
    # kept as it is for the record's time.
    for j in range(NQ):
        assert np.allclose(rec.qext[1:, j], theta * qext[1:, j] + (1 - theta) * qext[:-1, j])
        assert np.allclose(rec.qext_now[:, j], qext[:, j])
    assert np.allclose(rec.qext[0], qext[0])
    # Computational points by distance: channel 0's middle point is at 500 of 1000 ft.
    assert np.allclose(rec.point_level[:, 1], zs[0][:, 1]) and np.allclose(rec.point_flow[:, 4], qs[1][:, 2])
    tidefile.write(tmp_path / "hydro.h5", tmp_path / "ours.h5", 0, rec, "ours")
    with h5py.File(tmp_path / "ours.h5") as f:
        stage = f["hydro/data/channel stage"][:]
        assert np.allclose(stage[:, 1, 0], (2.0 + 0.1 * t[:, 0]) / 0.3048 + 8.0, atol=1e-4)  # depth above a -8 ft bed


def test_qual_reads_the_tidefiles_given_in_turn():
    text = "TIDEFILE\nSTART_DATE END_DATE FILE\nruntime length ${HYDROTIDEFILE}\nEND\n\nPARAMETER\nx.inp\nEND\n"
    new = study.with_tidefiles(text, [("runtime", "01AUG2023", "/a.h5"), ("prev", "length", "/b.h5")])
    rows = [r for k, _, rs in inp.blocks(new) if k == "TIDEFILE" for r in rs]
    assert rows == [["runtime", "01AUG2023", "/a.h5"], ["prev", "length", "/b.h5"]]
    assert "PARAMETER" in new


def test_an_operated_pools_records_skip_its_devices(tmp_path):
    # Operated gates (#120): a gated opening's devices add unknowns after the
    # pool's openings, so the next pool's level is found past them.
    template(tmp_path / "hydro.h5")
    steps, m = 2, 2
    n = steps + 1
    pts = Points([np.zeros((n, m))] * NCH, [np.zeros((n, m))] * NCH, np.ones((n, NCH, 2)), np.ones((n, NCH)))
    net = SimpleNamespace(flooded=[], channel_ids=[7, 9], channels=[(0, 1, 304.8, 0.03, []), (1, 2, 609.6, 0.03, [])],
                          pools=[((None, None), [(0, 0.0, 0.0, -1, [])], -1), ((None, None), [], -1)], pool_columns=[[0], []])
    run = SimpleNamespace(qext=np.zeros((n, NQ)), steps=steps, dt=300.0, theta=0.6,
                          initial=([], [], [[0.5, 4.0, 1.0, 3.0], [2.0]]))
    # Pool 0: level, opening flow, two devices' flows, water; pool 1: level, water.
    e = np.array([[0.6, 8.0, 5.0, 3.0, 99.0, 2.1, 50.0], [0.7, 12.0, 7.0, 5.0, 99.0, 2.2, 50.0]])
    rec = tidefile.from_solver(tmp_path / "hydro.h5", net, run, e, pts, pool_sizes=[4, 1])
    assert np.allclose(rec.pool_level[:, 0], [0.5, 0.6, 0.7]) and np.allclose(rec.pool_level[:, 1], [2.0, 2.1, 2.2])
    assert np.allclose(rec.pool_flow_now[:, 0], [-4.0, -8.0, -12.0])


def test_a_flow_output_station_is_read_from_any_tidefile(tmp_path):
    from fdmr_plugins.dsm2 import output

    template(tmp_path / "hydro.h5")
    with h5py.File(tmp_path / "hydro.h5", "a") as f:
        f["hydro/input/output_channel"] = np.array(
            [(b"MID", 7, b"250", b"flow"), (b"MID", 7, b"250", b"stage"), (b"END", 9, b"length", b"flow")],
            dtype=[("name", "S32"), ("chan_no", "<i4"), ("distance", "S8"), ("variable", "S16")])
        q = f["hydro/data/inst flow"][:].astype(float) * 0.3048**3
        ends = f["hydro/data/channel flow"][:, 1, :].astype(float).mean(axis=1) * 0.3048**3
    mid = output.tidefile_output_flow(tmp_path / "hydro.h5", "mid")
    assert mid.step == 300 and np.allclose(mid.values, 0.5 * q[:, 0] + 0.5 * q[:, 1])
    assert np.allclose(output.tidefile_output_flow(tmp_path / "hydro.h5", "END").values, q[:, 4])
    assert output.tidefile_output_flow(tmp_path / "hydro.h5", "NONE") is None
    assert np.allclose(output.tidefile_channel_flow(tmp_path / "hydro.h5", 9).values, ends)
