"""Provenance and time-window contracts for the operations benchmark fetcher."""
import csv
import importlib.util
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest

SPEC = importlib.util.spec_from_file_location(
    "river_operations_fetch",
    Path(__file__).parents[2] / "tools/validation/river_operations/fetch_observations.py",
)


def load_fetcher():
    module = importlib.util.module_from_spec(SPEC)
    SPEC.loader.exec_module(module)
    return module


def test_raw_cache_preserves_qualifier_and_retrieval_provenance(tmp_path):
    module = load_fetcher()
    raw = b'{"features":[{"properties":{"qualifier":"e","approval_status":"Provisional"}}]}'
    calls = []
    def transport(url, **kwargs):
        calls.append(url)
        return raw
    cache = module.RawCache(tmp_path, transport=transport)
    url = "https://api.waterdata.usgs.gov/ogcapi/v0/test?f=json"
    assert cache.get_json(url)["features"][0]["properties"]["qualifier"] == "e"
    assert cache.get_json(url) == json.loads(raw)
    assert calls == [url]
    entry = cache.manifest[0]
    assert entry["url"] == url and entry["fetched_at_utc"].endswith("Z")
    assert (tmp_path / entry["path"]).read_bytes() == raw
    assert entry["sha256"] == module.sha256(raw).hexdigest()


def test_coverage_excludes_end_boundary_and_reports_internal_gap():
    module = load_fetcher()
    props = lambda t, q: {"time": t, "value": q, "unit_of_measure": "ft^3/s", "approval_status": "Provisional", "qualifier": None}
    rows = [props("2026-04-01T07:00:00Z", "1"), props("2026-04-01T07:15:00Z", "2"), props("2026-04-01T07:45:00Z", "3"), props("2026-04-01T08:00:00Z", "4")]
    result = module.coverage(rows, module.epoch("2026-04-01T07:00:00Z"), module.epoch("2026-04-01T08:00:00Z"))
    assert result["count"] == 3
    assert result["max_gap_seconds"] == 1800
    assert result["max_cfs"] == 3


def test_cache_refuses_changed_bytes(tmp_path):
    module = load_fetcher()
    cache = module.RawCache(tmp_path, transport=lambda *a, **k: b'{"features":[]}')
    url = "https://api.waterdata.usgs.gov/test"
    cache.get_json(url)
    (tmp_path / cache.manifest[0]["path"]).write_text("{}")
    with pytest.raises(ValueError, match="hash"):
        cache.get_json(url)


def test_usgs_key_is_not_forwarded_to_other_data_provider(tmp_path):
    module = load_fetcher()
    seen = []
    def transport(url, **kwargs):
        seen.append(kwargs["headers"])
        return b"[]"
    cache = module.RawCache(tmp_path, transport=transport)
    cache.headers = {"X-Api-Key": "test-key"}
    cache.get_json("https://cdec.water.ca.gov/example")
    assert seen == [{}]


def test_channel_copy_excludes_at_and_after_cutoff(tmp_path):
    module = load_fetcher()
    origin = module.epoch("2026-03-01T00:00:00Z")
    source_path = tmp_path / "backup.sqlite"
    source = module.Store(source_path)
    source.put_channel_measurements("usgs", "11370500", [
        module.ChannelMeasurement(origin - 1, 10, 20, 5, 0.5),
        module.ChannelMeasurement(origin, 100, 200, 50, 0.5),
        module.ChannelMeasurement(origin + 1, 1000, 2000, 500, 0.5),
    ])
    source.close()
    before = source_path.read_bytes()
    dest = module.Store()
    try:
        summary = module.copy_pre_event_channels(source_path, dest, ["11370500"], origin)
        assert [r.t for r in dest.channel_measurements("usgs", "11370500")] == [origin - 1]
        assert summary["cutoff_exclusive_utc"] == "2026-03-01T00:00:00Z"
        assert source_path.read_bytes() == before
    finally:
        dest.close()


def fixture_transport(calls):
    def transport(url, **kwargs):
        calls.append(url)
        assert kwargs["timeout"] == 25 and kwargs["retries"] == 1
        query = parse_qs(urlsplit(url).query)
        if "cdec.water.ca.gov" in url:
            site = query["Stations"][0]
            return json.dumps([
                {"stationId": site, "date": "2026-03-31 22:45", "value": 99, "units": "CFS", "dataFlag": " "},
                {"stationId": site, "date": "2026-03-31 23:00", "value": 100, "units": "CFS", "dataFlag": " E "},
                {"stationId": site, "date": "2026-03-31 23:15", "value": -9999, "units": "CFS", "dataFlag": "M"},
                {"stationId": site, "date": "2026-04-01 00:00", "value": 200, "units": "CFS", "dataFlag": " "},
                {"stationId": site, "date": "2026-04-25 23:00", "value": 300, "units": "CFS", "dataFlag": " "},
            ]).encode()
        if "/monitoring-locations/" in url:
            return b'{"properties":{"monitoring_location_name":"fixture"},"geometry":null}'
        site = query["monitoring_location_id"][0]
        code = query["parameter_code"][0]
        return json.dumps({"features": [{"properties": {
            "monitoring_location_id": site, "parameter_code": code,
            "time_series_id": site + code, "time": t, "value": "100",
            "unit_of_measure": "ft^3/s", "approval_status": "Approved",
            "qualifier": ["ESTIMATED"],
        }} for t in ["2026-04-01T07:00:00Z", "2026-04-26T07:00:00Z"]]}).encode()
    return transport


