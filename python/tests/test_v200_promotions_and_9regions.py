"""Unit and integration tests for Sturgeon v2.0.0 engine promotions and 9-region completeness."""
from __future__ import annotations

import json
import math
from pathlib import Path
import tomllib

import numpy as np
import pytest

from fdmr_plugins.biology.biofilters import step_benthic_filter
from fdmr_plugins.biology.cohorts import CohortBioaccumulator, CohortParams
from fdmr_plugins.open_network.rules import SurgeBarrier
from fdmr_runner.environment_schema import diagnose_all_regions
from fdmr_runner import schedule

ROOT = Path(__file__).resolve().parents[2]
REGIONS_DIR = ROOT / "regions"


def test_surge_barrier_open_standing_and_min_shut() -> None:
    cfg = {
        "id": "test-barrier",
        "width_m": 1000.0,
        "sill": -8.0,
        "coef": 0.90,
        "open_standing": True,
        "open_coef": 0.78,
        "min_shut_s": 3600.0,
        "reopen_margin_m": 0.05,
        "close_at": [{"station": "EXT", "level": 2.75}],
    }
    b = SurgeBarrier(cfg)

    class _Gate:
        from_node = 0
        to_node = 1

    # Open state preserves standing piers with open_coef
    s_open = b.settings(0.0, [0.5, 0.6], {"EXT": 1.0}, _Gate())
    assert s_open[0] == 1.0
    assert math.isclose(s_open[5], 0.78)

    # Trigger closure
    s_shut = b.settings(100.0, [0.5, 2.8], {"EXT": 2.80}, _Gate())
    assert s_shut[0] == 1.0 and s_shut[7] == 0.0 and s_shut[8] == 0.0
    assert b.shut is True

    # Before min_shut_s elapses, barrier stays closed even if sea drops below basin
    b.settings(1000.0, [1.0, 0.5], {"EXT": 0.5}, _Gate())
    assert b.shut is True

    # After min_shut_s AND margin satisfied, barrier reopens
    s_reopen = b.settings(4000.0, [1.0, 0.90], {"EXT": 0.90}, _Gate())
    assert b.shut is False
    assert s_reopen[0] == 1.0 and s_reopen[7] == 1.0


def test_cohort_ontogenetic_diet_shift_and_length_standardization() -> None:
    params = CohortParams(
        n_ages=12,
        l_inf_mm=560.0,
        k_vb_per_yr=0.22,
        pelagic_fraction_young=0.85,
        pelagic_fraction_adult=0.25,
        ontogeny_switch_length_mm=310.0,
        ontogeny_steepness_mm=40.0,
    )
    assert params.pelagic_diet_share(0.5) > 0.70
    assert params.pelagic_diet_share(8.0) < 0.35

    cb = CohortBioaccumulator(params)
    for _ in range(365):
        cb.step_day((10.0, 100.0), 10.0)
    cb.promote_year(0.0)
    for _ in range(365):
        cb.step_day((10.0, 100.0), 10.0)
    c_small = cb.length_standardized_conc(180.0, bandwidth_mm=35.0)
    c_large = cb.length_standardized_conc(420.0, bandwidth_mm=35.0)
    assert c_large > c_small > 0.0

    # Individual projection supports observed end weight separation
    prey = np.full(100, 20.0)
    benthic = np.full(100, 80.0)
    temps = np.full(100, 12.0)
    c_mod, b_mod = cb.project_tagged_individual(3.0, 5000.0, prey, temps, benthic_prey_daily=benthic)
    c_heavy, b_heavy = cb.project_tagged_individual(
        3.0, 5000.0, prey, temps, benthic_prey_daily=benthic, observed_end_weight_g=1500.0
    )
    assert c_mod > 0.0 and b_mod > 0.0
    assert c_heavy > 0.0 and b_heavy > 0.0
    assert not math.isclose(c_mod, c_heavy)


def test_benthic_filter_somatic_growth_dilution() -> None:
    base = {
        "biomass_g_dry_m2": 10.0,
        "clearance_m3_g_day_20c": 0.08,
        "salinity_min_psu": 0.0,
        "salinity_max_psu": 36.0,
        "pseudofeces_ssc_mg_l": 150.0,
        "hypoxia_do_mg_l": 2.0,
        "ku_l_g_day_20c": 0.04,
        "assimilation_efficiency": 0.50,
        "ingestion_g_g_day_20c": 0.14,
        "ke_per_day_20c": 0.03,
        "theta": 1.0,
    }
    r0 = step_benthic_filter(5.0, 1.0, 10.0, water_temp_c=20.0, salinity_psu=15.0, ssc_mg_l=20.0, params=base, dt_days=30.0)
    rg = step_benthic_filter(
        5.0, 1.0, 10.0, water_temp_c=20.0, salinity_psu=15.0, ssc_mg_l=20.0,
        params={**base, "somatic_growth_per_day": 0.02}, dt_days=30.0,
    )
    assert rg["tissue_ug_g_dry"] < r0["tissue_ug_g_dry"]
    assert rg["depuration_half_life_days"] < r0["depuration_half_life_days"]


def test_all_9_live_regions_have_valid_contracts_no_rect_pools_and_staggered_schedule() -> None:
    live_9 = [
        "sf-bay-delta",
        "rhine-meuse",
        "columbia",
        "ny-harbor",
        "puget-sound",
        "venice-lagoon",
        "humboldt-bay",
        "mississippi-atchafalaya",
        "bosporus",
    ]
    reports = {r.region_id: r for r in diagnose_all_regions(REGIONS_DIR)}
    for rid in live_9:
        assert rid in reports and reports[rid].valid, f"{rid} invalid environment.toml"
        tcfg = tomllib.loads((REGIONS_DIR / rid / "tidal.toml").read_text(encoding="utf-8")) if (REGIONS_DIR / rid / "tidal.toml").exists() else None
        if tcfg:
            for pool in tcfg.get("pools", []):
                if "coords" in pool:
                    assert len(pool["coords"]) >= 5, f"{rid}/{pool['id']} has <5 vertices (rectangular pool!)"
        dw_path = REGIONS_DIR / rid / "display_water.json"
        if dw_path.exists():
            dw = json.loads(dw_path.read_text(encoding="utf-8"))
            assert dw.get("features") or dw.get("polygons") or dw.get("geojson", {}).get("features")

    clashes = schedule.clashes(schedule.schedules(REGIONS_DIR))
    assert clashes == [], f"Schedule clashes: {clashes}"


@pytest.mark.parametrize("new_reg", ["humboldt-bay", "mississippi-atchafalaya", "bosporus"])
def test_new_v200_layered_controls_present_when_native_loaded(new_reg: str) -> None:
    assert (REGIONS_DIR / new_reg / "region.toml").exists()
    assert (REGIONS_DIR / new_reg / "environment.toml").exists()
    assert (REGIONS_DIR / new_reg / "tidal.json").exists()
