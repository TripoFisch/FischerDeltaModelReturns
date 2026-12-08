"""Unified slow-clock biology side-car tests (`fdmr_plugins.biology` and
`fdmr_math::biology`, issues #19, #28, #190, #276).

Verifies that:
1. All Delta fish habitat/run-cue rules (`fishing.toml`), cyanobacteria bloom
   gates (`blooms.toml`) and submerged aquatic vegetation drag (`vegetation.toml`)
   run cleanly through `fdmr_plugins.biology` (and `publish.derived`), with
   zero leftover `fishing.py` or `blooms.py` files polluting `fdmr_runner`.
2. All five species-blind physical archetypes (`submerged_mat`, `floating_mat`,
   `bank_locker`, `porous_dam`, `mobile_disturber`) and human management
   clearing overrides (`mechanical` vs `chemical` BOD pulse, `intervention_lag_days`,
   and seasonal permit windows) behave physically through `fdmr_py.BioSideCar`.
"""

from __future__ import annotations

import json
import tomllib
from datetime import datetime, timezone
from pathlib import Path

import pytest

pytest.importorskip("fdmr_py")

import fdmr_py  # noqa: E402
from fdmr_plugins import biology  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parents[2]
DELTA_REGION = REPO_ROOT / "regions" / "sf-bay-delta"


def test_runner_is_clean_of_fishing_and_bloom_modules():
    runner_dir = REPO_ROOT / "python" / "fdmr_runner"
    assert not (runner_dir / "fishing.py").exists(), "fishing logic must live in fdmr_plugins.biology, not fdmr_runner"
    assert not (runner_dir / "blooms.py").exists(), "bloom logic must live in fdmr_plugins.biology, not fdmr_runner"


