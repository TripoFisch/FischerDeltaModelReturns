"""No network, live parameters, store or production forecasts are modified."""
from datetime import datetime, timezone
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from fdmr_adapters import nwrfc
from fdmr_adapters.units import KCFS
from fdmr_runner import forecast

HERE = Path(__file__).resolve().parents[2] / "tools/validation/river_forcing_20261227"
SITE, POINT = "14191000", "SLMO3"
SPEC = {"point": POINT, "source": "nwrfc"}
START = int(datetime(2026, 12, 27, tzinfo=timezone.utc).timestamp())


def text(delta):
    return datetime.fromtimestamp(START + delta, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def record():
    meta = dict(lid=POINT, usgsId=SITE, rfc={"abbreviation": "NWRFC"}, wfo={"abbreviation": "PQR"})
    points = [dict(generatedTime=text(130), validTime=text(i * 21600), primary=10.0, secondary=30 + i)
              for i in range(1, 40)]
    fc = dict(wfo="PQR", issuedTime=text(0), secondaryName="Flow", secondaryUnits="kcfs", data=points)
    return dict(metadata=meta, forecast=fc, captured=START + 200)


def test_time_and_site_guarded_adapter(tmp_path, monkeypatch):
    item = record()
    monkeypatch.setattr(nwrfc.time, "time", lambda: START + 199.1)
    base = "https://api.water.noaa.gov/nwps/v1/gauges/SLMO3"
    inputs = {base: item["metadata"], base + "/stageflow/forecast": item["forecast"]}
    first = nwrfc.capture(tmp_path, POINT, SITE, get=inputs.__getitem__)
    assert first.captured == START + 200 and first.points[0][1] == pytest.approx(31 * KCFS)
    assert nwrfc.archive(tmp_path, POINT, SITE, item) == first
    store = SimpleNamespace(folder=tmp_path)
    for live in (True, False):
        def get(t, site=SITE):
            return forecast.river_forecast(store, SPEC, site, START, 3600, 337, t, START + 14 * 86400, not live)
        assert get(first.captured - 1) == (None, None)
        assert get(first.captured, "14197900") == (None, None)
        assert get(START + 86401) == (None, None)
        f, label = get(first.captured)
        assert POINT in label and f[5] is None and f[9] == pytest.approx(31.5 * KCFS)
        assert f[234] == pytest.approx(69 * KCFS) and f[235] is None
        assert forecast.extend([125], None, 0, 4, 24) == ([125] * 4, None)
    item["forecast"]["data"][0]["secondary"] = 0
    item["captured"] += 30
    second = nwrfc.archive(tmp_path, POINT, SITE, item)
    assert nwrfc.latest(tmp_path, POINT, SITE, first.captured) == first
    assert nwrfc.latest(tmp_path, POINT, SITE, second.captured) == second
    next(tmp_path.rglob(f"{second.captured}-*.json")).write_bytes(b"broken")
    assert nwrfc.latest(tmp_path, POINT, SITE, second.captured) == first


@pytest.mark.parametrize("field,value", [
    ("issuedTime", text(140)), ("issuedTime", text(0)[:-1]), ("secondaryUnits", "cfs"),
    ("secondaryName", "Stage"), ("wfo", "XYZ"), ("data", []),
    ("generatedTime", text(157)), ("validTime", text(21600)), ("validTime", text(64800)),
    ("secondary", None), ("secondary", -999), ("secondary", float("nan")),
    ("secondary", float("inf")), ("secondary", True),
])
def test_bad_data_cannot_supply_a_forecast(field, value):
    item = record()
    fc = item["forecast"]
    target = fc if field in fc else fc["data"][1]
    target[field] = value
    with pytest.raises(ValueError):
        nwrfc.parse(POINT, SITE, item)


def test_newberg_replay_and_prospective_guards(monkeypatch):
    monkeypatch.syspath_prepend(str(HERE))
    import travel
    import seal
    inputs = json.loads((HERE / "drivers.json").read_bytes())
    data = json.loads((HERE / "newberg.json").read_bytes())
    result = travel.study(inputs, data)
    assert result == json.loads((HERE / "results.json").read_bytes())
    assert result["advance"] and sum(x["n"] for x in result["runs"][0]["daily"]) == 951
    start = data["starts"][0]
    row = {"origin": start["origin"], "held": start["held"]}
    _, end, curve = travel.translated(inputs, row, 1)
    assert curve(start["origin"]) == start["held"] and curve(end + 86400) == curve(end)
    assert travel.translated([], row, 1)[2](end) == start["held"]
    late = dict(inputs[0], issued=start["origin"] + 1)
    assert travel.select([late], late["lid"], start["origin"], 1) is None
    assert travel.select(inputs * 2, "SLMO3", start["origin"], 1) is None
    now = seal.START
    fake = dict(issue=now, origin=now, published=now + 60, held=100.,
                original=[(now + i * 3600, 123.) for i in range(1, 337)])
    both = [dict(lid=lid, issued=now - 7200, captured=now - 1,
                 kcfs=[[START + i * 21600, i + 2.] for i in range(2, 41)]) for lid in travel.LAGS]
    future = seal.prepare(fake, both, now + 3600)
    assert len(future["forecasts"]) == 335 and future["forecasts"][0][0] > future["sealed"]
    both[1]["captured"] = now + 1
    with pytest.raises(AssertionError):
        seal.prepare(fake, both, now + 3600)
