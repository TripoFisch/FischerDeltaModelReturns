"""Numerical and decision regressions on small constructed examples and frozen output."""

from types import SimpleNamespace

import numpy as np
import pytest

from assessment import fraction, metric
from common_west import CASES, EMM
from compare_west import broad, relative
from diagnosis import M2, tidal
from envelope import envelope
from seed import interpolate, tidal_mean
from west_start import parallel, sample_in_arm


def test_earlier_only_equal_hours():
    t = np.arange(-24, 2) * 3600
    y = np.ones_like(t) * 130.0
    y[-1] = 99999.0
    assert tidal_mean(t, y, 0) == 130
    assert tidal_mean(t, y, -36000) is None
    y[:6] = np.nan
    assert tidal_mean(t, y, 0) is None


def test_missing_inconsistent_and_two_directions():
    need = [[200, 100], [210, 190], [240, 135]]
    assert envelope(120, need) == 200
    assert envelope(220, need) == 220
    assert envelope(120, [*need[:2], None]) == 120
    assert envelope(120, [*need[:2], [221, 250]]) == 120
    assert envelope(120, [*need[:2], [221, 250]], False) == 200
    assert envelope(300, [[210, 350], [230, 260], [224, 265]]) == 230
    with pytest.raises(ValueError):
        envelope(0, need[:2])


def test_interpolation_preserves_a_flat_field_and_handles_isolation():
    net = SimpleNamespace(
        up=np.array([0, 1, 3]),
        down=np.array([1, 2, 4]),
        length=np.array([20.0, 20.0, 10.0]),
        nodes=5,
        first=np.array([0, 2, 4]),
        last=np.array([1, 3, 4]),
        channel_of=np.array([0, 0, 1, 1, 2]),
        n=np.array([2, 2, 1]),
        pools=1,
        open_node=np.array([1]),
        open_pool=np.array([0]),
    )
    tr = SimpleNamespace(c=np.zeros(5), v=np.ones(5) * 10.0)
    for right in [100, 500]:
        cell, node, pool, count = interpolate(
            net, tr, [(0, 0, 100.0), (0, 0, 100.0), (1, 20, right)]
        )
        np.testing.assert_allclose(cell[:4], np.linspace(100, right, 9)[1::2])
        assert (
            count == 2
            and cell[-1] == 100
            and node[3] == 100
            and pool[0] == pytest.approx((100 + right) / 2)
        )


def test_parallel_preserves_config_and_refuses_disconnected_route():
    cfg = {"channels": [274, 275]}
    g = SimpleNamespace(
        channel_ids=[275, 215, 260],
        node_ids=[223, 76, 45],
        net=SimpleNamespace(
            up=[0, 0, 1], down=[2, 1, 2], first=[0, 1, 2], last=[0, 1, 2]
        ),
    )
    tr = SimpleNamespace(v=np.ones(3))
    assert parallel(g, tr, cfg)["channels"] == [274, 275, 215, 260]
    assert cfg == {"channels": [274, 275]}
    g.net.down[2] = 0
    with pytest.raises(ValueError):
        parallel(g, tr, cfg)


def test_projection_and_network_guard():
    g = SimpleNamespace(
        channel_ids=[495],
        node_ids=[416, 353],
        net=SimpleNamespace(up=[0], down=[1], length=[1273.1496]),
    )
    assert sample_in_arm(g, (EMM, 0, 1273.1496))[2] == pytest.approx(1002.74497)
    assert sample_in_arm(g, ("Other", 0, 200.0)) == ("Other", 0, 200.0)
    with pytest.raises(ValueError):
        sample_in_arm(g, (EMM, 0, 1100.0))


def test_missing_intervals_and_phase_sign():
    t = np.arange(1344) * 900
    obs = 230 + 80 * np.cos(t / 3600 * 2 * np.pi / M2)
    obs[12::10] = np.nan
    y = 245 + 90 * np.cos((t / 3600 + 1.2) * 2 * np.pi / M2)
    v = tidal(t, obs, y)
    assert v["amplitude_error"] == pytest.approx(10)
    assert v["delay"] == pytest.approx(-1.2)
    obs[400:] = np.nan
    assert tidal(t, obs, y) is None
    assert fraction(np.array([2.0, 2.0, 3.0, -3.0]), 2) == pytest.approx(8 / 26)


def test_site_losses_veto_target_gains_and_holding_reversals():
    report = metric("joint-scores.json")
    assert broad(report, "bounded")["broad"]
    selected = report["aug19"]["week2"][EMM]
    assert relative(selected, "bounded") < 0
    selected["bounded"]["rmse"] = selected["prior"]["rmse"] * 1.06
    assert not broad(report, "bounded")["broad"]
    for d in report.values():
        for r in d["week2"].values():
            if r["eligible"]:
                r["bounded"]["rmse"] = r["prior"]["rmse"]
    selected["bounded"]["rmse"] = 1.01 * selected["prior"]["rmse"]
    selected["hold"]["rmse"] = 1.005 * selected["prior"]["rmse"]
    assert not broad(report, "bounded")["broad"]


def test_anchors_and_mass():
    for case in CASES:
        for seed in ("graph", "flat"):
            d = metric(case + "-" + seed + ".json")
            z = d["warm"]
            assert all(x[-1] <= z["cold_at"] < z["first_own"] for x in z["gauges"])
            assert max(z["warm_residual"], z["issue_residual"], d["residual"]) < 1e-6
        v = metric(case + "-verified.json")
        assert v["max_difference"] < 1e-5 and v["minimum"] >= 0
        assert (v["pool_after"] != v["pool_before"]) == (case == "aug19")


def test_frozen_decisions():
    assert metric("robustness.json")["promote"]
    assert metric("background-checks.json")["pass"]
    assert not metric("start-decision.json")["graph"]["pass"]
    assert not metric("start-decision.json")["flat"]["broad"]