def test_delta_fish_bloom_and_vegetation_sweep_through_biology_module(tmp_path):
    day = "2026-10-15"
    prev_day = "2026-10-14"
    t0 = int(datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())
    t_prev = int(datetime.strptime(prev_day, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())

    (tmp_path / "geometry").mkdir()
    for reach, sal, temp in (
        ("delta", [0.2, 4.5, 18.0], [17.5, 20.5, 26.0]),
        ("bay", [12.0, 28.0, 32.5], [15.5, 14.0, 13.0]),
    ):
        (tmp_path / reach).mkdir()
        fdmr_py.write_field_file(
            str(tmp_path / reach / f"{day}.quality.fdf"),
            f"{reach}:quality",
            1,
            3,
            1,
            4,
            t0,
            900,
            [
                ("salinity", "psu", True, [v for _ in range(4) for v in sal]),
                ("temperature", "degC", True, [v for _ in range(4) for v in temp]),
            ],
        )
        (tmp_path / "geometry" / f"{reach}.json").write_text(
            json.dumps({"lon": [-121.8, -122.0, -122.3], "lat": [38.05, 38.08, 37.82]}),
            encoding="utf-8",
        )

    # Fresh river reach with a +55 m3/s migration flow pulse
    (tmp_path / "river").mkdir()
    for d_str, ts, q_val in ((prev_day, t_prev, 120.0), (day, t0, 175.0)):
        fdmr_py.write_field_file(
            str(tmp_path / "river" / f"{d_str}.fdf"),
            "river",
            1,
            2,
            1,
            4,
            ts,
            900,
            [("flow", "m3/s", True, [q_val] * 8)],
        )
        fdmr_py.write_field_file(
            str(tmp_path / "river" / f"{d_str}.quality.fdf"),
            "river:quality",
            1,
            2,
            1,
            4,
            ts,
            900,
            [("temperature", "degC", True, [16.5, 18.0] * 4)],
        )

    index = {
        "cycle": "20261015T00Z",
        "now": f"{day}T00:00Z",
        "reaches": [
            {"id": "delta", "kind": "1d-tidal-network", "time": {"days": [day]}},
            {"id": "bay", "kind": "2d-field", "time": {"days": [day]}},
            {"id": "river", "kind": "river-routing", "time": {"days": [prev_day, day]}},
        ],
    }

    fish_out = biology.fishing_forecast(DELTA_REGION, tmp_path, index)
    assert fish_out is not None
    expected_species = {
        "white_sturgeon",
        "green_sturgeon",
        "striped_bass",
        "american_shad",
        "fall_run_chinook",
        "winter_run_chinook",
        "spring_run_chinook",
    }
    assert set(fish_out["species"]) == expected_species
    # October is peak fall-run Chinook season (1.0): 17.5 C -> 100, 20.5 C -> 50, 26.0 C -> 10
    assert fish_out["species"]["fall_run_chinook"]["days"][0]["reaches"]["delta"] == [100, 50, 10]
    # Green sturgeon protected flag active in 11.9-21.9 C and 0-32.1 psu
    assert fish_out["species"]["green_sturgeon"]["days"][0]["reaches"]["delta"] == [0, 1]
    assert fish_out["species"]["green_sturgeon"]["days"][0]["reaches"]["bay"] == [0, 1]

    bloom_out = biology.bloom_forecast(DELTA_REGION, tmp_path, index)
    assert bloom_out is not None
    # Delta temperatures [17.5, 20.5, 26.0] at salinities [0.2, 4.5, 18.0]:
    # 17.5 < 19 -> 0 (unlikely); 20.5 in [19, 25) & S < 5 -> 1 (possible); 26.0 has S=18 >= 5 -> 0 (salt-masked!)
    assert bloom_out["days"][0]["reaches"]["delta"] == [0, 1, 0]

    # Couple Delta SAV parameter (`vegetation.toml`) into a `submerged_mat` side-car roster
    veg = tomllib.loads((DELTA_REGION / "vegetation.toml").read_text(encoding="utf-8"))
    sav_drag = veg["vegetation"][0]["drag"]["value"]
    car = biology.build_sidecar(
        {
            "organisms": [
                {
                    "id": "delta_sav_bed",
                    "archetype": "submerged_mat",
                    "initial_state": 0.25,
                    "temp_range": [15.0, 30.0],
                    "salinity_cap": 3.5,
                    "light_min": 0.08,
                    "max_velocity": 1.15,
                    "max_delta_manning_n": sav_drag,
                }
            ]
        }
    )
    warm_slough = {
        "water_temp_c": 22.5,
        "salinity_psu": 0.25,
        "velocity_m_s": 0.20,
        "depth_m": 2.0,
        "ssc_kg_m3": 0.06,
    }
    m0 = car.evaluate(warm_slough)
    for _ in range(30):
        m1 = car.tick(warm_slough, 1.0)
    assert m1["delta_manning_n"] > m0["delta_manning_n"]
    assert m1["effective_bed_light_fraction"] > m0["effective_bed_light_fraction"]


def test_five_archetypes_and_human_clearing_modes():
    roster = {
        "organisms": [
            {"id": "sav", "archetype": "submerged_mat", "initial_state": 0.85, "max_blockage_fraction": 0.35},
            {"id": "hyacinth", "archetype": "floating_mat", "initial_state": 0.70, "max_blockage_fraction": 0.15},
            {"id": "riparian_roots", "archetype": "bank_locker", "initial_state": 0.40},
            {"id": "woody_dam", "archetype": "porous_dam", "initial_state": 0.30, "max_blockage_fraction": 0.20},
            {
                "id": "canal_herd",
                "archetype": "mobile_disturber",
                "temp_range": [33.0, 50.0],
                "active_hours": [12.0, 17.0],
                "max_depth_m": 1.6,
            },
        ],
        "management": {
            "method": "chemical",
            "choke_threshold_fraction": 0.30,
            "intervention_lag_days": 5.0,
            "permitted_days_of_year": [200, 260],
            "residual_fraction": 0.10,
        },
    }
    car = biology.build_sidecar(roster)

    # Afternoon hot wading trigger activates mobile disturber sediment kick; night turns it off
    hot_pm = {
        "water_temp_c": 24.0,
        "salinity_psu": 0.1,
        "velocity_m_s": 0.35,
        "depth_m": 1.3,
        "ssc_kg_m3": 0.03,
        "air_temp_min_c": 18.0,
        "air_temp_max_c": 38.0,
        "hour_of_day": 14.0,
        "day_of_year": 190,
    }
    assert car.evaluate(hot_pm)["sediment_kick_kg_m2_s"] > 0.001
    assert car.evaluate({**hot_pm, "hour_of_day": 3.0})["sediment_kick_kg_m2_s"] == 0.0
    assert car.evaluate(hot_pm)["delta_critical_shear_pa"] > 40.0

    # Days 190..195 exceed 5-day lag, but DOY < 200 is blocked by permit window!
    for doy in range(190, 196):
        res = car.tick({**hot_pm, "day_of_year": doy}, 1.0)
        assert not res["cleared_this_tick"]
        assert res["bod_pulse_mg_l"] == 0.0

    # Entering permitted window (DOY 200) triggers chemical clearing and BOD oxygen pulse!
    cleared = car.tick({**hot_pm, "day_of_year": 200}, 1.0)
    assert cleared["cleared_this_tick"]
    assert cleared["bod_pulse_mg_l"] > 4.0
    states = dict(car.states())
    assert states["sav"] == pytest.approx(0.10)
    assert states["hyacinth"] == pytest.approx(0.10)
    # Bank-locker riparian roots are not aquatic channel-choking weeds; they remain intact!
    assert states["riparian_roots"] > 0.40
