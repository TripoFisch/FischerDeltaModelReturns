"""Our own solver beside HYDRO in the live Delta cycle (fdmr_runner.shadow,
#120): the comparison it publishes, and that a shadow that fails says so
without failing anything else."""

import json

import numpy as np
import pytest

pytest.importorskip("fdmr_py")  # Godin's filter, as the cycle's net checks use it

from fdmr_runner import shadow  # noqa: E402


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


def test_no_shadow_without_its_setting_or_for_a_hindcast(tmp_path):
    rdir, pub = region(tmp_path, days=None)
    (pub / "reach.json").write_text(json.dumps({"id": "delta", "flow_source": "dsm2 run R"}), encoding="utf-8")
    assert shadow.main([str(rdir), str(tmp_path / "runs"), str(pub)]) == 0
    assert not (pub / "shadow.json").exists()
    (rdir / "dsm2.toml").write_text("[shadow]\ndays = 14\n", encoding="utf-8")
    (pub / "reach.json").write_text(json.dumps({"id": "delta", "flow_source": "dsm2 run 20261122T0000Z-asof"}), encoding="utf-8")
    assert shadow.main([str(rdir), str(tmp_path / "runs"), str(pub)]) == 0
    assert not (pub / "shadow.json").exists()
