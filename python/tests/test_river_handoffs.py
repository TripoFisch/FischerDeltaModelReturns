"""Tributary discharge must enter once, only where no gauge already holds it."""

from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from fdmr_plugins.river_routing import model
from fdmr_plugins.river_routing.channel import ChannelShape
from fdmr_runner import scenario
from fdmr_runner.region import load_region
from fdmr_runner.river_handoffs import downstream_order, routed_changes, tributary_inflows

SHAPE = ChannelShape(20, 0.6, 8, 0.3, 1, 1, 10)


def region(*handoffs):
    return SimpleNamespace(
        reaches=[{"id": name, "kind": "river-routing"} for name in ("main", "side")],
        handoffs=list(handoffs or ({"from": "side", "to": "main"},)),
    )


def inflows(at=6500, flow=None, last=4000, **kwargs):
    return tributary_inflows(
        kwargs.get("region", region()), "main", last, 10000, 96,
        kwargs.get("done", {"side": (np.full(96, 20.) if flow is None else flow, None)}),
        lambda source, target: at,
        last_field_mid_m=9500,
    )


def test_added_flow_changes_only_downstream_elements_and_closes_q_equals_av():
    routed, assumptions = inflows()
    records = [model.GaugeRecord(x, SHAPE, [100.] * 96) for x in (0, 4000)]
    before = model.build(10000, records, 0, 900)
    after = model.build(10000, records, 0, 900, inflows=routed)
    for e, el in enumerate(after.elements):
        expected = 120 if el.mid >= 6500 else 100
        assert np.asarray(after.flow)[:, e] == pytest.approx(expected)
        assert np.asarray(after.area)[:, e] * np.asarray(after.velocity)[:, e] == pytest.approx(expected)
    assert np.asarray(before.flow)[:, -1] == pytest.approx(100)
    assert "modelled mouth" in assumptions[0]["how"]


@pytest.mark.parametrize("at", [0, 3999, 4000])
def test_gauge_already_includes_upstream_or_coincident_tributary(at):
    assert inflows(at, done={}) == ([], [])


@pytest.mark.parametrize("handoff", [
    {"from": "side", "to": "main", "node": 4},
    {"from": "side", "to": "main", "share": 0.5},
    {"from": "side", "to": "main", "share": 0},
    {"from": "network", "to": "main"},
    {"from": "side", "to": "other"},
])
def test_other_interfaces_are_not_added(handoff):
    assert inflows(region=region(handoff), done={}) == ([], [])


def test_missing_required_tributary_is_not_silently_zero():
    with pytest.raises(ValueError, match="requires routed flow"):
        inflows(done={})


@pytest.mark.parametrize("flow", [[1.] * 95, [float("nan")] * 96, [-1.] * 96])
def test_incomplete_or_invalid_tributary_is_not_published(flow):
    with pytest.raises(ValueError, match="cover this cycle"):
        inflows(flow=flow)


def test_duplicate_and_outside_handoffs_fail():
    with pytest.raises(ValueError, match="duplicate"):
        inflows(region=region(*([{"from": "side", "to": "main"}] * 2)))
    with pytest.raises(ValueError, match="outside"):
        inflows(at=10001)


@pytest.mark.parametrize("at", [9500.01, 9900, 10000])
def test_terminal_half_cell_is_rejected_instead_of_silently_losing_flow(at):
    with pytest.raises(ValueError, match="beyond its last flow sample"):
        inflows(at=at)


def test_tributary_pulse_is_delayed_downstream_and_not_created_upstream():
    pulse = np.zeros(96)
    pulse[20:30] = 20
    routed, _ = inflows(flow=pulse)
    records = [model.GaugeRecord(x, SHAPE, [100.] * 96) for x in (0, 4000)]
    field = model.build(10000, records, 0, 900, inflows=routed)
    q = np.asarray(field.flow)
    assert q[:, :6] == pytest.approx(100)
    assert q[:, 6] - 100 == pytest.approx(pulse)
    added = q[:, -1] - 100
    assert added.sum() == pytest.approx(pulse.sum())
    assert np.dot(np.arange(96), added) / added.sum() > 24.5


