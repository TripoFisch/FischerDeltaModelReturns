import numpy as np
import pytest

from fdmr_runner import levels


def test_a_late_smaller_tide_on_another_datum():
    step = 900
    t = np.arange(4 * 96) * step
    measured = 1.0 * np.sin(2 * np.pi * t / 44_712) + 5.0  # a local datum, 5 m up
    model = 0.8 * np.sin(2 * np.pi * (t - 1800) / 44_712)  # 30 minutes late, 80% of the range
    got = levels.compare(model, measured, step)
    assert got["lag_min"] == 30 and got["range_ratio"] == pytest.approx(0.8, abs=0.02)
    assert got["mean_offset_m"] == pytest.approx(-5.0, abs=0.05) and 0.0 < got["rms_m"] < 1.0


def test_too_little_overlap_is_no_check():
    step = 900
    model = np.sin(np.arange(96) / 5.0)
    measured = np.full(96, np.nan)
    measured[:20] = 0.0
    assert levels.compare(model, measured, step) is None


def test_a_gauge_beside_a_gate_stays_on_the_documented_channel(tmp_path):
    import json
    from fdmr_runner.overlays import NetworkValues

    # The input lands on the gated arm. The main channel is 40 m away.
    (tmp_path / "geometry").mkdir()
    path = tmp_path / "geometry" / "test.json"
    arms = [(10, [[0, 0], [1, 0]]), (42, [[0, .00036], [1, .00036]])]
    st = {"lon": .1, "lat": 0}
    target = {"reach": "test", "id": 42}
    for order in (arms, arms[::-1]):
        path.write_text(json.dumps({"lines": [line for _, line in order],
                                    "elements": [{"id": k} for k, _ in order]}))
        lookup = NetworkValues(tmp_path, {"id": "test"}, [])
        assert lookup.station_channel(st)[0] == order.index(arms[0])
        idx, km = lookup.station_channel(dict(st, model_channel=target))
        assert idx == order.index(arms[1]) and km == pytest.approx(.04, abs=.001)
        assert lookup.station_channel(dict(st, model_channel=dict(target, id=901)))[1] == np.inf
        assert lookup.station_channel(dict(st, model_channel=dict(target, reach="lake")))[1] == np.inf
        lookup.skip = frozenset([idx])
        assert lookup.station_channel(dict(st, model_channel=target))[1] == np.inf


def test_delta_gate_station_matches_the_existing_water_quality_register():
    import tomllib
    from pathlib import Path
    from fdmr_runner import overlays

    region = Path(__file__).resolve().parents[2] / "regions/sf-bay-delta"
    st = next(s for s in overlays.load(region)["stations"] if s["site"] == "MSL")
    cfg = tomllib.loads((region / "dsm2.toml").read_text(encoding="utf-8"))
    gauge = next(g for g in cfg["assimilation"]["stations"] if g["site"] == st["site"])
    assert st["model_channel"] == {"reach": "delta", "id": gauge["channel"]}
