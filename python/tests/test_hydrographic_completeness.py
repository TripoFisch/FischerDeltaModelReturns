"""Pytest suite verifying Regional Hydrographic Completeness Rules 1 & 2 across all 4 live regions."""
from __future__ import annotations

import importlib.util
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
MOD_PATH = REPO_ROOT / "tools" / "validation" / "v160_completeness_and_severe_weather_20261210" / "check_completeness.py"


def _load_checker():
    spec = importlib.util.spec_from_file_location("check_completeness", MOD_PATH)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_single_counted_runoff_and_storage_across_all_four_regions():
    mod = _load_checker()
    report = mod.audit_all_regions()
    assert report["rules_passed"] is True
    assert report["double_counted_watershed_km2"] == 0.0
    assert report["double_counted_storage_km2"] == 0.0
    assert set(report["regions"].keys()) == {"sf-bay-delta", "rhine-meuse", "columbia", "ny-harbor"}
    for r, info in report["regions"].items():
        for k, ok in info["topology_checks"].items():
            assert ok is True, f"{r} failed topology check {k}"
