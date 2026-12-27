"""Only observed, connected, pre-issue water can change the initial EC."""
import tomllib
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from fdmr_plugins.dsm2 import qual_driver as qd
from fdmr_plugins.dsm2 import shadow_transport as shadow
from fdmr_plugins.transport import Network, Transport, salt_restart, state

CLOCK = np.arange(301) * 300
ISSUE = int(CLOCK[-1])
PATCH = {"site": "test", "channel": 10, "channels": [10], "length_m": 0}


def readings(value):
    return [(t, value) for t in CLOCK[12::12]]


def test_window_and_coverage():
    model = np.full(CLOCK.size, 500.)
    def check(rows):
        return salt_restart.innovation(CLOCK, model, rows)
    paired = readings(600) + [(ISSUE-1, 620), (ISSUE-2, 580), (ISSUE+1, 5000), (0, 5000)]
    assert check(paired) == dict(hours=25, observed=600., model=500., difference=100.)
    for rows in ([], readings(600)[:-4], readings(600)[9:], readings(600)[::2],
                 readings(0), readings(np.nan), readings(1800)):
        assert "skipped" in check(rows)


def grid_and_block():
    net = Network(5, [0, 1, 3], [1, 2, 4], [200, 400, 200], [0, 0, 0], cell_length=100)
    g = SimpleNamespace(net=net, channel_ids=[10, 20, 30])
    return g, Transport(net, [200., 400., 200.], conc=500.)


def test_deployed_reaches_match_both_frozen_trials():
    import json

    root = Path(__file__).resolve().parents[2]
    folder = root / "regions/sf-bay-delta"
    config = tomllib.loads((folder / "dsm2.toml").read_text(encoding="utf-8"))["shadow"]
    evidence = root / "tools/validation/scorecard_20261225/twentyfifth/selection.md"
    frozen = json.loads(evidence.read_text(encoding="utf-8").split("```json")[1].split("```")[0])
    assert config["salt_start"] == frozen["south"] + frozen["marsh"]
    assert config["salt_split"] == dict(tributary=258, preferred=144, other=145, requires=["OH4", "VCU"])
    assert config["salt_approach"] == dict(site="381142122015801", from_up=[522], from_down=[515],
                                           mixing=522)


def test_only_the_connected_water_changes_and_the_increment_is_booked():
    grid, tr = grid_and_block()
    start = tr.mass()
    history = np.full((len(CLOCK), 3), 500.)
    point = dict(PATCH, channels=[10, 20], length_m=200.)
    info = salt_restart.initialize(grid, tr, CLOCK, history, [point], {"test": readings(600)})
    assert 500 < tr.c[5] < tr.c[2] < tr.c[1] < 600
    assert np.all(tr.c[6:] == 500.)
    assert info["added"] == pytest.approx(tr.mass()-start)
    assert tr.added == info["added"]
    assert np.all(tr.v == 100.)
    for bad in ([PATCH, PATCH], [dict(PATCH, channels=[10, 30])]):
        before = tr.c.copy()
        with pytest.raises(ValueError):
            salt_restart.initialize(grid, tr, CLOCK, history, bad, {"test": readings(600)})
        np.testing.assert_equal(tr.c, before)


def test_cell_bound_and_dry_missing_fallback():
    grid, tr = grid_and_block()
    tr.c[:2] = [25., 975.]
    history = np.full((len(CLOCK), 3), 500.)
    assert salt_restart.initialize(grid, tr, CLOCK, history, [PATCH], {})["added"] == 0
    tr.v[1] = 0
    salt_restart.initialize(grid, tr, CLOCK, history, [PATCH], {"test": readings(200)})
    assert tr.c[0] == pytest.approx(25/3)
    assert tr.c[1] == 975.


