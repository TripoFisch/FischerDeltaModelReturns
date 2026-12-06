"""Per-owner signs and per-port physical units do not cancel or mix."""
import importlib.util
from pathlib import Path

import numpy as np

SPEC = importlib.util.spec_from_file_location("coupled_components", Path(__file__).with_name("decompose_coupled.py"))
D = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(D)


def test_redistribution_and_interval_alignment_are_explicit():
    a = {"time_s": np.array([0., 2.]), "port_amounts": np.ones((1, 2, 1, 6)) * 4}
    b = {"time_s": np.array([0., 1., 2.]), "port_amounts": np.ones((2, 2, 1, 6)) * 2}
    for quantity in ("volume_m3", "salt_psum3", "dye_kg"):
        a["basin_" + quantity] = np.ones((2, 2, 1)) * 10
        b["basin_" + quantity] = np.ones((3, 2, 1)) * 10
        a["gate_" + quantity] = np.ones((2, 1, 1)) * 10
        b["gate_" + quantity] = np.ones((3, 1, 1)) * 10
    b["basin_dye_kg"][-1, 0, 0] += 3
    b["gate_dye_kg"][-1, 0, 0] -= 3
    b["port_amounts"][-1, 1, 0, 5] += 7
    r = D.decompose(a, b)
    assert r["common_time_count"] == 2
    assert r["owners"]["dye_kg"]["fine_minus_coarse"]["Bay"]["final_signed"] == 3
    assert r["owners"]["dye_kg"]["fine_minus_coarse"]["channel"]["final_signed"] == -3
    port = r["ports"]["channel_coast"]
    assert port["water_out"]["fine_minus_coarse"]["max_abs"] == 0
    assert port["dye_out"]["fine_minus_coarse"]["final_signed"] == 7
    assert port["dye_out"]["unit"] == "kg"
    assert port["salt_out"]["unit"] == "psu m3"
