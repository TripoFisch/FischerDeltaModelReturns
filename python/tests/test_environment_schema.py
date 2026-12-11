"""Unit and repository-wide hygiene tests for Sturgeon `environment.toml` World Contracts."""

from __future__ import annotations

import copy
from pathlib import Path

from fdmr_runner.environment_schema import (
    MANDATORY_CONTRACTS,
    diagnose_all_regions,
    validate_environment_dict,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
REGIONS_ROOT = REPO_ROOT / "regions"


def _minimal_valid_contract() -> dict:
    base_contract = {
        "status": "wired",
        "warning_if_missing": "I can't be as good as possible unless you give me this input.",
        "sources": [{"provider": "TestAgency", "dataset_or_adapter": "test_adapter", "horizon_hours_ahead": 72}],
        "expects": [
            {
                "quantity": "test_quantity",
                "unit": "m",
                "datum_or_reference": "NAVD88",
                "description": "Test input description.",
            }
        ],
    }
    contracts = {name: copy.deepcopy(base_contract) for name in MANDATORY_CONTRACTS}
    contracts["subsurface_bathymetry_and_geometry"]["warning_if_missing"] = (
        "The model won't be as good as you want unless you provide subsurface bathymetry across bays, offshore, and rivers (river depth)."
    )
    contracts["subsurface_bathymetry_and_geometry"]["coverage"] = {
        "bays_and_sills": "surveyed",
        "offshore_and_bars": "surveyed",
        "rivers_and_canals": "surveyed_sections",
    }
    return {
        "world_contract": {
            "schema_version": 1,
            "region_id": "scratch-estuary",
            "region_name": "Scratch Estuary Test",
            "vertical_datum": "NAVD88",
            "timezone": "UTC",
            "forecast_horizon_hours": 48,
        },
        "accounting": {
            "single_counted_runoff_rule": "incremental-catchments-below-gauges-only",
            "direct_open_water_rain_separated": True,
            "single_counted_storage_rule": "fairway-conveyance-plus-disjoint-pool-or-2d-sheet",
            "waterbody_four_questions_verified": True,
        },
        "contracts": contracts,
    }


def test_every_repository_region_passes_world_contract() -> None:
    reports = diagnose_all_regions(REGIONS_ROOT)
    assert len(reports) >= 5
    for r in reports:
        assert r.valid, f"Region {r.region_id} failed environment.toml validation: {r.errors}"
        for cname in MANDATORY_CONTRACTS:
            assert cname in r.contract_statuses


def test_subsurface_bathymetry_cannot_be_not_applicable() -> None:
    cfg = _minimal_valid_contract()
    cfg["contracts"]["subsurface_bathymetry_and_geometry"]["status"] = "not_applicable"
    errors, _, _, _ = validate_environment_dict(cfg)
    assert any("cannot be 'not_applicable'" in e for e in errors)


def test_missing_subsurface_bathymetry_emits_wont_be_as_good_advisory() -> None:
    cfg = _minimal_valid_contract()
    cfg["contracts"]["subsurface_bathymetry_and_geometry"]["status"] = "partial"
    cfg["contracts"]["subsurface_bathymetry_and_geometry"]["coverage"]["bays_and_sills"] = "missing"
    cfg["contracts"]["subsurface_bathymetry_and_geometry"]["coverage"]["offshore_and_bars"] = "parametric"
    cfg["contracts"]["subsurface_bathymetry_and_geometry"]["coverage"]["rivers_and_canals"] = "parametric"
    errors, advisories, _, _ = validate_environment_dict(cfg)
    assert errors == []
    joined = "\n".join(advisories).lower()
    assert "the model won't be as good as you want" in joined
    assert "bays_and_sills=missing" in joined
    assert "offshore_and_bars=parametric" in joined
    assert "rivers_and_canals=parametric" in joined


def test_weather_horizon_shortfall_is_self_diagnosed() -> None:
    cfg = _minimal_valid_contract()
    cfg["world_contract"]["forecast_horizon_hours"] = 336
    cfg["contracts"]["weather"]["sources"][0]["horizon_hours_ahead"] = 168
    errors, advisories, _, _ = validate_environment_dict(cfg)
    assert errors == []
    assert any("Forecast horizon gap: wired sources reach +168h ahead while region outlook spans +336h" in a for a in advisories)
