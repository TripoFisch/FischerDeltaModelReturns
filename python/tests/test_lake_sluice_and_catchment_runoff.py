"""Unit tests for KNMI hourly rainfall parsing, TargetLevelSluice (peilbeheer + surge lockout + fault window),
and open_network explicit lake-area pools."""

from __future__ import annotations

from types import SimpleNamespace
import numpy as np

from fdmr_adapters import knmi
from fdmr_plugins.open_network import rules
from fdmr_runner import network_build


def test_knmi_parse_rain_handles_trace_and_tenths_mm() -> None:
    sample = """# STN,YYYYMMDD,   HH,   RH
  240,20231221,    1,   -1
  240,20231221,    2,    0
  240,20231221,    3,   45
  240,20231221,    4,  128
"""
    rows = knmi.parse_rain(sample)
    assert len(rows) == 4
    # -1 is trace (< 0.05 mm) -> 0.0 mm; 45 -> 4.5 mm; 128 -> 12.8 mm:
    assert [r[1] for r in rows] == [0.0, 0.0, 4.5, 12.8]
    assert rows[1][0] - rows[0][0] == 3600


def test_target_level_sluice_opens_above_seasonal_peil_and_fault_window() -> None:
    cfg = {
        "id": "afsluitdijk-stevinsluizen",
        "rule": "target-level-sluice",
        "width_m": 180.0,
        "sill": -4.4,
        "coef": 0.62,
        "winter_level": -0.40,
        "summer_level": -0.20,
        "band_m": 0.10,
        "max_height_m": 4.0,
        "fault_windows": [
            {"start_s": 1_772_500_000.0, "end_s": 1_772_540_000.0, "flood_area_m2": 360.0}
        ],
    }
    sl = rules.make(cfg, series=None, times=np.array([1_772_490_000.0, 1_772_510_000.0]))
    gate = SimpleNamespace(from_node=0, to_node=1)

    # March (winter target = -0.40 m): when lake is at -0.42 m (< -0.40 m) outside fault window,
    # both ebb and flood openings must be shut (op_to == 0, op_from == 0):
    s_below = sl.settings(1_772_490_000.0, [-0.42, 0.50], {}, gate)
    assert s_below[0] == 1.0
    assert s_below[7] == 0.0 and s_below[8] == 0.0  # ebb device off
    assert s_below[15] == 0.0 and s_below[16] == 0.0  # flood device off

    # When lake rises to -0.30 m (+0.10 m above winter target = full band_m), ebb opens to max_height_m = 4.0,
    # while op_from remains 0.0 (so rising Wadden Sea storm surge automatically locks out reverse inflow!):
    s_above = sl.settings(1_772_490_000.0, [-0.30, 2.80], {}, gate)
    assert np.isclose(s_above[3], 4.0)
    assert s_above[7] == 1.0 and s_above[8] == 0.0

    # Inside the historical power-outage fault window, flood device opens to 360 / 180 = 2.0 m:
    s_fault = sl.settings(1_772_510_000.0, [-0.42, 0.90], {}, gate)
    assert np.isclose(s_fault[11], 2.0)
    assert s_fault[15] == 0.0 and s_fault[16] == 1.0


def test_network_build_explicit_area_pool_requires_no_wfs() -> None:
    cfg = {
        "network": {"datum": "NAP"},
        "junctions": [{"id": "ketelbrug"}, {"id": "houtribdijk"}],
        "channels": [{"id": "ijsselmeer-flevoland", "names": ["Vaarweg"], "from": "ketelbrug", "to": "houtribdijk", "sections": []}],
        "pools": [
            {"id": "ijsselmeer-basin", "junction": "houtribdijk", "area_m2": 1_093_050_000, "bed": -4.5, "opening_m2": 25000}
        ],
    }
    built_pools = network_build.pools(cfg, cfg["channels"], basins=None)
    assert len(built_pools) == 1
    assert built_pools[0]["id"] == "ijsselmeer-basin"
    assert built_pools[0]["area_m2"] == 1_093_050_000
    assert built_pools[0]["bed"] == -4.5
