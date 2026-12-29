"""Exercise the existing adapter without a live account or production writes."""

import json
from pathlib import Path
from urllib.error import HTTPError

import pytest
from fdmr_adapters import openet
from fdmr_runner import soil
from fdmr_store import Store

DAY = 86400
START = 1790812800  # 2026-10-01 UTC
REGION = Path(__file__).resolve().parents[3] / "regions/sf-bay-delta"
AREA = next(a for a in soil.areas(REGION) if a["site"] == "area:delta")
SAMPLES = soil.openet_samples(AREA)


def test_shapes():
    contract = json.loads(Path(__file__).with_name("contract.json").read_bytes())
    assert len(SAMPLES) == 6
    for sample in SAMPLES:
        seen = []

        def fake(body, key, calls=seen):
            calls.append(body)
            return []

        adapter = openet.OpenEtAdapter(Store(), key="fixture", post=fake)
        assert adapter.fetch(sample, START, START + DAY) == 0
        (body,) = seen
        assert openet.URL == contract["url"]
        assert set(contract["required"]).issubset(body)
        for k, opts in contract["advertised"].items():
            if k in body:
                assert body[k].lower() in opts
        ring = body["geometry"]
        assert len(ring) == 10 and ring[:2] == ring[-2:]
        assert body["date_range"] == ["2026-10-01", "2026-10-02"]


def test_failure_does_not_advance_watermark():
    store = Store()
    calls = []

    def fake(body, key):
        calls.append(body["date_range"])
        if len(calls) == 1:
            return [
                {"time": "2026-10-01", "et": 0.0},
                {"time": "2026-10-02", "et": None},
            ]
        if len(calls) == 2:
            raise HTTPError(openet.URL, 404, "fixture", {}, None)
        return []

    adapter = openet.OpenEtAdapter(store, key="fixture", post=fake)
    sample = SAMPLES[0]
    assert adapter.fetch(sample, START, START + DAY) == 1
    with pytest.raises(HTTPError):
        adapter.fetch(sample, START, START + DAY)
    assert adapter.fetch(sample, START, START + DAY) == 0
    assert calls[1] == calls[2] == ["2026-10-02", "2026-10-02"]
    assert store.latest("openet", sample["site"], "evapotranspiration")[0] == START


def test_report_uses_the_common_week():
    store = Store()

    def fake(body, key):
        return [{"time": f"2026-10-{i:02d}", "et": 2.5} for i in range(1, 8)]

    adapter = openet.OpenEtAdapter(store, key="fixture", post=fake)
    for sample in SAMPLES:
        assert adapter.fetch(sample, START, START + 6 * DAY) == 7
    fields = soil.water_in(store, AREA["site"], START + 18 * DAY)
    assert fields["et_samples"] == 6
    assert fields["et_7d_mm"] == 17.5
    assert fields["et_day_end"] == START + 7 * DAY
    old = soil.water_in(store, AREA["site"], START + 52 * DAY)
    assert "et_7d_mm" not in old
