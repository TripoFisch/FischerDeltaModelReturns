"""Coverage must include all geometry; promotion refuses stale or incomplete assets."""
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from fdmr_runner import basemap

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("basemap_deploy_tests", ROOT / "runner/web/deploy_basemap.py")
deploy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(deploy)


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


def test_all_model_geometry_and_salem_margin(tmp_path):
    write(tmp_path / "river.json", {"lines": [[[-123, 44.944893], [-122, 46]]],
                                   "pools": [{"lon": -123, "lat": 45, "outline": [[-124, 45], [-123, 45]]}]})
    write(tmp_path / "sea.json", {"lon": [-124.083, -123], "lat": [46, 46.271644]})
    old = basemap.coverage(tmp_path, [-124.4, 45.3, -121.85, 46.45])
    new = basemap.coverage(tmp_path, [-124.4, 44.8, -121.85, 46.45])
    assert old["status"] == "fail" and old["clearance_km"]["south"] < 0
    assert new["status"] == "pass" and min(new["clearance_km"].values()) > 10
    assert new["model_bbox"] == [-124.083, 44.944893, -122, 46.271644]
    assert sum(row["points"] for row in new["geometry"]) == 7


@pytest.mark.parametrize("document", [{"x": [1], "y": [2]}, {"lon": [1, 2], "lat": [2]},
                                      {"lines": [[[1, float("nan")]]]}, {"lines": [[[200, 1]]]}])
def test_unknown_invalid_or_unmatched_coordinates_refused(document):
    with pytest.raises((ValueError, KeyError)):
        basemap.geometry_points(document)


def test_coverage_check_has_no_network_or_output_writes(tmp_path, monkeypatch):
    geometry = tmp_path / "geometry"
    write(geometry / "river.json", {"lines": [[[-123, 45], [-122, 46]]]})
    settings = SimpleNamespace(id="columbia", basemap={"bbox": [-124.4, 44.8, -121.85, 46.45]})
    monkeypatch.setattr(basemap, "load_region", lambda _: settings)
    monkeypatch.setattr(basemap, "latest_build", lambda: pytest.fail("coverage must not access network"))
    out = tmp_path / "out"
    assert basemap.main(["region", str(out), "--geometry", str(geometry), "--check-only"]) == 0
    assert not out.exists()
    settings.basemap["bbox"][1] = 45.3
    assert basemap.main(["region", str(out), "--geometry", str(geometry)]) == 1
    assert not out.exists()


@pytest.mark.parametrize("change", [{"maxzoom": 14}, {"bounds": [0, 0, 2, 2]},
                                    {"bounds": [float("nan"), 0, 1, 1]}, {"tile_type": "png"}])
def test_archive_header_refuses_wrong_support(monkeypatch, change):
    header = {"minzoom": 0, "maxzoom": 15, "bounds": [0, 0, 1, 1], "tile_type": "mvt", **change}
    monkeypatch.setattr(basemap.subprocess, "check_output", lambda *a, **k: json.dumps(header))
    with pytest.raises(ValueError):
        basemap.archive_header(Path("fake"), [0, 0, 1, 1], 15, "fake")


@pytest.fixture
def promotion(tmp_path, monkeypatch):
    root, staged, destination, geometry = (tmp_path / p for p in ("root", "staged", "live", "geometry"))
    config = root / "regions/columbia/region.toml"
    config.parent.mkdir(parents=True)
    config.write_text("committed configuration")
    for name in basemap.SOURCE_FILES:
        path = root / "python/fdmr_runner" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("committed source " + name)
    staged.mkdir()
    archive = staged / "columbia.pmtiles"
    archive.write_bytes(b"new verified basemap")
    bbox = [-124.4, 44.8, -121.85, 46.45]
    manifest = {"schema": 1, "region": "columbia", "bounds": bbox, "maxzoom": 15,
                "config_sha256": basemap.sha256(config),
                "generator_sha256": {n: basemap.sha256(root / "python/fdmr_runner" / n) for n in basemap.SOURCE_FILES},
                "archive_bytes": archive.stat().st_size, "archive_sha256": basemap.sha256(archive)}
    write(staged / "columbia.basemap.json", manifest)
    write(geometry / "river.json", {"lines": [[[-123, 45], [-122, 46]]]})
    destination.mkdir()
    target = destination / "columbia.pmtiles"
    target.write_bytes(b"previous live basemap")
    monkeypatch.setattr(deploy, "verify_source", lambda *a: {"source_commit": "a" * 40})
    settings = SimpleNamespace(id="columbia", basemap={"bbox": bbox, "maxzoom": 15})
    monkeypatch.setattr(deploy, "load_region", lambda _: settings)
    monkeypatch.setattr(deploy.subprocess, "run", lambda *a, **k: None)
    monkeypatch.setattr(deploy, "archive_header", lambda *a: {"bounds": bbox, "maxzoom": 15})
    return SimpleNamespace(root=root, staged=staged, destination=destination, geometry=geometry,
                           target=target, archive=archive, config=config, settings=settings,
                           run=lambda **kwargs: deploy.activate(root, "a" * 40, staged, "columbia", destination, geometry, "fake", **kwargs))