def test_once_at_issue_then_transport_carries_salt(monkeypatch):
    # Quiet channel throughout the analysis window. After issue a steady
    # inflow flushes it into a second channel with no input gauge.
    n = len(CLOCK)+12
    net = Network(3, [0, 1], [1, 2], [200, 200], [0, 0], 0, [], [0, 2], 100)
    grid = qd.Grid(net, [0, 1, 2], [10, 20], [], [], np.array([], int), np.array([], bool),
                   [], net.length, 0, 300)
    blank = np.empty((n, 0))
    flow = np.zeros((n, 2, 2))
    flow[len(CLOCK):] = .05
    volumes = np.full((n, 2), 200.)
    water = state.State(0, 300, flow, volumes, blank, blank, blank)
    points = SimpleNamespace(blocks=[], z=[np.ones((n, 2))]*2)
    src = qd.Sources({}, {0: np.full(n, 500.)}, [])
    def prepare(*args, **kwargs):
        return shadow.Prepared(grid, water, src, Transport(net, volumes[0], conc=500.), {}, [])
    monkeypatch.setattr(shadow, "prepare", prepare)
    data = dict(stations=[PATCH], readings={"test": readings(600)}, issue=ISSUE, captured_at=ISSUE)
    args = None, 0, None, SimpleNamespace(steps=n-1), None, points, None, None, None
    ref = shadow.solve(*args)
    out = shadow.solve(*args, salt_start=data)
    assert np.all(out.channel_ec[out.times<ISSUE] == 500.)
    np.testing.assert_equal(out.channel_ec[out.times==ISSUE], [[590., 500.]])
    assert 500 < out.channel_ec[-1, 0] < 590
    assert out.channel_ec[-1, 1] > 500
    np.testing.assert_equal(out.channel_level, ref.channel_level)
    assert out.checks["salt_start"]["added"] == pytest.approx(18_000.)
    assert out.checks["solver"]["assimilated"] == pytest.approx(18_000.)
    assert abs(out.checks["solver"]["unaccounted"]) < 1e-7
    # The channel is quiet before issue. Future flow must not set the mixing length.
    ext = dict(site="test", from_up=[20], from_down=[], mixing=20)
    updated = shadow.solve(*args, salt_start=dict(data, approach=ext))
    assert updated.checks["salt_start"]["gauges"][0]["mix_length"] == 0.
    assert updated.checks["solver"]["assimilated"] == pytest.approx(27_000.)
    np.testing.assert_equal(updated.channel_ec[updated.times==ISSUE], [[590., 545.]])
    np.testing.assert_equal(updated.channel_level, ref.channel_level)
    skipped = shadow.solve(*args, salt_start=dict(data, readings={}))
    np.testing.assert_equal(skipped.channel_ec, ref.channel_ec)
    with pytest.raises(ValueError, match="solver step"):
        shadow.solve(*args, salt_start=dict(data, issue=ISSUE+1))


def test_fading_approaches_face_the_marsh_without_changing_water():
    from fdmr_plugins.transport.salt_approach import extend

    net = Network(4, [1, 2, 0], [2, 3, 1], [200]*3, [1]*3, cell_length=100)
    grid = SimpleNamespace(net=net, channel_ids=[10, 20, 30])
    history = np.full((len(CLOCK), 3), 500.)
    volumes = np.full_like(history, 200.)
    flows = np.zeros((*history.shape, 2))
    flows[::2, 1] = .08
    config = dict(site="test", from_up=[20], from_down=[30], mixing=20)

    def run(config, obs):
        tr = Transport(net, volumes[0], conc=500.)
        start = tr.mass()
        info = salt_restart.initialize(grid, tr, CLOCK, history, [PATCH], obs)
        extend(grid, tr, volumes, flows, [PATCH], info, config)
        assert tr.added == pytest.approx(tr.mass()-start)
        assert info["gauges"][0].get("added", 0.) == info["added"] == tr.added
        return tr, info["gauges"][0]

    tr, entry = run(config, {"test": readings(600)})
    np.testing.assert_allclose(tr.c, [590., 590., 567.5, 522.5, 522.5, 567.5])
    np.testing.assert_equal(tr.net.dispersion, [1., 50., 1.])
    assert entry["mix_length"] == 50.
    assert np.all(net.dispersion == 1) and np.all(volumes == 200)
    quiet, skipped = run(config, {})
    assert "mix_length" not in skipped and quiet.net is net and np.all(quiet.c == 500.)
    for bad in [dict(config, from_down=[20]), dict(config, from_up=[10]), dict(config, mixing=10)]:
        with pytest.raises(ValueError):
            run(bad, {"test": readings(600)})


def test_tidal_excursion_ignores_the_mean_flow():
    from fdmr_plugins.transport.salt_approach import mixing_length

    net = SimpleNamespace(length=[1000], dispersion=[5.])
    volume = np.full(2, 1000.)
    flow = np.array([[-.01, -.01], [.01, .01]])
    for offset in (0., 1.):
        assert mixing_length(net, 0, volume, flow + offset) == pytest.approx(.01*44712/(2*np.pi))
    assert mixing_length(net, 0, volume, flow*0) == 5.
    with pytest.raises(ValueError):
        mixing_length(net, 0, volume*0, flow)
