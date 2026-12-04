"""Compact compute-to-runner transfer preserves captured forecast history."""

import hashlib
import io
import json
import tarfile

import numpy as np
import pytest

from fdmr_adapters import gefs
from fdmr_runner import gefs_weather as weather

ISSUE = 1794873600
AREAS = [{"site": "catchment:test", "box": [-122, 38, -121, 39]}]


def make_cycle(directory):
    directory.mkdir(parents=True, exist_ok=True)
    starts = ISSUE + np.arange(64) * 21600
    stream = io.BytesIO()
    np.savez_compressed(stream, interval_start=starts, interval_end=starts + 21600,
                        precipitation_mm=np.ones((31, 64, 1)))
    data = stream.getvalue()
    manifest = {"schema": 1, "issue": ISSUE, "members": list(gefs.MEMBERS), "areas": AREAS,
                "horizon_hours": 384, "status": "complete", "complete_at": ISSUE + 7 * 3600,
                "arrays_sha256": hashlib.sha256(data).hexdigest()}
    (directory / "precipitation.npz").write_bytes(data)
    (directory / "manifest.json").write_text(json.dumps(manifest))
    return gefs.load_cycle(directory)


def pack(entries):
    output = io.BytesIO()
    with tarfile.open(fileobj=output, mode="w") as archive:
        for name, data in entries:
            item = tarfile.TarInfo(name)
            item.size = len(data)
            archive.addfile(item, io.BytesIO(data))
    return output.getvalue()


def test_round_trip_preserves_first_import_and_strict_cutoff(tmp_path):
    original = make_cycle(tmp_path / "compute")
    (original.directory / "secret-unrelated.txt").write_text("must not export")
    payload = weather.export_cycle(original, AREAS)
    with tarfile.open(fileobj=io.BytesIO(payload)) as archive:
        assert archive.getnames() == list(weather.FILES)
    imported = weather.import_cycle(payload, tmp_path / "runner", AREAS, now=ISSUE + 8 * 3600)
    assert imported.complete_at == ISSUE + 7 * 3600
    assert imported.manifest["imported_at"] == ISSUE + 8 * 3600
    assert not imported.eligible(ISSUE + 7 * 3600, ISSUE + 343 * 3600)
    assert imported.eligible(ISSUE + 8 * 3600, ISSUE + 344 * 3600)
    again = weather.import_cycle(payload, tmp_path / "runner", AREAS, now=ISSUE + 9 * 3600)
    assert again.manifest["imported_at"] == imported.manifest["imported_at"]
    assert not list((tmp_path / "runner").glob(".gefs-import-*"))


def test_import_rejects_other_area_even_with_same_site(tmp_path):
    payload = weather.export_cycle(make_cycle(tmp_path / "compute"), AREAS)
    other = [{"site": "catchment:test", "box": [-120, 38, -119, 39]}]
    with pytest.raises(ValueError, match="exact requested areas"):
        weather.import_cycle(payload, tmp_path / "runner", other, now=ISSUE + 8 * 3600)
    assert not list((tmp_path / "runner").glob("*/manifest.json"))


@pytest.mark.parametrize("name", ["../manifest.json", "/manifest.json", "a\\manifest.json", "C:\\manifest.json"])
def test_transfer_rejects_paths_before_publication(tmp_path, name):
    with pytest.raises(ValueError, match="two named regular files"):
        weather.import_cycle(pack([(name, b"bad")]), tmp_path / "runner", AREAS)
    assert not (tmp_path / "runner").exists()


def test_transfer_rejects_duplicate_file_and_symlink(tmp_path):
    with pytest.raises(ValueError, match="two named regular files"):
        weather.import_cycle(pack([("manifest.json", b"one"), ("manifest.json", b"two")]), tmp_path, AREAS)
    output = io.BytesIO()
    with tarfile.open(fileobj=output, mode="w") as archive:
        item = tarfile.TarInfo("manifest.json")
        item.type, item.linkname = tarfile.SYMTYPE, "/outside"
        archive.addfile(item)
    with pytest.raises(ValueError, match="two named regular files"):
        weather.import_cycle(output.getvalue(), tmp_path, AREAS)


def test_tampered_arrays_do_not_replace_a_prior_import(tmp_path):
    source = make_cycle(tmp_path / "compute")
    payload = weather.export_cycle(source, AREAS)
    first = weather.import_cycle(payload, tmp_path / "runner", AREAS, now=ISSUE + 8 * 3600)
    before = (first.directory / "manifest.json").read_bytes()
    manifest = (source.directory / "manifest.json").read_bytes()
    with pytest.raises(ValueError, match="hash mismatch"):
        weather.import_cycle(pack([("manifest.json", manifest), ("precipitation.npz", b"tampered")]),
                             tmp_path / "runner", AREAS, now=ISSUE + 9 * 3600)
    assert (first.directory / "manifest.json").read_bytes() == before
    source.manifest["complete_at"] += 1
    (source.directory / "manifest.json").write_text(json.dumps(source.manifest))
    with pytest.raises(ValueError, match="conflicting"):
        weather.import_cycle(weather.export_cycle(source, AREAS), tmp_path / "runner", AREAS, now=ISSUE + 9 * 3600)


def test_future_capture_or_import_and_size_limit_rejected(tmp_path, monkeypatch):
    source = make_cycle(tmp_path / "compute")
    payload = weather.export_cycle(source, AREAS)
    with pytest.raises(ValueError, match="future capture"):
        weather.import_cycle(payload, tmp_path / "runner", AREAS, now=ISSUE + 6 * 3600)
    source.manifest["imported_at"] = ISSUE + 9 * 3600
    (source.directory / "manifest.json").write_text(json.dumps(source.manifest))
    with pytest.raises(ValueError, match="future prior import"):
        weather.import_cycle(weather.export_cycle(source, AREAS), tmp_path / "runner", AREAS, now=ISSUE + 8 * 3600)
    monkeypatch.setattr(weather, "MAX_TRANSFER_BYTES", 20)
    with pytest.raises(ValueError, match="byte limit"):
        weather.import_cycle(payload, tmp_path / "runner", AREAS)


def test_collector_readiness_is_not_a_complete_ensemble(tmp_path, monkeypatch):
    index = b"1:0:d=2026111700:APCP:surface:378-384 hour acc fcst\n2:20:d=2026111700:TMP:surface:384 hour fcst\n"
    calls = []
    archive = gefs.Archive(tmp_path, get=lambda url, **kwargs: calls.append(url) or index)
    marker = object()
    monkeypatch.setattr(archive, "collect", lambda issue, areas: marker)
    assert weather.collect_latest(archive, AREAS, as_of=ISSUE + 8 * 3600) is marker
    assert len(calls) == 2 and all("20261117/00" in url for url in calls)


def test_cli_export_import_without_decoder_or_native_binding(tmp_path, capsys):
    compute = gefs.Archive(tmp_path / "compute")
    source = make_cycle(compute._directory(ISSUE, AREAS, 384))
    areas = tmp_path / "areas.json"
    areas.write_text(json.dumps(AREAS))
    transfer = tmp_path / "forecast.tar"
    assert weather.main(["export", "--archive", str(compute.directory), "--areas", str(areas),
                         "--issue", str(ISSUE), "--as-of", str(ISSUE + 8 * 3600), "--output", str(transfer)]) == 0
    assert weather.main(["import", "--archive", str(tmp_path / "runner"), "--areas", str(areas),
                         "--input", str(transfer)]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["issue"] == source.issue and result["complete_at"] == source.complete_at