def test_main_guard_precedes_live_mutation(promotion, monkeypatch):
    monkeypatch.setattr(deploy, "verify_source", lambda *a: (_ for _ in ()).throw(ValueError("off-main")))
    with pytest.raises(ValueError, match="off-main"):
        promotion.run()
    assert promotion.target.read_bytes() == b"previous live basemap"
    assert list(promotion.destination.iterdir()) == [promotion.target]


@pytest.mark.parametrize("change", ["bounds", "zoom", "region", "source", "archive", "geometry"])
def test_stale_or_corrupt_asset_refused_before_writes(promotion, change):
    if change == "bounds":
        promotion.settings.basemap["bbox"][0] -= 0.1
    elif change == "zoom":
        promotion.settings.basemap["maxzoom"] = 14
    elif change == "region":
        promotion.settings.id = "another-region"
    elif change == "source":
        (promotion.root / "python/fdmr_runner/basemap.py").write_text("changed source")
    elif change == "archive":
        promotion.archive.write_bytes(b"damaged")
    else:
        write(promotion.geometry / "sea.json", {"lon": [-126], "lat": [45]})
    with pytest.raises(ValueError):
        promotion.run()
    assert promotion.target.read_bytes() == b"previous live basemap"
    assert list(promotion.destination.iterdir()) == [promotion.target]


def test_unrelated_main_configuration_change_keeps_build_provenance(promotion):
    original = basemap.sha256(promotion.config)
    promotion.config.write_text("main configuration with new expected_channels; same basemap recipe")
    receipt = promotion.run(check_only=True)
    assert receipt["build_config_sha256"] == original
    assert receipt["active_config_sha256"] == basemap.sha256(promotion.config)
    assert receipt["configuration_bytes_changed"] is True
    assert receipt["activated"] is False
    assert promotion.target.read_bytes() == b"previous live basemap"


def test_activation_check_only_and_retained_previous(promotion):
    checked = promotion.run(check_only=True)
    assert checked["status"] == "checked" and not checked["activated"]
    assert list(promotion.destination.iterdir()) == [promotion.target]
    receipt = promotion.run()
    assert receipt["activated"] and receipt["status"] == "activated"
    assert Path(receipt["previous_archive"]).read_bytes() == b"previous live basemap"
    assert promotion.target.read_bytes() == promotion.archive.read_bytes()
    assert not (promotion.destination / ".columbia.basemap.lock").exists()
    assert len(list(promotion.destination.glob("*.activation.json"))) == 1


def test_failed_atomic_swap_does_not_claim_activation(promotion, monkeypatch):
    def refuse(*args):
        raise OSError("injected replacement failure")
    monkeypatch.setattr(Path, "replace", refuse)
    with pytest.raises(OSError, match="injected"):
        promotion.run()
    assert promotion.target.read_bytes() == b"previous live basemap"
    assert not list(promotion.destination.glob("*.activation.json"))
    prepared = json.loads(next(promotion.destination.glob("*.prepared.json")).read_text())
    assert prepared["activated"] is False
    assert Path(prepared["previous_archive"]).read_bytes() == b"previous live basemap"
    assert not (promotion.destination / ".columbia.basemap.lock").exists()


def test_existing_lock_refuses_second_writer(promotion):
    lock = promotion.destination / ".columbia.basemap.lock"
    lock.write_text("another writer")
    with pytest.raises(FileExistsError):
        promotion.run()
    assert lock.read_text() == "another writer"
    assert promotion.target.read_bytes() == b"previous live basemap"


def test_post_swap_receipt_failure_reports_that_asset_changed(promotion, monkeypatch):
    original_write = Path.write_text

    def fail_completion(path, *args, **kwargs):
        if path.name.endswith(".activation.json"):
            raise OSError("injected receipt failure")
        return original_write(path, *args, **kwargs)

    monkeypatch.setattr(Path, "write_text", fail_completion)
    with pytest.raises(deploy.ActivationReceiptError, match="was replaced with SHA256"):
        promotion.run()
    assert promotion.target.read_bytes() == promotion.archive.read_bytes()
    assert next((promotion.destination / "previous").iterdir()).read_bytes() == b"previous live basemap"
    prepared = json.loads(next(promotion.destination.glob("*.prepared.json")).read_text())
    assert prepared["activated"] is False
    assert not list(promotion.destination.glob("*.activation.json"))
