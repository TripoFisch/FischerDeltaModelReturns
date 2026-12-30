"""Exercise the Delta worker clock without invoking external models."""

import json
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from fdmr_adapters import noaa_weather
from fdmr_plugins.dsm2 import operated_quality, temperature
from fdmr_runner import delta
from fdmr_store import Store, Value

NOON = int(datetime(2020, 1, 1, 12, tzinfo=timezone.utc).timestamp())


@pytest.fixture
def worker(monkeypatch, tmp_path):
    inlet = dict(source="synthetic", site="inlet", name="river")
    config = dict(
        live=[dict(inlet, parameter="ec", path="/X/Y/EC//15MIN/", units="UMHOS/CM")],
        live_gate=[dict(inlet, parameter="discharge", path="/X/G/POS//IR-YEAR/",
                        open_above=30., max_gap_h=8, open=2., closed=0.)],
        shadow=dict(transport_quality=True),
        temperature=dict(water=[dict(inlet, parameter="temperature")], stations=[{"nws": "airport"}], inflows={}),
        sediment=dict(water=[dict(inlet, parameter="ssc")]),
        inputs="inputs", study="study", replace=[], version="trial", version_settings=[],
        reference_year=2019, mains=["hydro.inp", "quality.inp"],
    )
    record = {}

    def build(settings, folder, start, end, live):
        folder.mkdir(exist_ok=True)
        record.update(directory=folder, ec=live[0].values, gate=live[1].points[-1][1],
                      start=start, end=end)
        return dict(live=live, reference_year=2019, env={})

    def publish(folder, cfg, region, now, end, target, **kwargs):
        record.update(issue=now, readings=[x["last_reading"] for x in kwargs["assumptions"] if "last_reading" in x])
        path = folder / operated_quality.INPUT
        record["quality"] = path.read_bytes() if path.exists() else None
        return folder

    monkeypatch.setattr(delta, "load", lambda region: config)
    monkeypatch.setattr(delta, "DSM2_ROOT", tmp_path / "no-executables")
    monkeypatch.setattr(delta.study, "build", build)
    monkeypatch.setattr(delta.study, "run_hydro", lambda *_: 0)
    monkeypatch.setattr(temperature, "write_study", lambda *_: {})
    monkeypatch.setattr(delta.study, "side_by_side", lambda jobs, *_: {j[1]: 0 for j in jobs})
    monkeypatch.setattr(delta, "publish_run", publish)
    monkeypatch.setattr(delta, "prune_runs", lambda *_: None)

    def run(at, offset=None, as_of=None, *, publish_run=True):
        db = tmp_path / f"{at}-{offset}-{publish_run}-{bool(as_of)}.sqlite"
        store = Store(db)
        for parameter in ("ec", "temperature", "ssc", *delta.WEATHER):
            base = {"air_pressure": 1000., "cloud_cover": .2, "wind_speed": 2.}.get(parameter, 10.)
            values = [Value(NOON - 1800, base), Value(NOON - 600, base)]
            if offset is not None:
                values.append(Value(NOON + offset, base * 1.2))
            origin = (noaa_weather.NWS, "airport") if parameter in delta.WEATHER else ("synthetic", "inlet")
            store.put_values(*origin, parameter, "test", values)
        # The gate rule needs two strong readings before it can infer opening.
        gate = [Value(NOON - 1800, 0.), Value(NOON - 600, 40.)]
        if offset is not None:
            gate.append(Value(NOON + offset, 48.))
        store.put_values("synthetic", "inlet", "discharge", "m3/s", gate)
        store.close()
        monkeypatch.setattr(delta, "time", SimpleNamespace(time=lambda: NOON + at))
        record.clear()
        args = [str(tmp_path), str(db), str(tmp_path)]
        if publish_run:
            args.extend(["--publish", str(tmp_path)])
        if as_of:
            args += ["--as-of", as_of]
        result = delta.main(args)
        assert result == 0
        return record.copy()

    return run


@pytest.mark.parametrize("late_seconds", [1, 600])
def test_live_issue_ignores_post_issue_observations(worker, late_seconds):
    at_issue = worker(0)
    delayed = worker(720, late_seconds)
    assert delayed["issue"] == at_issue["issue"] == NOON
    assert delayed["directory"].name == "20200101T1212Z"
    assert delayed["quality"] is not None
    assert delayed["quality"] == at_issue["quality"]
    assert delayed["ec"] == at_issue["ec"]
    assert delayed["gate"] == at_issue["gate"] == 0.
    assert delayed["readings"] == at_issue["readings"] == [NOON - 600] * 4
    assert delayed["end"] == at_issue["end"] and delayed["start"] == at_issue["start"]


def test_exact_issue_is_inclusive(worker):
    exact = worker(0, 0)
    delayed = worker(899, 0)
    assert delayed["quality"] == exact["quality"]
    data = json.loads(exact["quality"])
    assert data["issue"] == NOON
    i = (NOON - data["start"]) // data["step"]
    assert data["weather"]["air_temperature"][i] == data["temperature"]["river"][i] == 12.
    assert data["ssc"]["river"][i] == exact["ec"][i] == 12.
    assert delayed["gate"] == exact["gate"] == 2.
    assert exact["readings"] == [NOON] * 4


def test_published_replay_uses_published_cutoff(worker):
    aligned = worker(3600, 600, as_of="2020-01-01T12:00")
    replay = worker(3600, 600, as_of="2020-01-01T12:12")
    assert replay["issue"] == aligned["issue"] == NOON
    assert replay["directory"].name == "20200101T1212Z-asof"
    assert replay["quality"] is None
    assert replay["ec"] == aligned["ec"]
    assert replay["end"] == aligned["end"]
    assert replay["gate"] == aligned["gate"] == 0.
    assert replay["readings"] == [NOON - 600] * 3  # Without GTM, replays read no sediment.


def test_offline_replay_preserves_requested_cutoff(worker):
    replay = worker(3600, 600, as_of="2020-01-01T12:12", publish_run=False)
    assert replay["directory"].name == "20200101T1212Z-asof"
    assert replay["gate"] == 2.
    assert replay["ec"][-1] == 11.  # Admits the 12:10 sample when explicitly requested.
