"""S1 class semantics and legacy-cache exclusion survive failed downloads."""

import hashlib
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest
from fdmr_adapters import http, opera
from fdmr_runner import water_extent
from fdmr_store.tiles import TileCache


def fixture(monkeypatch, tmp_path, download):
    granule = {"id": "T10S_20260101", "tile": "T10S", "t": 100,
               "url": "https://example.invalid/B01_WTR.tif", "processed": "20260102"}
    monkeypatch.setattr(opera, "search", lambda *args: [granule])
    monkeypatch.setattr(opera, "crop_rows_cols", lambda *args: (0, 1, 0, 6))
    wtr = np.array([[0, 1, 2, 3, 250, 251]], np.uint8)
    monkeypatch.setattr(opera, "read_tif", lambda data: (wtr, {"x0": 0, "y0": 30, "dx": 30, "zone": 10}))
    tc = TileCache(tmp_path)
    tc.put(granule["id"], t=100, water=np.array([[0, 1, 1, 255, 255, 255]], np.uint8))
    return opera.OperaAdapter(tmp_path, token="test-only", download=download), granule


def test_legacy_is_refetched_atomically_with_original_classes_and_provenance(monkeypatch, tmp_path):
    calls = []

    def download(url, token):
        calls.append(url)
        return b"original-geotiff-bytes"

    adapter, granule = fixture(monkeypatch, tmp_path, download)
    assert not opera.current_tile(adapter.tiles.get(granule["id"]))
    assert adapter.fetch((0, 0, 1, 1), [(0, 200)]) == 1
    got = adapter.tiles.get(granule["id"])
    assert opera.current_tile(got)
    assert got["wtr"].tolist() == [[0, 1, 2, 3, 250, 251]]
    assert got["water"].tolist() == [[0, 1, 255, 1, 255, 255]]
    assert str(got["source_sha256"]) == hashlib.sha256(b"original-geotiff-bytes").hexdigest()
    assert str(got["source_url"]) == granule["url"]
    assert adapter.fetch((0, 0, 1, 1), [(0, 200)]) == 0
    assert len(calls) == 1
    # A newer processing of the same pass is also fetched, not confused with cache migration.
    granule["processed"] = "20260103"
    assert adapter.fetch((0, 0, 1, 1), [(0, 200)]) == 1


def test_failed_refresh_never_uses_legacy_binary_or_legacy_summary(monkeypatch, tmp_path):
    def download(url, token):
        raise OSError("simulated unavailable source")

    adapter, granule = fixture(monkeypatch, tmp_path, download)
    before = (tmp_path / (granule["id"] + ".npz")).read_bytes()
    with pytest.raises(http.PartialFetch):
        adapter.fetch((0, 0, 1, 1), [(0, 200)])
    assert (tmp_path / (granule["id"] + ".npz")).read_bytes() == before
    we = {"days": 1, "baseline_years": 0, "baseline_window_days": 0, "areas": []}
    tc = adapter.tiles
    old_key = hashlib.sha256(json.dumps([we, tc.fingerprint(), ["recent"]], sort_keys=True).encode()).hexdigest()
    (tmp_path / "summary.json").write_text(json.dumps({"key": old_key, "summary": {"wrong": "old-water"}}))
    assert water_extent.summary({"water_extent": we}, tmp_path, 200) is None
    assert not opera.current_tile(tc.get(granule["id"]))


def test_wrong_product_cannot_be_treated_as_s1(monkeypatch, tmp_path):
    adapter, _ = fixture(monkeypatch, tmp_path, lambda *args: b"unused")
    with pytest.raises(ValueError, match="only OPERA"):
        adapter.fetch((0, 0, 1, 1), [(0, 200)], short_name="OPERA_L3_DSWX-HLS_V1")


def test_unreadable_cached_pixel_member_is_refreshed(monkeypatch, tmp_path):
    adapter, granule = fixture(monkeypatch, tmp_path, lambda *args: b"refreshed")
    original = adapter.tiles.get
    calls = 0

    def broken_member(tile_id):
        nonlocal calls
        calls += 1
        if calls == 1:
            raise ValueError("Unreadable pixel member despite readable time")
        return original(tile_id)

    monkeypatch.setattr(adapter.tiles, "get", broken_member)
    assert adapter.fetch((0, 0, 1, 1), [(0, 200)]) == 1
    assert opera.current_tile(adapter.tiles.get(granule["id"]))


def test_historical_binary_mosaic_requires_reacquisition(tmp_path):
    path = Path(__file__).resolve().parents[2] / "tools/validation/flooded_ground/check.py"
    spec = importlib.util.spec_from_file_location("opera_flood_guard", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    mosaic = tmp_path / "old-water.npz"
    np.savez(mosaic, water=np.ones((1, 2, 2), np.uint8))
    with pytest.raises(ValueError, match="legacy binary masks"):
        module.radar_cells(None, mosaic)


def test_overlapping_satellite_class_conflict_cannot_be_filled_as_certain_water():
    path = Path(__file__).resolve().parents[2] / "tools/validation/sacramento_connected_storage/satellite_area.py"
    pytest.importorskip("shapely")
    pytest.importorskip("pyproj")
    spec = importlib.util.spec_from_file_location("sutter_satellite_area", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    grid = np.full((1, 4), 255, np.uint8)
    conflict = np.zeros_like(grid, dtype=bool)
    module.classify_overlap(grid, conflict, np.array([[0, 250, 1, 3]], np.uint8))
    module.classify_overlap(grid, conflict, np.array([[1, 3, 3, 3]], np.uint8))
    module.classify_overlap(grid, conflict, np.array([[0, 3, 1, 3]], np.uint8))
    assert grid.tolist() == [[0, 3, 1, 3]]
    assert conflict.tolist() == [[True, False, True, False]]