@pytest.mark.parametrize("join", [2000, 6500])
def test_scenario_change_enters_exactly_once_above_or_below_last_gauge(join):
    records = [model.GaugeRecord(x, SHAPE, [100.] * 96) for x in (0, 4000)]
    gauges = [SimpleNamespace(role=role, source="test", site=str(i), parameter="discharge")
              for i, role in enumerate(("release", "main"))]
    incoming = [scenario.Joined("main", join, 0, 900, [5.] * 96, "side")]
    changed, _, mouth_change = scenario.carried_on(records, gauges, [], 0, 900, 10000, incoming=incoming)
    routed, _ = inflows(join, flow=[25.] * 96)
    field = model.build(10000, changed, 0, 900, inflows=routed)
    # Upstream joins are already contained in the base main-gauge flow 100;
    # a below-gauge tributary is absent from it and contributes its full 25.
    assert np.asarray(field.flow)[:, -1] == pytest.approx(105 if join <= 4000 else 125)
    assert mouth_change == pytest.approx([5.] * 96)


def test_feather_topology_requires_bear_but_not_yuba():
    import json
    from pathlib import Path

    from fdmr_plugins.river_routing.centreline import Centreline, nearest
    from fdmr_runner.region import load_region

    path = Path(__file__).resolve().parents[2] / "regions/sf-bay-delta"
    geo = json.loads((path / "feather.json").read_text())
    line = Centreline(geo["coords"], geo["chainage_m"])

    def at(source, target):
        mouth = json.loads((path / f"{source}.json").read_text())["coords"][-1]
        return nearest(line, *mouth)[0]

    routed, notes = tributary_inflows(load_region(path), "feather", max(geo["gauges_m"].values()),
                                    geo["model_length_m"], 2, {"bear": ([10., 20.], None)}, at,
                                    last_field_mid_m=model.elements_for(geo["model_length_m"])[-1].mid)
    assert len(routed) == 1
    assert routed[0][0] == pytest.approx(75291.1, abs=1)
    assert notes[0]["input"] == "routed tributary: bear"


def test_yolo_adds_putah_once_while_cache_is_already_in_woodland_gauge():
    import json
    import tomllib
    from pathlib import Path

    from fdmr_runner.publish import centreline_join
    from fdmr_runner.region import load_region

    path = Path(__file__).resolve().parents[2] / "regions/sf-bay-delta"
    geo = json.loads((path / "yolo.json").read_text())
    loaded = load_region(path)
    assert [g.site for g in loaded.gauges_for("yolo") if g.role in ("release", "main")] == ["11453000"]
    routed, _ = tributary_inflows(loaded, "yolo", 0., geo["model_length_m"], 2,
                                  {"putah": ([5., 7.], None)},
                                  lambda source, target: centreline_join(path, source, target),
                                  last_field_mid_m=model.elements_for(geo["model_length_m"])[-1].mid)
    assert routed == [(19491.6, [5., 7.])]
    virtual = tomllib.loads((path / "virtual_gauges.toml").read_text())["gauge"]
    dry_creek = next(g for g in virtual if g["id"] == "dry-creek-putah")
    assert dry_creek["reach"] == "putah"
    assert not any(g["reach"] == "yolo" for g in virtual)


@pytest.mark.parametrize("changed", [False, True])
def test_publisher_writes_full_tributary_flow_into_native_field_files(tmp_path, changed):
    import json
    import time

    import fdmr_py
    from fdmr_runner import publish
    from fdmr_runner.region import load_region
    from fdmr_store import ChannelMeasurement, Store, Value

    (tmp_path / "region.toml").write_text('''
id = "test-handoff"
name = "Synthetic river join"
timezone = "UTC"
gauge_source = "usgs"
[[reaches]]
id = "main"
kind = "river-routing"
bed_slope = 0.001
certainty = { solid_days = 0, floor = 0.2 }
[[reaches]]
id = "side"
kind = "river-routing"
bed_slope = 0.001
certainty = { solid_days = 0, floor = 0.2 }
[[gauges]]
reach = "main"
site = "A"
name = "A"
role = "release"
[[gauges]]
reach = "main"
site = "B"
name = "B"
role = "main"
[[gauges]]
reach = "side"
site = "C"
name = "C"
role = "release"
[[handoffs]]
from = "side"
to = "main"
''')
    main = {"coords": [[0, 0], [0.04, 0], [0.065, 0], [0.1, 0]],
            "chainage_m": [0, 4000, 6500, 10000], "gauges_m": {"B": 4000}, "model_length_m": 10000}
    side = {"coords": [[0.065, 0.02], [0.065, 0]],
            "chainage_m": [0, 2000], "gauges_m": {}, "model_length_m": 2000}
    for name, geo in (("main", main), ("side", side)):
        (tmp_path / f"{name}.json").write_text(json.dumps(geo))
    store = Store(tmp_path / "observations.sqlite")
    now = int(time.time()) // 86400 * 86400
    t0, end = now - 86400, now + 86400
    for site, q in (("A", 100.), ("B", 100.), ("C", 20.)):
        store.put_values("usgs", site, "discharge", "m3/s",
                         [Value(t, q) for t in range(t0, now + 1, 900)])
        store.put_channel_measurements("usgs", site,
                                       [ChannelMeasurement(now - i * 86400, float(x), SHAPE.area(x),
                                                           SHAPE.width(x), SHAPE.velocity(x))
                                        for i, x in enumerate(range(10, 210, 10))])
    out = tmp_path / "published"
    (out / "geometry").mkdir(parents=True)
    done, joined = {}, {}
    loaded = load_region(tmp_path)
    releases = [scenario.Release("side", 25., t0)] if changed else []
    for reach in ("side", "main"):
        entry, _, _ = publish.publish_river(tmp_path, loaded, store, out, reach, t0, now, end, 1,
                                            {}, None, {}, done, hindcast=True, releases=releases, joined=joined)
    expected = 125. if changed else 120.
    assert done["main"][0] == pytest.approx(expected)
    files = sorted((out / "main").glob("*.fdf"))
    assert files
    for file in files:
        _, _, count, _, steps, _, _, fields = fdmr_py.read_field_file(str(file))
        arrays = {name: np.asarray(values).reshape(steps, count) for name, _, values in fields}
        assert arrays["flow"][:, -1] == pytest.approx(expected)
        assert arrays["flow"][:, 0] == pytest.approx(100.)
        assert arrays["area"] * arrays["velocity"] == pytest.approx(arrays["flow"], rel=2e-6)
    assert any(a["input"] == "routed tributary: side" for a in entry["assumptions"])


