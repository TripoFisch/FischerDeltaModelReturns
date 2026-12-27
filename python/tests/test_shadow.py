"""Our own solver beside HYDRO in the live Delta cycle (fdmr_runner.shadow,
#120): the comparison it publishes, and that a shadow that fails says so
without failing anything else."""

import json

import numpy as np
import pytest

pytest.importorskip("fdmr_py")  # Godin's filter, as the cycle's net checks use it

from fdmr_runner import shadow  # noqa: E402


def test_salt_inputs_limit_measurement_and_availability_at_capture():
    class Readings:
        def snapshot_values(self, source, site, parameter, start, end, captured):
            assert (source, site, parameter) == ("usgs", "001", "specific_conductance")
            assert (start, end, captured) == (10_001, 100_001, 101_000)
            return [(100_000, 480., "", 100_100)]

    stations = [dict(site="001", source="usgs")]
    data = shadow.salt_inputs(Readings(), stations, 100_000, 101_000)
    assert data["readings"]["001"] == [(100_000, 480.)]
    assert data["issue"] < data["captured_at"]


def test_delayed_station_uses_a_full_day_already_in_store_at_issue():
    class Readings:
        def snapshot_values(self, source, site, parameter, start, end, captured):
            assert (start, end, captured) == (88_401, 178_401, 200_000)
            return []

    stations = [dict(site="GZL", source="cdec", lag_hours=6)]
    data = shadow.salt_inputs(Readings(), stations, 200_000, 202_000)
    assert data["readings"] == {"GZL": []}


def test_ours_less_hydros_means_rms_and_net_flow():
    dt = 300
    t = np.arange(14 * 288) * dt
    hydro = 50.0 + 400.0 * np.sin(2 * np.pi * t / 44_712.0)  # a 12.42 h tide about a 50 m3/s net flow
    ours = hydro + 2.0
    ours[:10] = np.nan  # a time either lacks is left out
    r = shadow.compare(hydro, ours, 3600 / dt)
    assert r["values"] == len(t) - 10
    assert r["mean_difference"] == 2.0 and r["rms_difference"] == 2.0
    assert abs(r["hydro_net"] - 50.0) < 1.0 and r["net_difference"] == 2.0
    ec = shadow.compare([100.0, 200.0, 300.0], [110.0, 190.0, 330.0])
    assert ec == {"values": 3, "hydro_mean": 200.0, "ours_mean": 210.0, "mean_difference": 10.0,
                  "rms_difference": round(float(np.sqrt((100 + 100 + 900) / 3)), 2)}
    assert shadow.compare([np.nan], [1.0]) == {"values": 0}


def test_every_channel_end_is_measured_against_hydros_spread():
    steps = 100
    tide = np.sin(np.linspace(0, 8 * np.pi, steps))
    flow_hydro = np.stack([np.stack([100 * tide, 100 * tide], 1), np.stack([10 * tide, 10 * tide], 1)], 1)  # (steps, 2, 2)
    flow_ours = flow_hydro.copy()
    flow_ours[:, 1, :] += 1.0  # channel 9 is 1 m3/s off, against a spread of about 7
    level = np.zeros((steps, 2, 2))
    off = level.copy()
    off[:, 0, 1] = 0.05
    r = shadow.overall([7, 9], off, level, flow_ours, flow_hydro)
    assert r["channel_ends"] == 4
    assert r["level_rms_m"]["max"] == 0.05 and r["level_rms_m"]["max_channel"] == 7
    f = r["flow_rms_over_tidal_spread"]
    assert f["max_channel"] == 9 and abs(f["max"] - 1.0 / np.std(10 * tide)) < 1e-4 and f["median"] < f["max"]


def region(tmp_path, days=14):
    rdir = tmp_path / "region"
    rdir.mkdir()
    (rdir / "dsm2.toml").write_text("output_a = 'X'\n" + (f"[shadow]\ndays = {days}\n" if days else ""), encoding="utf-8")
    pub = tmp_path / "published" / "20261129T0615Z"
    pub.mkdir(parents=True)
    return rdir, pub


def test_a_shadow_that_fails_says_so_and_publishes_nothing_else(tmp_path, capsys):
    rdir, pub = region(tmp_path)
    (pub / "reach.json").write_text(json.dumps({"id": "delta", "flow_source": "dsm2 run 20261129T0622Z"}), encoding="utf-8")
    before = sorted(p.name for p in pub.iterdir())
    # The run's folder is not there: the shadow fails, and records why.
    assert shadow.main([str(rdir), str(tmp_path / "runs"), str(pub)]) == 1
    got = json.loads((pub / "shadow.json").read_text(encoding="utf-8"))
    assert got["ok"] is False and got["run"] == "20261129T0622Z" and got["reach"] == "delta"
    assert got["error"] and "total" in got["seconds"] and got["peak_mb"] > 0
    assert sorted(p.name for p in pub.iterdir()) == sorted(before + ["shadow.json"])  # nothing else touched
    # A run already shadowed is not run again.
    assert shadow.main([str(rdir), str(tmp_path / "runs"), str(pub)]) == 0
    assert "already shadowed" in capsys.readouterr().out


