"""Wave travel is anchored to stations, not the sequence of containing cells."""

import numpy as np
import pytest
from fdmr_plugins.river_routing import model
from fdmr_runner import ensemble
from fdmr_store import Value

SHAPE = model.ChannelShape(1.0, 1.0, 1.0, 0.0, 1.0, 1.0, 1)  # 1 m/s water, 1.5 m/s wave


def test_ramp_from_downstream_gauge_is_delayed_beyond_it():
    t = np.arange(120)
    x = [0.0, 4500.0, 18100.0]
    gs = [model.GaugeRecord(a, SHAPE, (50 + t - a / 1350).tolist()) for a in x]
    field = model.build(35000, gs, 0, 900)
    for k, e in enumerate(field.elements):
        assert field.flow[60][k] == pytest.approx(110 - e.mid / 1350, abs=1e-10)
    assert field.flow[60][4] == gs[1].flow[60]
    assert model.travel_times(35000, list(reversed(gs))) == pytest.approx(
        [a / 1.5 for a in reversed(x)]
    )


def test_pulse_and_join_keep_their_volume_and_origin():
    n = 150
    pulse = [9.0 if i == 30 else 0.0 for i in range(n)]
    q = [40.0 + a for a in pulse]
    gs = [
        model.GaugeRecord(0.0, SHAPE, [40.0] * n),
        model.GaugeRecord(4500.0, SHAPE, q),
    ]
    f = model.build(18000.0, gs, 0, 900, inflows=[(7225.0, pulse)])
    for k, e in enumerate(f.elements[4:], start=4):
        v = np.asarray(f.flow)[:, k] - 40.0
        origins = [4500.0] if e.mid < 7225 else [4500.0, 7225.0]
        assert v.sum() * 900 == pytest.approx(8100.0 * len(origins))
        mean_time = (np.arange(n) - 30) @ v * 900 / v.sum()
        assert mean_time == pytest.approx((e.mid - np.mean(origins)) / 1.5, abs=1e-8)
        assert np.array(f.area)[:, k] * np.array(f.velocity)[:, k] == pytest.approx(
            v + 40.0
        )


def test_subcell_segment_speed_and_nondrawn_gauge():
    # The first two stations occupy a single kilometre. The last lies beyond the draw limit.
    gs = [model.GaugeRecord(x, SHAPE, [40.0] * 8) for x in (100.0, 350.0, 3600.0)]
    clock = model.wave_clock(3000, gs, wave_scale=[2.0, 0.5], water_factor=[1.0, 0.5])
    assert clock(100.0) == pytest.approx(0.0)
    assert clock(350.0) == pytest.approx(500 / 1.5)
    assert clock(3600.0) == pytest.approx((500 + 3250) / 1.5)
    assert clock(1100.0) - clock(350.0) == pytest.approx(500.0)


def test_single_gauge_above_and_below_respects_native_horizon():
    issue = 1795089600
    targets = [issue + 3600 * i for i in range(13)]
    src = ensemble.Series(issue, issue, (1, 2), {t: (40.0, 50.0) for t in targets})
    g = ensemble.RiverGauge(6500.0, SHAPE, [Value(issue, 40.0)], src)
    r = ensemble.route_river(
        10000,
        [g],
        {"above": 500.0, "on": 6500.0, "below": 9500.0},
        targets[-1],
        warmup=3600,
    )
    # Above needs data 4000 seconds ahead. The on-gauge and downstream points do not.
    assert max(r["above"].values) == targets[-3]
    assert max(r["on"].values) == max(r["below"].values) == targets[-1]


def test_existing_hindcast_scripts_still_receive_times_at_element_ends():
    gauges = [model.GaugeRecord(250.0, SHAPE, [40.0])]
    cells = model.elements_for(4000)
    _, _, _, ends = model._waves(cells, gauges, [[40.0]], [1.0], [1.0])
    assert ends == pytest.approx([e.end / 1.5 for e in cells])
