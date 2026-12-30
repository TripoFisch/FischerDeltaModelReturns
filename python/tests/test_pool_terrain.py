"""Only a declared matching survey is allowed to change offline cell preparation."""

import json
from pathlib import Path

import pytest
from fdmr_plugins.flooded import KY, metres_per_lon
from fdmr_runner import pool_water


@pytest.mark.parametrize("latitude", [-31.0, 38.235, 52.0, 61.0])
def test_terrain_uses_the_declared_ground_grid_with_no_reprojection(tmp_path, latitude):
    south = latitude - 150 / KY
    kx = metres_per_lon(latitude)
    east = 2 + 400 / kx
    data = {
        "nx": 4,
        "ny": 3,
        "dx": 100.0,
        "lat0": south,
        "lon0": 2.0,
        "manning": 0.03,
        "bed": [0, 0, 0, 0, 0, None, 0, 0, 0, 0, 0, 0],
        "breaches": [],
        "assumptions": [],
    }
    source = {"cells": "ground/pond.json", "below_m": 1}
    path = tmp_path / source["cells"]
    path.parent.mkdir()
    path.write_text(json.dumps(data))
    assert pool_water.terrain_outline(tmp_path, source) is None
    (tmp_path / "ground.toml").write_text(
        f'[[area]]\nname="pond"\nbox=[2,{south},{east},{latitude + 150 / KY}]\n'
    )
    (tmp_path / "dsm2.toml").write_text(
        '[pool_water]\npond={cells="ground/pond.json",below_m=1}\n'
    )
    out = pool_water.build(tmp_path)["pools"]["pond"]
    assert out["area_m2"] == 110000
    assert len(out["polygons"]) == 1 and len(out["polygons"][0]) == 2
    assert max(x for x, _ in out["polygons"][0][0]) == pytest.approx(east, abs=1e-11)
    assert not pool_water.inside(2 + 150 / kx, south + 150 / KY, out["polygons"][0])
    data["lon0"] += 0.02
    path.write_text(json.dumps(data))
    assert pool_water.terrain_outline(tmp_path, source) is None
    assert not (tmp_path / "pool_water.json").exists()


def test_optional_rebuild_preserves_the_source_area_and_does_not_write():
    region = Path(__file__).resolve().parents[2] / "regions" / "sf-bay-delta"
    original = (region / "pool_water.json").read_bytes()
    key = "mccormack_williamson"
    got = pool_water.build(region, only=[key])["pools"][key]
    assert got["area_m2"] == round(546 * 99.9**2)
    assert len(got["points"]) == 1500
    assert (region / "pool_water.json").read_bytes() == original
