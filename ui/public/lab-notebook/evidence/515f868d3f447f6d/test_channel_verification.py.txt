"""Optional EC checks collect observations, with no numerical input role."""
from copy import deepcopy
import json
from types import SimpleNamespace

import pytest

from fdmr_runner import delta, fetch, ledger, overlays
from fdmr_store import Store, Value

NOW = 50 * 86400
EC = "specific_conductance"
POINT = [0.004, 0.0]  # 40 percent of the way along a deliberately non-uniform line.
METER = dict(name="Canal", source="cdec", site="A", parameter=EC, duration="E",
             channel=27, distance=400 / .3048)
GEOMETRY = dict(elements=[dict(id=27, up=1, down=2, start_m=0., end_m=1000.)],
                nodes=[dict(id=1, lon=0., lat=0.), dict(id=2, lon=.01, lat=0.)],
                lines=[[[0., 0.], [.001, 0.], [.01, 0.]]])


def settings(*sites):
    return {"reach": "fork", "conductance_verification": {s: POINT for s in sites},
            "assimilation": {"use": False, "stations": [dict(METER, site=s) for s in sites]}}


def test_explicit_register_reuses_channel_and_never_activates_assimilation(monkeypatch):
    cfg = settings("A")
    obs = {"conductance_verification": cfg.pop("conductance_verification")}
    before = deepcopy(cfg)
    monkeypatch.setattr(delta, "load", lambda _: cfg)
    assert not delta.feeds(None)
    assert delta.feeds(None, obs) == [dict(METER, point=POINT, verification_only=True)]
    assert cfg == before
    cfg["assimilation"]["use"] = True
    assert delta.feeds(None, obs) == [METER]  # no duplicate fetch
    cfg["assimilation"]["use"] = False
    cfg["ec_checks"] = [METER]
    assert delta.feeds(None, obs) == [METER]
    assert not delta.conductance_checks(cfg, {})


@pytest.mark.parametrize("patch", [{"parameter": "discharge"}, {"source": "other"},
                                   {"duration": "D"}, {"site": "unlisted"}])
def test_unrecognised_series_is_never_added(patch):
    cfg = settings("A")
    cfg["assimilation"]["stations"][0].update(patch)
    assert not delta.conductance_checks(cfg, cfg)
    cfg = settings("A")
    cfg["assimilation"]["held_out"] = [METER]
    assert not delta.conductance_checks(cfg, cfg)
    cfg = settings("A")
    cfg["conductance_verification"]["A"] = [0, 100]
    assert not delta.conductance_checks(cfg, cfg)


def test_queue_separates_backfills_from_warm_series_and_skips_existing(monkeypatch):
    cfg = settings("A", "B", "C", "D", "E")
    monkeypatch.setattr(delta, "load", lambda _: cfg)
    start = NOW - 8 * fetch.DAY
    store, asked, tasks = Store(), [], []
    for site, last in [("A", NOW - 12 * 3600), ("B", NOW - 5 * 3600), ("D", NOW - 60)]:
        store.put_values("cdec", site, EC, "uS/cm", [Value(start, 110), Value(last, 120)])

    def many(group, pars, first, end, frequency):
        asked.append((group, pars, first, end, frequency))
        return {}

    plan = SimpleNamespace(now=NOW, start=start, gauges_too=True, fresh_s=3600, store=store, region_dir=None,
                           overlays={"stations": [dict(site="E", duration="E", source="cdec")],
                                     "conductance_verification": cfg.pop("conductance_verification")},
                           cdec=SimpleNamespace(fetch_many=many),
                           attempt=lambda label, task: tasks.append((label, task)))
    fetch.plan_delta_feeds(plan)
    assert len(tasks) == 2
    for label, task in tasks:
        assert fetch.host_of(label) == "cdec.water.ca.gov"
        task()
    assert sorted(asked) == [(["A", "B"], [EC], NOW - 12 * 3600 + 1, NOW, "E"),
                             (["C"], [EC], start, NOW, "E")]
    plan.gauges_too = False
    fetch.plan_delta_feeds(plan)
    assert len(tasks) == 2


def verify(store, *, meter=METER, point=POINT, geom=GEOMETRY, prior=()):
    return ledger._channel_conductance([dict(meter, point=point)], "fork", geom, store, NOW, prior)


def test_ledger_uses_only_supported_issued_channels(monkeypatch, tmp_path):
    monkeypatch.setattr(overlays, "load", lambda _: {"conductance_verification": {"A": POINT}})
    monkeypatch.setattr(ledger, "load_region", lambda _: SimpleNamespace(gauges=[]))
    monkeypatch.setattr(overlays, "model_lookups", lambda *a, **kw: [])
    monkeypatch.setattr(delta, "load", lambda _: settings("A"))
    store = Store()
    store.put_values("cdec", "A", EC, "uS/cm", [Value(NOW, 100)])
    (tmp_path / "geometry").mkdir()
    (tmp_path / "geometry" / "fork.json").write_text(json.dumps(GEOMETRY))
    reach = dict(id="fork", quality_fields=["ec"])

    def points():
        return ledger.check_points(tmp_path, tmp_path, {"now": NOW, "reaches": [reach]}, store)

    assert points() == [dict(reach="fork", source="cdec", site="A", name="Canal", parameter=EC,
                             field="ec", element=0)]
    assert not verify(store, prior=points())
    reach["quality_fields"] = ["salinity"]
    assert not points()


@pytest.mark.parametrize("unit,values", [
    ("ppm", [Value(NOW, 30)]), ("uS/cm", []), ("uS/cm", [Value(NOW, None)]),
    ("uS/cm", [Value(NOW + 1, 400)]), ("uS/cm", [Value(1, 5)]),
])
def test_ledger_checks_units_and_existing_nonmissing_reading_at_issue(unit, values):
    store = Store()
    store.put_values("cdec", "A", EC, unit, values)
    assert not verify(store)


def test_no_relocation_to_another_channel_or_other_end():
    store = Store()
    store.put_values("cdec", "A", EC, "uS/cm", [Value(NOW, 110)])
    assert verify(store)
    for edit in [{"channel": 28}, {"distance": -1}, {"distance": 4000}]:
        assert not verify(store, meter=dict(METER, **edit))
    assert not verify(store, point=[.009, 0])  # exactly on the line at a different chainage
    assert not verify(store, point=[.004, .003])  # more than 300 m off line
    assert not verify(store, geom=dict(GEOMETRY, nodes=[]))
    assert not verify(store, geom=dict(GEOMETRY, lines=[]))
    assert not verify(store, geom=dict(GEOMETRY, lines=[GEOMETRY["lines"][0][::-1]]))
    assert not verify(store, geom=dict(GEOMETRY, elements=GEOMETRY["elements"] * 2,
                                       lines=GEOMETRY["lines"] * 2))