def test_only_a_declared_carried_river_can_trigger_a_full_restart(tmp_path, monkeypatch):
    err = ValueError("step 2583: channel 1 ran dry at point 13")
    ids = [549, ("river", "side", 42)]
    assert shadow._dry_river(err, ids, ["side"]) == "side"
    assert shadow._dry_river(err, ids, []) is None
    assert shadow._dry_river(err, ids[::-1], ["side"]) is None
    assert shadow._dry_river(ValueError("singular matrix"), ids, ["side"]) is None
    rdir, pub = region(tmp_path, days=21)
    (pub / "reach.json").write_text(json.dumps({"id": "delta", "flow_source": "dsm2 run current"}))
    calls = []

    def solve(cfg, path, days, then, *, region_dir, native_inflow=None):
        calls.append((path.name, days, native_inflow))
        if not native_inflow:
            raise shadow.DryCarriedRiver("side", str(err))
        return {"seconds": {}}

    monkeypatch.setattr(shadow, "run", solve)
    assert shadow.main([str(rdir), str(tmp_path / "runs"), str(pub)]) == 0
    assert calls == [("current", 21, None), ("current", 21, "side")]
    result = json.loads((pub / "shadow.json").read_text())
    assert result["ok"] and result["native_inflow"] == "side" and result["expanded_run_error"] == str(err)


def test_configured_restart_freezes_the_same_input_on_retry(tmp_path, monkeypatch):
    from contextlib import closing
    from types import SimpleNamespace
    from fdmr_store import Store

    rdir, pub = region(tmp_path)
    with (rdir / "dsm2.toml").open("a", encoding="utf-8") as f:
        f.write('salt_start = [{site="test", source="usgs"}]\n')
    (pub / "reach.json").write_text(json.dumps(
        {"id": "delta", "flow_source": "dsm2 run current", "now": "1970-01-02T06:00Z"}))
    path = tmp_path / "store.sqlite"
    with closing(Store(path)) as store:
        rows = [SimpleNamespace(t=t, value=500., qualifier=None) for t in (18000, 108000, 108001)]
        store.put_values("usgs", "test", "specific_conductance", "uS/cm", rows)

    starts = []

    def solve(*args, region_dir, salt_start, native_inflow=None):
        starts.append(salt_start)
        if not native_inflow:
            raise shadow.DryCarriedRiver("side", "dry")
        return {"seconds": {}}

    monkeypatch.setattr(shadow, "run", solve)
    assert shadow.main([str(rdir), str(tmp_path / "runs"), str(pub), "--store", str(path)]) == 0
    assert len(starts) == 2 and starts[0] is starts[1]
    assert starts[0]["readings"] == {"test": [(108000, 500.)]}


def test_no_shadow_without_its_setting_or_for_a_hindcast(tmp_path):
    rdir, pub = region(tmp_path, days=None)
    (pub / "reach.json").write_text(json.dumps({"id": "delta", "flow_source": "dsm2 run R"}), encoding="utf-8")
    assert shadow.main([str(rdir), str(tmp_path / "runs"), str(pub)]) == 0
    assert not (pub / "shadow.json").exists()

    (rdir / "dsm2.toml").write_text("[shadow]\ndays = 14\n", encoding="utf-8")
    (pub / "reach.json").write_text(json.dumps({"id": "delta", "flow_source": "dsm2 run 20261122T0000Z-asof"}), encoding="utf-8")
    assert shadow.main([str(rdir), str(tmp_path / "runs"), str(pub)]) == 0
    assert not (pub / "shadow.json").exists()


def test_expanded_network_moves_rule_flows_to_the_river_head(tmp_path, monkeypatch):
    from types import SimpleNamespace
    from datetime import date
    from fdmr_plugins import tidal_network
    from fdmr_plugins.flooded import ground
    from fdmr_runner import river_channels

    sec = ([-6., 6.], [60., 60.], [60., 72.])
    net = tidal_network.Network(2, [(0, 1, 2000., .03, [sec] * 3)], [], [], [10, 20], [1], [], [])
    run = tidal_network.Run(0, 300., 4, .6, [(1, [0.] * 4)], [(0, [5.] * 4)], [],
                            ([0., 0.], [([0.] * 3, [5.] * 3)], []))
    river = {"reach": "test", "node": 10, "manning": .035, "assumptions": [],
             "reaches": [{"to": None, "length_m": 5000.,
                          "points": [{"bed": b, "z": [b, b + 10], "w": [50., 50.], "p": [50., 70.]}
                                     for b in [4., 2., -1.]]}]}
    monkeypatch.setattr(river_channels, "load", lambda _: [river])
    seen = []
    monkeypatch.setattr(ground, "load", lambda folder, on: seen.append(on) or [])
    op = SimpleNamespace(controlled={"river": 0, "other": 1}, sections=net.channels)
    added, blocks, notes = shadow.expand(net, run, op, tmp_path, date(2024, 3, 1))
    assert added == [river] and blocks == [] and notes
    assert op.controlled == {"river": 2, "other": 1}
    assert run.inflow[0][0] == 2 and op.sections is net.channels and len(op.sections) == 2
    assert seen == [date(2024, 3, 1)]


def test_ec_checks_compare_utc_quarters_after_an_off_quarter_restart(tmp_path, monkeypatch):
    from types import SimpleNamespace
    from fdmr_plugins.dsm2 import output

    result = SimpleNamespace(grid=None, water=None, times=np.array([300, 900, 1800]),
                             stations=[("EC1", 0, 0.)], station_ec=np.array([[999.], [110.], [190.]]))
    called = []

    def reference(run, tool, part, kind, station, start, count):
        called.append((start, count))
        return [100., 200.]

    monkeypatch.setattr(output, "station_series", reference)
    cfg = {"output_a": "study", "ec_checks": [{"name": "A station", "output": "ec1"}]}
    rows = shadow.checks(cfg, tmp_path / "hydro.h5", tmp_path, result, None, 1, 5, "tool")
    assert called == [(900, 2)]
    assert rows[0]["values"] == 2 and rows[0]["rms_difference"] == 10.