def test_supplemental_converts_units_bounds_time_and_preserves_flags(tmp_path):
    module = load_fetcher()
    calls = []
    module.fetch_supplemental(tmp_path, transport=fixture_transport(calls))
    begin, finish = module.epoch(module.START), module.epoch(module.END)
    cdec = module.Store(tmp_path / "cdec_observations.sqlite")
    try:
        for site, parameter in [("FSB", "discharge"), ("GRL", "discharge"), ("THA", "regulated_release")]:
            vals = cdec.values("cdec", site, parameter, 0, finish + 1)
            assert [v.t for v in vals] == [begin, begin + 3600]
            assert vals[0].value == pytest.approx(100 * 0.028316846592)
            assert vals[0].qualifier == "E"
    finally:
        cdec.close()
    for folder, site, parameter in [("bear", "11424000", "discharge"), ("freeport_net", "11447650", "discharge_tidally_filtered")]:
        db = module.Store(tmp_path / folder / "observations.sqlite")
        try:
            vals = db.values("usgs", site, parameter, 0, finish + 1)
            assert len(vals) == 1 and vals[0].t == begin
            assert vals[0].value == pytest.approx(100 * 0.028316846592)
            assert vals[0].qualifier == "Approved"
        finally:
            db.close()
        with (tmp_path / folder / "discharge.csv").open(newline="") as stream:
            rows = list(csv.DictReader(stream))
        assert len(rows) == 1
        assert rows[0]["approval_status"] == "Approved" and "ESTIMATED" in rows[0]["qualifier"]
    with (tmp_path / "cdec_discharge.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert any(row["data_flag"] == " E " for row in rows)
    assert any(row["data_flag"] == "M" and row["retained"] == "False" for row in rows)
    assert not any("Stations=NIC" in url for url in calls)


def test_supplemental_replays_exact_cache_without_network(tmp_path):
    module = load_fetcher()
    calls = []
    module.fetch_supplemental(tmp_path, transport=fixture_transport(calls))
    before = {p: p.read_bytes() for p in tmp_path.rglob("raw_manifest.json")}
    module.fetch_supplemental(tmp_path, offline=True, transport=lambda *a, **k: pytest.fail("network on replay"))
    assert before == {p: p.read_bytes() for p in before}
    assert len(calls) == 6  # Three CDEC queries, Bear location/flow, Freeport filtered flow.


def test_cdec_export_marks_superseded_duplicate_as_not_retained(tmp_path):
    module = load_fetcher()
    transport = fixture_transport([])
    def duplicated(url, **kwargs):
        raw = transport(url, **kwargs)
        if "Stations=FSB" in url:
            rows = json.loads(raw)
            old = {**rows[1], "value": 50, "dataFlag": "OLD"}
            rows.insert(1, old)
            return json.dumps(rows).encode()
        return raw
    module.fetch_supplemental(tmp_path, transport=duplicated)
    with (tmp_path / "cdec_discharge.csv").open(newline="") as stream:
        rows = [row for row in csv.DictReader(stream) if row["site"] == "FSB" and row["date_pst"] == "2026-03-31 23:00"]
    assert [row["retained"] for row in rows] == ["False", "True"]


def test_geometry_snapshot_is_frozen_and_hash_checked(tmp_path):
    module = load_fetcher()
    region, out = tmp_path / "region", tmp_path / "out"
    region.mkdir()
    out.mkdir()
    for reach in ["river", "feather"]:
        (region / f"{reach}.json").write_text(json.dumps({"reach": reach, "built": "2026-11-25", "coords": [[-122, 40], [-121, 39]]}))
    module.freeze_geometry(region, out)
    original = (out / "river_geometry.json").read_bytes()
    provenance = json.loads((out / "geometry_provenance.json").read_text())
    assert provenance["sha256"] == module.sha256(original).hexdigest()
    (region / "river.json").write_text("{}")
    module.freeze_geometry(region, out)
    assert (out / "river_geometry.json").read_bytes() == original
    (out / "river_geometry.json").write_text("{}")
    with pytest.raises(ValueError, match="hash"):
        module.freeze_geometry(region, out)


def test_cli_creates_all_benchmark_inputs(tmp_path):
    module = load_fetcher()
    region = tmp_path / "region"
    region.mkdir()
    for reach in ["river", "feather"]:
        (region / f"{reach}.json").write_text(json.dumps({"reach": reach}))
    out = tmp_path / "out"
    module.main(["--out", str(out), "--sites", "11370500", "--supplemental", "--region", str(region)], transport=fixture_transport([]))
    for relative in ["observations.sqlite", "cdec_observations.sqlite", "bear/observations.sqlite", "freeport_net/observations.sqlite", "discharge.csv", "river_geometry.json", "feather_geometry.json", "input_gaps.json"]:
        assert (out / relative).is_file(), relative
    gaps = json.loads((out / "input_gaps.json").read_text())
    assert any(item["status"] == "not_collected" for item in gaps["items"])
