"""The missing quality export must come from frozen raw bytes, not live data."""
import csv
import hashlib
import importlib.util
import json
from pathlib import Path

import pytest


path = Path(__file__).resolve().parents[2] / "tools/validation/river_budget/prepare_data.py"
spec = importlib.util.spec_from_file_location("river_budget_prepare", path)
prepare = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prepare)


@pytest.fixture
def archived(tmp_path):
    source = tmp_path / "frozen"
    folder = source / "freeport_net/raw"
    folder.mkdir(parents=True)
    raw = folder / "response.json"
    p = {"monitoring_location_id": "USGS-11447650", "time": "2026-04-08T08:00:00Z",
         "value": 9000, "approval_status": "Approved", "qualifier": "ESTIMATED",
         "time_series_id": "filtered"}
    raw.write_text(json.dumps({"features": [{"properties": p}]}))
    manifest = source / "freeport_net/raw_manifest.json"
    manifest.write_text(json.dumps([{"url": "https://api.waterdata.usgs.gov/continuous/?parameter_code=72137",
                                    "path": "raw/response.json", "sha256": hashlib.sha256(raw.read_bytes()).hexdigest()}]))
    return source, raw, manifest


def test_approved_estimated_flag_survives_offline_export(archived, tmp_path):
    source, raw, manifest = archived
    original = (raw.read_bytes(), manifest.read_bytes())
    output = tmp_path / "export.csv"
    receipt = prepare.filtered_quality(source, output)
    with output.open(newline="") as stream:
        row, = list(csv.DictReader(stream))
    assert row["approval_status"] == "Approved" and row["qualifier"] == "ESTIMATED"
    assert row["raw_sha256"] == prepare.sha(raw)
    assert receipt["rows"] == 1
    assert original == (raw.read_bytes(), manifest.read_bytes())


def test_changed_raw_bytes_are_rejected_before_export(archived, tmp_path):
    source, raw, _ = archived
    raw.write_text(raw.read_text() + " ")
    output = tmp_path / "export.csv"
    with pytest.raises(ValueError, match="hash mismatch"):
        prepare.filtered_quality(source, output)
    assert not output.exists()


def test_wrong_observation_statistic_is_not_relabelled_filtered(archived, tmp_path):
    source, _, manifest = archived
    manifest.write_text(manifest.read_text().replace("72137", "00060"))
    with pytest.raises(ValueError, match="tidally filtered"):
        prepare.filtered_quality(source, tmp_path / "export.csv")


@pytest.mark.parametrize("invalid", ["../../outside.json", r"..\..\outside.json",
                                      "C:/outside.json", r"C:\outside.json", "C:outside.json"])
def test_archived_path_must_stay_in_raw_tree(archived, tmp_path, invalid):
    source, _, manifest = archived
    records = json.loads(manifest.read_text())
    records[0]["path"] = invalid
    manifest.write_text(json.dumps(records))
    with pytest.raises(ValueError, match="response path"):
        prepare.filtered_quality(source, tmp_path / "export.csv")