def test_every_routed_handoff_runs_after_its_source():
    roots = sorted((Path(__file__).resolve().parents[2] / "regions").glob("*/region.toml"))
    assert roots
    for path in roots:
        water = load_region(path.parent)
        order = downstream_order(water)
        assert set(order) == {r["id"] for r in water.reaches if r.get("kind") == "river-routing"}
        for h in water.handoffs:
            if "node" not in h and h["from"] in order and h["to"] in order:
                assert order.index(h["from"]) < order.index(h["to"]), (path, h)


def test_long_chain_cycles_and_tidal_nodes():
    water = region()
    water.reaches = [{"id": str(i), "kind": "river-routing"} for i in range(35)]
    water.handoffs = [{"from": str(i), "to": str(i + 1)} for i in range(34)]
    water.handoffs.append({"from": "34", "to": "0", "node": 2})
    assert downstream_order(water, ["0"]) == [str(i) for i in range(35)]
    water.handoffs[-1].pop("node")
    with pytest.raises(ValueError, match="routed river cycle"):
        downstream_order(water)


def test_both_branches_receive_their_share_in_either_declaration_order():
    water = load_region(Path(__file__).resolve().parents[2] / "regions" / "rhine-meuse")
    order = downstream_order(water, ["bovenrijn"])
    assert order[:2] == ["bovenrijn", "pannerdensch"]
    assert set(order[2:]) == {"waal", "nederrijn", "ijssel"}
    fractions = {"millingenaanderijn": 0.7, "pannerden.pannerdenschkanaal": 0.3,
                 "arnhem.nederrijn": 0.6, "westervoort.1": 0.4}
    change = [10., -2., 0.]
    for _ in range(2):
        flows = {"bovenrijn": change}
        for reach in order:
            flows.update(routed_changes(water, reach, flows[reach], lambda cfg: fractions[cfg["site"]]))
        assert flows["waal"] == pytest.approx([7., -1.4, 0.])
        assert flows["nederrijn"] == pytest.approx([1.8, -0.36, 0.])
        assert flows["ijssel"] == pytest.approx([1.2, -0.24, 0.])
        assert np.sum([flows[key] for key in order[2:]], axis=0) == pytest.approx(change)
        water.handoffs.reverse()


def test_incomplete_or_bad_split_cannot_silently_redirect_the_whole_change():
    water = region({"from": "side", "to": "main", "share": {"site": "a"}})
    with pytest.raises(ValueError, match="two distinct"):
        routed_changes(water, "side", [1.], lambda _: 1.)
    water.reaches.append({"id": "other", "kind": "river-routing"})
    water.handoffs.append({"from": "side", "to": "other", "share": {"site": "b"}})
    for value in (0.4, float("nan"), float("inf")):
        with pytest.raises(ValueError, match="inconsistent"):
            routed_changes(water, "side", [1.], lambda _: value)
